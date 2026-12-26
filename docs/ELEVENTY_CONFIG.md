# Eleventy configuration reference

Assembly file: `eleventy.js` at the repository root. Concern-specific
registrations live in `config/eleventy/`.

This document maps every plugin, server option, transform, filter, shortcode,
passthrough rule, hook, collection, and the return config to its purpose and
signature. The split changes where the implementation lives, not the names
available to templates.

| Source | Responsibility |
| --- | --- |
| `eleventy.js` | Assembly, server options, common filters and return config |
| `config/eleventy/escape.js` | Shared `esc` and `plural` helpers for raw HTML/SVG shortcodes |
| `config/eleventy/images.js` | Image plugin and transform |
| `config/eleventy/timeline.js` | Timeline, archive grouping and neighbourhood filters |
| `config/eleventy/topic-visuals.js` | Topic helpers and sparkline shortcodes |
| `config/eleventy/semantic-visuals.js` | `sortByScore` filter and semantic SVG shortcodes |
| `config/eleventy/stats.js` | Timeline sizing, series and length filters |
| `config/eleventy/markdown.js` | Markdown library, responsive table wrapper and markdown-backed shortcodes |
| `config/eleventy/assets-and-search.js` | Passthrough rules, watching and Pagefind (`isBootstrap`-guarded) |
| `config/eleventy/collections.js` | Publication-gating filters and collections |

---

## Section 1 — Plugins

### `eleventyImageTransformPlugin`

```js
config.addPlugin(eleventyImageTransformPlugin, { ... });
```

**Package:** `@11ty/eleventy-img`

Transforms `<img>` and `<picture>` tags in rendered HTML output into responsive `<picture>` sets at build time (or on-request in dev).

| Option | Value | Notes |
| --- | --- | --- |
| `outputDir` | `./build/img/` | Where generated image files are written |
| `urlPath` | `/img/` | URL prefix for `<source srcset>` paths |
| `widths` | `[320, 600, 900, 1280]` | Responsive breakpoints in pixels |
| `formats` | `["avif", "webp", "auto"]` | Output formats; `auto` keeps the source format as the `<img>` fallback (JPEG, PNG, animated GIF) |
| `transformOnRequest` | `isDev` | Skip transform in dev; process on every request instead |
| `failOnError` | `false` | Build continues if a single image fails (e.g., 404 remote) |
| `sharpOptions.animated` | `true` | Preserves animation in GIF/WebP |
| `sharpWebpOptions.animated` | `true` | Preserves animation when encoding to WebP |
| `sharpGifOptions.reoptimise` | `true` | Re-optimises GIF frames to reduce file size |
| `filenameFormat` | function | Deterministic names: `{dir}-{base}-{width}.{format}` |
| `htmlOptions.imgAttributes.decoding` | `"async"` | Adds `decoding="async"` to all `<img>` |
| `htmlOptions.imgAttributes.loading` | `"lazy"` | Adds `loading="lazy"` to all `<img>`; above-the-fold heroes override with `loading="eager"` |
| `htmlOptions.imgAttributes.sizes` | `"100vw"` | Default `sizes` attribute; override per tag with `sizes` or `eleventy:sizes` |

**Filename format:** `{parent-dir-token}-{base-name}-{width}.{format}`, e.g., `blog-my-hero-900.avif`. For remote images the hostname/path segment is used as the dir token.

---

## Section 2 — Server options

```js
config.setServerOptions({ ... });
```

Configures the Eleventy dev server (`@11ty/eleventy-dev-server`):

| Option | Value | Notes |
| --- | --- | --- |
| `showVersion` | `true` | Prints server version on start |
| `liveReload` | `true` | Injects live-reload script |
| `domDiff` | `true` | Applies DOM-diff patches where possible instead of full reload |
| `watch` | `["build/**/*.css"]` | Also reloads on compiled Sass output changes |
| `showAllHosts` | `true` | Logs all local network addresses for device testing |
| `https` | active as `{}` with key/cert properties commented out | Placeholder for local key/cert for HTTP/2 dev |
| `encoding` | `"utf-8"` | File encoding for serving |

---

## Section 3 — Transforms

### `fixImageSrcToAbsolute`

```js
config.addTransform("fixImageSrcToAbsolute", (content, outputPath) => { ... });
```

- **Runs on:** every `.html` output file.
- **Purpose:** Rewrites any `src="…/src/site/images/…"` paths (introduced when the image plugin resolves relative paths during build) to `src="/images/…"` so they match the passthrough-copied URL space.
- **Pattern replaced:** `src="(../)*src/site/images/` → `src="/images/`

---

## Section 4 — Filters

Registered with `config.addFilter(name, fn)`. Available in all Nunjucks, Liquid, and Markdown templates as `{{ value | filterName }}`.

### `dateDisplay`

```njk
{{ dateObj | dateDisplay }}
{{ dateObj | dateDisplay('y') }}
```

| Param | Type | Default | Notes |
| --- | --- | --- | --- |
| `dateObj` | JS Date | — | The date to format |
| `format` | string | `"d LLL y"` | Luxon format string |

Returns a formatted date string in UTC. Default output: `25 Feb 2026`. Impact stories pass `'y'` to show only the year.

---

### `jsonScript`

```njk
{{ dataObj | jsonScript | safe }}
```

Serialises a value with `JSON.stringify` and escapes `<` as `\u003c` so inline JSON-LD `<script type="application/ld+json">` blocks cannot be closed prematurely by content.

---

### `limitItems`

```njk
{{ array | limitItems(n) }}
```

| Param | Type | Notes |
| --- | --- | --- |
| `array` | Array | Input collection |
| `n` | number | Positive: first N items. Negative: last N items. |

Returns a slice of the array. Passes through non-arrays unchanged.

---

### `withoutTag`

```njk
{{ collections.allContent | withoutTag('photos') }}
```

Drops every collection item carrying the specified `tag`. Used on the homepage so "Ideas in circulation" leads with written entries while keeping photographs in `allContent` itself.

---

### `ensureTrailingSlash`

```njk
{{ someUrl | ensureTrailingSlash }}
```

Appends `/` if the string doesn't already end with one. Used to normalise canonical URLs in RSS and sitemap templates.

---

### `rssDate`

```njk
{{ dateObj | rssDate }}
```

Returns an ISO 8601 timestamp (e.g., `2026-02-25T00:00:00.000Z`) suitable for `<pubDate>` in RSS feeds.

---

### `rssLastUpdatedDate`

```njk
{{ posts | rssLastUpdatedDate }}
```

Finds the most-recently-dated item in a collection array and returns its ISO 8601 timestamp. Falls back to `DateTime.now()` for empty arrays.

---

### `emdash`

```njk
{{ value | emdash }}
```

Converts every `--` in the string to `—`. Applied to `teaser` in the post layout. Also applied at the Markdown level via `emdashPlugin` so both paths produce consistent typography.

---

### `htmlToAbsoluteUrls`

```njk
{{ content | htmlToAbsoluteUrls(siteBaseUrl) }}
```

| Param | Type | Notes |
| --- | --- | --- |
| `content` | HTML string | The feed item body |
| `siteBaseUrl` | string | e.g., `"https://www.allaboutken.com"` |

Rewrites root-relative `href="/…"`, `src="/…"`, and `srcset` entries to absolute URLs. Used in the RSS feed template so feed readers resolve links correctly.

---

### `sanitizeFeedHtml`

```njk
{{ content | sanitizeFeedHtml }}
```

Strips from HTML content:
- HTML comments (`<!-- … -->`)
- `<script>`, `<style>`, `<link>`, `<iframe>` blocks (and their content)
- `<input>` form controls (from CSS-only interactive steppers and comparison sliders)
- Inline `style="…"` attributes
- Inline event handler attributes (`on*="…"`)

Used in the Atom feed template to produce safe feed body HTML.

---

### `wordCount`

```njk
{{ content | wordCount }}
```

Returns an integer word count computed from an HTML string. Strips HTML comments, `<svg>`, `<script>`, `<style>`, `<iframe>`, `<noscript>` blocks, all remaining HTML tags, and HTML entities before splitting on whitespace (kept in step with `renderedWordCount()` in `scripts/compute-corpus-stats.mjs`). Returns `0` on error or empty input. Displayed in the post byline as `N words`.

---

### `formatNumber`

```njk
{{ value | formatNumber }}
{{ value | formatNumber('de-DE') }}
```

| Param | Type | Default | Notes |
| --- | --- | --- | --- |
| `value` | number | — | The number to format |
| `locale` | string | `"en-US"` | BCP 47 locale for `toLocaleString` |

Returns a locale-formatted number string (e.g., `1,234`). Passes non-finite values back as strings.

---

### `tocEntries`

```njk
{% set tocEntries = content | tocEntries %}
```

Extracts `{ id, text }` pairs from rendered `<h2 id="…">` headings (stripping the trailing `.kh-anchor` `#` link and tags) to build the article contents disclosure/rail when two or more sections exist.

---

### `docRef`

```njk
{{ page | docRef }}  {# → "AAK-20260626" #}
```

Document reference for the post masthead. Derived from the dated file slug (`20260626-down-the-stack` → `AAK-20260626`); falls back to the post date (UTC) if the slug has no date prefix. Returns `null` on failure.

### `impactStoryRef`

```njk
{{ collections.impactStories | impactStoryRef(page.url) }}  {# → "IS-07" #}
```

Stable part number for an impact story, shared by the `/work` spec table and the story's own masthead. Assigned in date-ascending order (oldest story = `IS-01`, ties broken by URL) so publishing a new story appends to the register instead of renumbering it. Returns `null` if the URL is not in the collection. Backdating a story before an existing one is the only thing that moves refs — don't.

---

### Publication, timeline, topic, stats & semantic filters (`config/eleventy/`)

| Filter | Module | Purpose |
| --- | --- | --- |
| `published` | `collections.js` | Excludes items whose `kens_status` is `draft`, `final_draft`, or `deprecated` (used when piping Eleventy automatic collections such as `collections.digesting` or `collections.all`) |
| `notDeprecated` | `collections.js` | Excludes only `kens_status: deprecated` items (used by in-series navigation so drafts remain previewable while retired entries are dropped) |
| `groupByMonth` | `timeline.js` | Groups entries into `{ key: 'yyyy-LL', label, year, items }` buckets newest-first for `/archive/` |
| `pulseMonths` | `timeline.js` | Builds monthly timeline slots (`months = 12` default; `0` spans from earliest entry to current UTC month) with area-scaled dot sizes |
| `collapseEmptyYears` | `timeline.js` | Collapses runs of complete empty calendar years into single gap slots annotated from `_data/timelineGaps.json` |
| `neighbourhood` | `timeline.js` | Returns the current entry plus up to `span` (default `3`) chronological neighbours on either side, oldest-first, for `partials/sequence-mark.njk` |
| `topicParent` / `topicChild` | `topic-visuals.js` | Splits hierarchical `Parent > Child` topic strings into controlled parent and free-form child detail |
| `topicParents` | `topic-visuals.js` | Deduplicated list of parent topic names in order |
| `topicPageSlug` | `topic-visuals.js` | Returns the `/topics/<slug>/` slug when a parent topic has earned a page in `collections.topics`, or `''` otherwise |
| `topicTally` | `topic-visuals.js` | Counts items in a collection sharing the same parent topic (case-insensitive) |
| `sortByScore` | `semantic-visuals.js` | Returns a copy of semantic-map edges sorted descending by similarity score `s` |
| `trackWidth` | `stats.js` | Computes explicit pixel width for `.kh-timeline__track` (`40px` normal slots, `96px` gap slots) so RTL scrolling works reliably across engines |
| `seriesPosts` | `stats.js` | Filters and orders entries sharing a `series` name by `series_part` (then `date`) |
| `lengthFrame` | `stats.js` | Computes `{ pct, median }` for a post's word count against `corpusStats.postLengths` |

---

## Section 5 — Markdown

### Library: `markdown-it`

Configured with:
- `html: true` — raw HTML blocks in `.md` files are passed through.
- `linkify: true` — bare URLs are auto-linked.
- **Responsive table wrapper** (`md.renderer.rules.table_open` / `table_close`) — wraps every rendered Markdown `<table>` in `<div class="kh-table-scroll kh-table-scroll--content">…</div>` so wide content tables scroll horizontally inside their container rather than overflowing the viewport.

### Plugin: `markdown-it-anchor`

Appends a `#` permalink anchor to every heading (`h1`–`h6`). Anchor slugs are ASCII-safe: lowercased, diacritics stripped, punctuation removed, spaces collapsed to `-`.

### Plugin: `emdashPlugin` (custom)

Converts `--` to `—` in Markdown text tokens (runs after `inline` core rule). Keeps em-dash handling consistent between Markdown source and Nunjucks templates that use the `| emdash` filter.

### `markdown` paired shortcode

```njk
{% markdown %}
## Heading

Paragraph with **bold**.
{% endmarkdown %}
```

Renders the block content through `markdown-it`. Used in `.njk` post files to write Markdown without switching file extensions.

---

## Section 6 — Shortcodes

### `codeAndDemo` (paired)

```njk
{% codeAndDemo 'html' %}
<form>...</form>
{% endcodeAndDemo %}
```

| Param | Type | Default | Notes |
| --- | --- | --- | --- |
| `content` | string | — | HTML/code snippet |
| `lang` | string | `"html"` | Syntax highlight language class |

Outputs a `<div class="kh-demo">` containing:
1. An escaped `<pre><code class="language-{lang}">` block for display.
2. A `<div class="kh-demo__live">` with the raw snippet rendered live.

Outputs a wrapper `<div class="kh-demo" data-pagefind-ignore>` so Pagefind never indexes demo code.

---

### `marginnote` / `pullquote` / `standout` (paired)

```njk
{% marginnote %}A supporting citation with a [link](https://example.com).{% endmarginnote %}

{% pullquote "Author, [source](https://example.com)" %}A short phrase lifted from the paragraph.{% endpullquote %}

{% standout %}One sentence of the author's own, set large in place.{% endstandout %}
```

Editorial apparatus for posts. All three render their content as **inline markdown** (links, emphasis, code, `--` em dashes — no blank lines/paragraphs):

- `marginnote` → `<aside class="kh-marginnote">`. Supplementary citations and context. Indexed and read by assistive tech — real content is allowed here. On wide screens (`≥ 1300px`) **only `marginnote` floats into the right margin** beside the post body; below that (and in print) it returns to the flow.
- `pullquote` → `<aside class="kh-pullquote" aria-hidden="true" data-pagefind-ignore>` (with optional second `source` argument rendered in `.kh-pullquote__source`, and `tabindex="-1"` stamped on inner links). Repeats a phrase from the surrounding body, stays in the main column at every width, and is hidden from screen readers and search. Never put unique content in one.
- `standout` → `<p class="kh-standout">`. Sets a single sentence of the author's own large in place, once, remaining in the accessibility tree and search index.

Raw `<aside class="kh-marginnote">` HTML still works for older posts. See the [component reference](../src/site/style-guide/components.njk) for the visual spec.

---

### SVG chart shortcodes (`topic-visuals.js`, `semantic-visuals.js`, `escape.js`)

All build-time SVG shortcodes escape interpolated titles, URLs, and topic labels via `esc` (and format counts via `plural`) in `config/eleventy/escape.js`, because shortcode return strings bypass Nunjucks autoescaping:

| Shortcode | Module | Purpose |
| --- | --- | --- |
| `topicSparkline` | `topic-visuals.js` | Per-year activity column sparkline scaled to a shared peak across all topics (`/directory/#subjects`) |
| `monthSparkline` | `topic-visuals.js` | 12-month word-count sparkline scaled to that year's busiest month (`/stats/#by-year`) |
| `semanticMap` | `semantic-visuals.js` | Static 2D MDS corpus projection SVG from `_data/semanticMap.json` (`/stats/#map`) |
| `semanticForce` | `semantic-visuals.js` | Force-directed graph variant for `/stats/map-variants/` |
| `semanticMatrix` | `semantic-visuals.js` | Topic-grouped adjacency matrix SVG for `/stats/map-variants/` |
| `semanticArc` | `semantic-visuals.js` | Single-axis topic-ordered arc diagram SVG for `/stats/map-variants/` |

---

### `ogImageUrl` (regular)

```njk
{% ogImageUrl %}
```

No parameters. Returns the Eleventy screenshot-service URL for the current page's social card:

```
https://v1.screenshot.11ty.dev/{encoded-social-url}/opengraph/
```

Where `{encoded-social-url}` is the URI-encoded URL of `https://www.allaboutken.com/social{page.url}`.

Used in `base.njk` to auto-generate `og:image` and `twitter:image` when no explicit `og_image` override is provided in frontmatter.

---

## Section 7 — Passthrough copy

| Source glob | Output path | Notes |
| --- | --- | --- |
| `./src/site/**/*.js` | same relative path | All site JS files (scripts, service worker, semantic-search) |
| `./src/components/ken-favicon/assets` | `assets/ken-favicon/assets/` | Favicon PNG/SVG/manifest files |
| `./src/site/images` | `images/` | All post and page images (referenced as `/images/…` in templates) |
| `./src/components/kh-font` | `assets/kh-font/` | Self-hosted WOFF2 fonts (Science Gothic Cover, Anton, IBM Plex Sans, League Mono, plus retained Recursive and Datatype archives) |
| `./src/site/**/*.html` | same relative path | Legacy Drupal redirect stubs |
| `./src/site/**/*.txt` | same relative path | Downloadable text resources (starter kits, templates) |

**Watch target:** `./src/site/images` — Eleventy watches this directory for changes in dev so image updates trigger rebuilds.

**Service worker note:** because `./src/site/**/*.js` is passthrough-copied, `src/site/sw.js` is emitted as `/sw.js` (root URL), which matches registration in `src/site/scripts.js` (`navigator.serviceWorker.register('/sw.js', { scope: '/' })`). See [`OFFLINE_SERVICE_WORKER.md`](OFFLINE_SERVICE_WORKER.md) for runtime/offline behavior details.

---

## Section 8 — Pagefind hook

```js
if (isBootstrap) return;
config.on('eleventy.after', () => { ... });
```

Skipped entirely during the disposable first pass of `yarn build` (`ELEVENTY_BOOTSTRAP=1`, `isBootstrap === true`). Otherwise runs `pagefind --site build --exclude-selectors "pre, code"` after every Eleventy build:

- **Production** (`ELEVENTY_ENV != 'development'`): runs synchronously with `execSync` wrapped in `try/catch` (logs `Pagefind index build failed` on error without crashing the Eleventy build).
- **Development**: runs asynchronously with `exec` so dev rebuilds are not blocked. A reference to the child process is kept so overlapping rebuilds kill the previous run before starting a new one.

The `--exclude-selectors "pre, code"` flag prevents code blocks from polluting keyword search results.

---

## Section 9 — Collections

Every custom collection registered in `config/eleventy/collections.js` filters out unpublished entries (`kens_status` in `['draft', 'final_draft', 'deprecated']`).

### `impactStories`

```js
config.addCollection('impactStories', ...);
```

Published pages tagged `impact-stories`, sorted newest-first by `date`. Powers `/work/`.

---

### `blogPosts`

```js
config.addCollection('blogPosts', ...);
```

Published pages tagged `posts` that are **not** tagged `case-studies` or `impact-stories`, sorted newest-first. Powers `/blog/`.

---

### `photos`

```js
config.addCollection('photos', ...);
```

Published pages tagged `photos`, sorted newest-first. Powers `/photos/`.

---

### `feedEntries`

```js
config.addCollection('feedEntries', ...);
```

Published pages tagged `posts`, `photos`, or `digesting`, sorted newest-first. The Atom feed (`feed.njk`) reads it and emits the 15 newest.

---

### `featured`

```js
config.addCollection('featured', ...);
```

Published pages with a numeric `featured` frontmatter key (`featured: 1`, `2`, …), sorted ascending by `featured`. Powers `partials/picked.njk` ("Start here").

---

### `topics`

```js
config.addCollection('topics', ...);
```

Groups published `posts`, `digesting`, and `photos` entries by parent topic (before `>`), keeping topics with at least 3 entries (`MIN = 3`). Each entry includes `{ topic, slug, count, firstYear, lastYear, perYear, peak, items }`, sorted by descending count then alphabetically. Powers `/topics/<slug>/` and `/directory/#subjects`.

---

### `allContent`

```js
config.addCollection('allContent', ...);
```

Published pages tagged `digesting`, `posts`, or `photos` (deduplicated), sorted newest-first. Powers `/all/`, `/archive/`, `/directory/`, the publishing pulse strip, and the chronological sequence rail.

---

## Section 10 — Return config

```js
return {
  dir: {
    input: "src/site",
    output: "build",
    data: "_data",
    includes: "_includes"
  },
  templateFormats: ["njk", "md", "css", "js"],
  htmlTemplateEngine: "njk",
  markdownTemplateEngine: "njk"
};
```

| Key | Value | Notes |
| --- | --- | --- |
| `dir.input` | `src/site` | All template source files live here |
| `dir.output` | `build` | Final HTML, images, CSS go here |
| `dir.data` | `_data` | Global data files (`siteConfig.json`, `garage.json`, `authorProfile.cjs`, `timelineGaps.json`, plus build-derived JSON) |
| `dir.includes` | `_includes` | Layouts and partials |
| `templateFormats` | `njk, md, css, js` | Files with these extensions are processed |
| `htmlTemplateEngine` | `"njk"` | HTML files use Nunjucks |
| `markdownTemplateEngine` | `"njk"` | `.md` files are processed as Nunjucks first, then Markdown |
