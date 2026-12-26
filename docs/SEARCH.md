# Search architecture

The site provides two complementary search modes, selectable by the user:

- **Keyword search** — fast, offline-capable, uses a Pagefind index built at compile time.
- **Semantic / "Ask" search** — natural-language queries using vector embeddings generated at build time and compared in the browser.

---

## Keyword search (Pagefind)

### How it works

Unless `ELEVENTY_BOOTSTRAP=1` is set (the disposable first pass of `yarn build`), an `eleventy.after` hook in `config/eleventy/assets-and-search.js` runs:

```js
const cmd = 'pagefind --site build --exclude-selectors "pre, code"';
```

Pagefind crawls pages carrying `data-pagefind-body` in the `build/` directory and writes a chunked static index under `build/pagefind/`. The browser-side Pagefind JS (loaded from that same path) does all querying locally — no server needed.

Code blocks (`pre`, `code`) are excluded from the index so that searches for common words don't surface noise from examples.

### Excluding content from the index

- **Whole-page exclusion:** set `noindex: true` (or an unpublished `kens_status` of `draft`, `final_draft`, or `deprecated`). `layouts/base.njk` omits `data-pagefind-body` and emits `<meta name="robots" content="noindex,follow" />`, keeping the page out of both Pagefind and semantic embeddings. Standalone utility/card templates without `base.njk` (such as `/social/*`) also lack `data-pagefind-body`.
- **In-page chrome exclusion:** add `data-pagefind-ignore` to any element whose text is repeated navigation or lists other entries' titles (breadcrumbs, topic tallies, entry footers, related-entry lists, pulse strips, listing loops). Both Pagefind and `scripts/generate-embeddings.mjs` honour `data-pagefind-ignore`.

### Client-side integration

The search page (`src/site/search.njk`) dynamically imports `/pagefind/pagefind.js` directly (`excerptLength: 30`) and renders a custom results UI rather than Pagefind's stock widget:

- Applies a relevance floor on the top result's BM25-style score (`MIN_TOP_SCORE = 3`) so gibberish fragment hits return a clean empty state instead of noise.
- Loads and renders result fragments in batches of 10 (`PAGE = 10`) with a **Show more** button for longer result sets.

### Dev vs production

During `yarn eleventy:bootstrap` (`ELEVENTY_BOOTSTRAP=1`), Pagefind is skipped entirely because the bootstrap HTML is discarded on the final pass. In development (`ELEVENTY_ENV=development`), Pagefind runs asynchronously via `exec` (killing any prior in-flight child process) so it doesn't block dev rebuilds. In production, it runs synchronously via `execSync` inside a `try/catch` block that logs `Pagefind index build failed` on error without crashing the Eleventy process.

---

## Semantic / vector search

### Overview

Semantic search lets visitors ask natural-language questions and find pages by meaning rather than exact keywords. It works by:

1. **Build time** — splitting each indexable page into overlapping passages, generating a quantized (`dtype: 'q8'`) 384-dimensional embedding vector for every chunk, and saving them to `build/semantic-search/vectors.json` (`version: 2`).
2. **Query time** — the browser embeds the user's query with the same quantized model and computes cosine similarity (dot product of unit vectors) against all stored chunk vectors, deduplicating to the highest-scoring chunk per URL.

### Model

Both sides must use the same model:

| Location | Constant | Value |
|---|---|---|
| `scripts/generate-embeddings.mjs` | `MODEL_NAME` | `Xenova/all-MiniLM-L6-v2` |
| `src/site/semantic-search.js` | `MODEL_ID` | `Xenova/all-MiniLM-L6-v2` |

**If you change the model you must update both files and re-run `yarn build`.** Mismatched models produce silently wrong results — query vectors and page vectors become incomparable.

### Build-time embedding generation (`scripts/generate-embeddings.mjs`)

- Reads all HTML files in `build/`.
- Skips non-content paths (social cards, legacy redirects, 404, search, sitemap, robots, feed, style-guide, asset/index folders) via `SKIP_PATTERNS`, plus any page carrying a `noindex` robots meta tag or lacking `data-pagefind-body`.
- Strips every `data-pagefind-ignore` region using a balanced-tag scan before extracting plain text, matching Pagefind's content boundary.
- Splits body text into overlapping ~1,000-character chunks (~200-character overlap, snapped to sentence boundaries) with per-chunk display snippets; chunk 0 embeds `title + description + text`, while subsequent chunks embed `title + text`.
- Runs the MiniLM pipeline (`feature-extraction`, `dtype: 'q8'`, `pooling: 'mean'`, `normalize: true`), caching model files in `.cache/transformers`.
- Rounds vector components to 4 decimal places and writes `build/semantic-search/vectors.json` (`{ model, dimension: 384, version: 2, chunks }`).

The production run order is bootstrap Eleventy, corpus stats, embeddings and derived semantic
data (`related.json`, `semanticMap.json`, `storyLab.json`), then final Eleventy (which also runs Pagefind). `yarn build` orchestrates
the complete sequence automatically.

The `@huggingface/transformers` devDependency is ~476 MB because the ONNX runtime ships native binaries for every platform. There is no lighter alternative for build-time inference.

### Browser-side query (`src/site/semantic-search.js`)

- Loaded as an ES module (`<script type="module">`).
- Lazy-loads Transformers.js v3 from jsDelivr, fetches `/semantic-search/vectors.json` (verifying `version === 2`), and loads the quantized (`dtype: 'q8'`) model from HuggingFace on first query.
- Transformers.js caches the model (~23 MB) in the browser's Cache API keyed by model ID, so the download only happens once per browser.
- Scores every chunk with `dotSimilarity()` (pre-normalised vectors → dot product = cosine similarity), keeps the best-scoring chunk per URL, and surfaces the top 5 pages above the similarity threshold (`0.15` for queries under 4 characters, `0.25` otherwise).

### Updating the model

1. Browse [Transformers.js-compatible models](https://huggingface.co/models?library=transformers.js&sort=trending) — look for ONNX exports with `sentence-transformers`.
2. Update `MODEL_NAME` in `scripts/generate-embeddings.mjs`.
3. Update `MODEL_ID` in `src/site/semantic-search.js`.
4. Run `yarn build` to regenerate embeddings with the new model.
5. Test both search modes to confirm results are coherent.

### Running embeddings locally

```bash
yarn clean && yarn sass && yarn eleventy   # fast iteration (no embeddings)
yarn build                                  # full build including embeddings (~5+ min)
```

Embeddings do not run during `yarn dev`. Run `yarn build` once to produce `build/semantic-search/vectors.json`, then continue with `yarn dev`.
