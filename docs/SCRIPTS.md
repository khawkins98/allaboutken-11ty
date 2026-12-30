# Scripts reference

Source of truth for local commands and script behavior in this repository.

## At a glance

| Command | Purpose | Typical use |
| --- | --- | --- |
| `yarn dev` (`yarn start`) | Run local development server | Day-to-day authoring and preview |
| `yarn build` | Run full two-pass production build | Pre-push validation and CI parity |
| `yarn clean` | Remove `build/` | Fresh compile state |
| `yarn sass` | Compile Sass rollup to `build/css/styles.css` | Stylesheet-only verification |
| `yarn eleventy:bootstrap` | First Eleventy pass (`ELEVENTY_BOOTSTRAP=1`, skips Pagefind) | Input HTML for derived corpus/semantic scripts |
| `yarn eleventy` | Final production Eleventy pass (runs Pagefind) | After derived data exists |
| `yarn corpus-stats` | Derive `src/site/_data/corpusStats.json` from bootstrap HTML | Part of `yarn build` |
| `yarn embeddings` | Generate `build/semantic-search/vectors.json` | Part of `yarn build` |
| `yarn related` | Derive `src/site/_data/related.json` from embeddings | Part of `yarn build` |
| `yarn semantic-map` | Derive `src/site/_data/semanticMap.json` projections | Part of `yarn build` |
| `yarn story-lab` | Derive `src/site/_data/storyLab.json` views | Part of `yarn build` |
| `yarn lint:css` / `yarn lint:css:fix` | Lint (or auto-fix) SCSS/CSS files | Before committing style changes |
| `yarn lint:css-vars` | Verify custom-property reads in `build/css/styles.css` | Runs automatically at the end of `yarn build` |
| `yarn lint:links` | Validate internal links and `#fragment` anchors in `build/` | Blocking CI gate after `yarn build` |
| `yarn lint:images` | Fail if any raster `<img>` in `build/` skipped the image transform | Blocking CI gate after `yarn build` |
| `yarn lint:overflow` | Check rendered pages for horizontal overflow and clipped 200% cover text | Layout regression checks |
| `yarn lint:prose` | Advisory LLM-voice and readability check on post files | Editorial review (`yarn lint:prose <file>` or `--strict`) |
| `yarn test` | Test commit-message normalization and validation hooks | Required CI step; run after `.githooks/` changes |
| `yarn prepare` | Configure `core.hooksPath` to `.githooks` | Automatic on `yarn install` |
| `yarn update-components` | Interactive dependency upgrade (`yarn upgrade-interactive --latest`) | Periodic dependency maintenance |

## Script details

### `yarn clean`

- Runs `rm -rf build`.
- Deletes generated output so the next build starts from a clean state.

### `yarn sass`

- Compiles `src/components/vf-componenet-rollup/index.scss` to `build/css/styles.css` (`--load-path src/components --no-source-map`).
- Run directly when you only need stylesheet compilation without a full site build.

### `yarn eleventy:bootstrap`

- Runs `ELEVENTY_ENV=production ELEVENTY_BOOTSTRAP=1 eleventy --config=eleventy.js`.
- Produces the bootstrap HTML in `build/` consumed by `corpus-stats`, `embeddings`, and `story-lab`, while skipping the Pagefind `eleventy.after` hook.

### `yarn eleventy`

- Runs `ELEVENTY_ENV=production eleventy --config=eleventy.js`.
- Produces final static site output in `build/` (consuming the derived JSON in `src/site/_data/`) and builds the Pagefind keyword index.

### `yarn lint:css` & `yarn lint:css:fix`

- Runs Stylelint on `src/**/*.scss` and `src/**/*.css` (with `--fix` on `lint:css:fix`).

### `yarn lint:css-vars`

- Runs `node scripts/check-css-vars.mjs`.
- Scans compiled `build/css/styles.css` for unresolved `var(--kh-*)` reads that lack both a declaration and a fallback. Included at the end of `yarn build`.

### `yarn lint:links`

- Runs `node scripts/check-links.mjs`.
- Walks `build/` and verifies every **internal** link resolves to a real file (handling pretty URLs → `index.html`) and checks `#fragment` links against target `id`/`name` attributes. Also catches broken `/.11ty/image/?src=…` dev-endpoint leaks.
- External links (`http(s)://`, protocol-relative, `mailto:`, `tel:`, `data:`) and Vercel-proxied hobby-project prefixes (read from `vercel.json` rewrites, e.g. `/PDF-A-go-go/`, `/pinment/`) are skipped on purpose. `<script>`/`<style>` bodies are stripped before scanning.
- **Blocking hard gate in CI** (`.github/workflows/build-and-deploy.yml`) — exits non-zero if any internal link or anchor is broken.

### `yarn lint:images`

- Runs `node scripts/check-images.mjs`.
- Fails if any raster image (`.jpg`, `.jpeg`, `.png`, `.webp`) in `build/` still points at `/images/…` instead of transformed `/img/…` output (unless explicitly opted out with `eleventy:ignore` in source).
- **Blocking hard gate in CI** alongside `yarn lint:links`.

### `yarn lint:overflow`

- Runs `node scripts/check-overflow.mjs`.
- Checks built pages across mobile and desktop viewports (including 200% text scaling on cover headings) to detect horizontal scrollbar regressions or clipped text.

### `yarn lint:prose`

- Runs `node scripts/check-prose.mjs`.
- Advisory prose and LLM-voice checker for posts (flags mystery-box openings, cryptic question headings on blog posts, faux-British coyness, em-dash density, word-count bloat, and staccato one-sentence streaks). Pass specific file paths or `--strict`.

### `yarn corpus-stats`

- Runs `node scripts/compute-corpus-stats.mjs` after `yarn eleventy:bootstrap`.
- Reads rendered entry bodies between layout markers in `build/` and writes gitignored `src/site/_data/corpusStats.json` (excluding draft and `noindex` pages).

### `yarn embeddings`

- Runs `node scripts/generate-embeddings.mjs`.
- Extracts `data-pagefind-body` text from `build/` (stripping `data-pagefind-ignore` via a balanced-tag scan), chunks passages, embeds with `Xenova/all-MiniLM-L6-v2` (`dtype: 'q8'`), and writes `build/semantic-search/vectors.json`.
- Caches downloaded model files in `.cache/transformers` (`env.cacheDir`), which CI caches across runs.

### `yarn related`

- Runs `node scripts/compute-related.mjs`.
- Averages each entry's chunk vectors from `build/semantic-search/vectors.json`, computes pairwise cosine similarity, and writes the top neighbours (`>= 0.55`, max 3) to gitignored `src/site/_data/related.json`.

### `yarn semantic-map`

- Runs `node scripts/compute-semantic-map.mjs`.
- Projects entry vectors via classical MDS (plus force-directed and topic-ordered layouts for `/stats/map-variants/`) and writes gitignored `src/site/_data/semanticMap.json`.

### `yarn story-lab`

- Runs `node scripts/compute-story-lab.mjs`.
- Combines post frontmatter, `semanticMap.json`, passage vectors in `build/semantic-search/vectors.json`, and rendered article links in `build/` to write gitignored `src/site/_data/storyLab.json` for `/stats/story-lab/`.

### `yarn build`

- Runs `yarn clean && yarn sass && yarn eleventy:bootstrap && yarn corpus-stats && yarn embeddings && yarn related && yarn semantic-map && yarn story-lab && yarn eleventy && yarn lint:css-vars`.
- Expected outputs:
  - compiled CSS in `build/css/styles.css`
  - final HTML, transformed `/img/`, and Pagefind index in `build/`
  - semantic search vectors in `build/semantic-search/vectors.json`
  - gitignored derived data in `src/site/_data/{corpusStats,related,semanticMap,storyLab}.json`

### `yarn dev` & `yarn start`

- Runs Sass `--watch --poll` and `ELEVENTY_ENV=development eleventy --serve` concurrently (`yarn start` aliases `yarn dev`).
- Does **not** run `yarn embeddings` or derived semantic scripts; run `yarn build` once after a fresh clone so `vectors.json` and `_data/*.json` exist locally.

### `yarn test`

- Runs `bash .githooks/test-commit-msg-hooks.sh`.
- Verifies commit-message normalization, escape preservation, body preservation, and rejection of invalid prefixes/subjects. Runs as a required CI step.

### `yarn prepare`

- Runs `git config core.hooksPath .githooks` automatically on `yarn install`.

### `yarn update-components`

- Runs `yarn upgrade-interactive --latest`.

## Lifecycle and automation notes

### Commit message hooks

- `.githooks/prepare-commit-msg` normalizes common prefix, spacing, and trailing-period issues.
- `.githooks/commit-msg` enforces `<prefix>: <description>` (`content`, `feature`, `fix`, `ci`, `chore`), subject length `<= 72` characters, and no trailing period (skipping merge/revert/fixup/squash commits).
- CI checks PR titles in `.github/workflows/pr-title-check.yml` for the same prefix pattern.

## Scripts directory inventory

| File | Role |
| --- | --- |
| `scripts/lib/find-html-files.mjs` | Shared recursive `.html` walker used across build and verification scripts |
| `scripts/compute-corpus-stats.mjs` | Generates `src/site/_data/corpusStats.json` (`yarn corpus-stats`) |
| `scripts/generate-embeddings.mjs` | Generates `build/semantic-search/vectors.json` (`yarn embeddings`) |
| `scripts/compute-related.mjs` | Generates `src/site/_data/related.json` (`yarn related`) |
| `scripts/compute-semantic-map.mjs` | Generates `src/site/_data/semanticMap.json` (`yarn semantic-map`) |
| `scripts/compute-story-lab.mjs` | Generates `src/site/_data/storyLab.json` (`yarn story-lab`) |
| `scripts/check-links.mjs` | Internal link and `#fragment` validator (`yarn lint:links`, CI gate) |
| `scripts/check-images.mjs` | Untransformed raster image detector (`yarn lint:images`, CI gate) |
| `scripts/check-css-vars.mjs` | Unresolved `--kh-*` CSS variable checker (`yarn lint:css-vars`, in `yarn build`) |
| `scripts/check-overflow.mjs` | Viewport and 200%-text overflow regression checker (`yarn lint:overflow`) |
| `scripts/check-prose.mjs` | Advisory LLM-voice and readability checker (`yarn lint:prose`) |
| `scripts/prepare-science-gothic.py` | Font subsetting/instancing helper producing `src/components/kh-font/science-gothic/ScienceGothic-Cover.woff2` |
