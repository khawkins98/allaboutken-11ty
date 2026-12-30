# Frontmatter reference

Every field that templates read from YAML frontmatter across post, page, and digest content.

## Quick lookup

| Field | Required | Templates | Purpose |
| --- | --- | --- | --- |
| [`title`](#title) | ✅ Required | all | Page title, `<h1>`, `<title>`, OG title fallback |
| [`seoTitle`](#seotitle) | Optional | base | `<title>`, OG/Twitter title, and `dcterms.title` override when on-page `title` is display copy |
| [`layout`](#layout) | ✅ Required | all | Which layout template renders the page |
| [`cartridgeTheme`](#cartridgetheme) | Optional (layout-owned) | base, post | Visual page family (`page`, `home`, `article`, `note`, `story`, `photo`, `profile`, `utility`) |
| [`date`](#date) | ✅ Required (posts) | post, digesting, photo | Publication date |
| [`tags`](#tags) | ✅ Required (posts) | post, digesting, photo, base | Collection routing and OG type |
| [`teaser`](#teaser) | Recommended | post, story, listing partials, base | Short description for meta, intro para, cards, OG description |
| [`image`](#image) | Optional | post, story, photo | Hero or photograph image path |
| [`image_meta`](#image_meta) | Optional | post, story, photo, feed | Caption, credit, dimensions, and alt text for `image` |
| [`story_plate`](#story_plate) | Optional | story | Set to `body` when the story places `partials/story-plate.njk` manually |
| [`photo_meta`](#photo_meta) | Optional | photo, photos/index | Place, capture time, camera details, and `lat`/`lon` coordinates for a photograph |
| [`topics`](#topics) | Optional | post, story, digesting, photo | Subject taxonomy, controlled vocabulary (32 parent topics) |
| [`featured`](#featured) | Optional | picked | Numeric rank (`1`, `2`, …) placing an entry in the "Start here" picked list |
| [`featured_note`](#featured_note) | Optional | picked | First-person one-liner explaining why a featured entry was picked |
| [`series`](#series) | Optional | post, story | Name of a multi-part series this post belongs to |
| [`series_part`](#series_part) | Optional | post, story | This post's position in that series |
| [`series_overview`](#series_overview) | Optional | post, story | Marks an overview page for the named series |
| [`series_companion`](#series_companion) | Optional | post, story | Links a related entry back to the named series without a part number |
| [`parentUrl`](#parenturl--parentlabel) | Optional | digesting | Overrides breadcrumb target URL (and hides the digesting onward link) on non-digest pages |
| [`parentLabel`](#parenturl--parentlabel) | Optional | digesting | Overrides breadcrumb link text on non-digest pages using `layouts/digesting.njk` |
| [`permalink`](#permalink) | Optional | all | Override the default output URL |
| [`og_image`](#og_image) | Optional | base | Full-URL override for social card image |
| [`og_image_alt`](#og_image_alt) | Optional | base | Description of a custom social image |
| [`og_title`](#og_title) | Optional | base | Override for OG/Twitter title |
| [`og_description`](#og_description) | Optional | base | Override for OG/Twitter description |
| [`noindex`](#noindex) | Optional | base, sitemap | Excludes page from search engines, Pagefind, semantic embeddings, and `sitemap.xml` |
| [`comment`](#comment) | Optional | post, story, digesting, photo | Set `false` to suppress `partials/feedback.njk` |
| [`updated`](#updated) | Optional | article-schema, feed, sitemap | Last-modified date for JSON-LD `dateModified`, Atom `<updated>`, and sitemap `<lastmod>` |
| [`lastUpdated`](#lastupdated) | Optional | pages, article-schema, sitemap | Last-modified date shown on standalone pages (also read by `article-schema` and `sitemap`) |
| [`digest_link`](#digest_link) | Optional | digesting, article-schema, feed | URL for the "Learn more at the source" button and JSON-LD `citation` |
| [`href`](#href) | Optional | post | Wraps the hero image in a link |
| [`org`](#org) | Optional | story, work | Organisation short name for impact stories |
| [`kens_status`](#kens_status) | Optional | base, collections, sitemap | Editorial workflow marker; `draft`/`final_draft`/`deprecated` withhold the entry |
| [`oldurl`](#oldurl) | Optional | — | Legacy Drupal URL (used for passthrough redirects) |
| [`bodyClass`](#bodyclass) | Optional | base | Extra CSS class on `<body>` |
| [`templateEngineOverride`](#templateengineoverride) | Optional | layouts | Force a specific template engine for the file |

---

## Field details

### `title`

```yaml
title: "My post title"
```

- **Required.** Used in `<title>`, `<h1>`, Schema.org `headline`, OG/Twitter `title` (as fallback).
- Appears verbatim — no Markdown processing.

---

### `seoTitle`

```yaml
seoTitle: "Ken Hawkins — Digital Platforms & Audience Engagement Lead"
```

- Overrides `title` in `<title>`, the default `og:title` / `twitter:title`, and `dcterms.title` while leaving the on-page `<h1>` unchanged.
- Used on pages whose visible heading is expressive display copy (such as the homepage `"Make it make sense"` or `/cv/`).

---

### `layout`

```yaml
layout: layouts/post.njk
```

- **Required for most pages.** Relative to `src/site/_includes/`.
- Common values:
  | Value | Use case |
  | --- | --- |
  | `layouts/post.njk` | Blog posts and impact stories |
  | `layouts/story.njk` | Scroll-driven entries (`.kh-scrolly` regions); see the header comment in the layout |
  | `layouts/base.njk` | Standalone pages |
  | `layouts/digesting.njk` | "Digesting" short-form entries |
  | `layouts/photo.njk` | Photograph entries |

---

### `date`

```yaml
date: 2026-02-25
```

- **Required for posts.** ISO 8601 date string (`YYYY-MM-DD`).
- Controls collection sort order (newest-first).
- Passed to `| dateDisplay` filter (outputs e.g. `25 Feb 2026`) or `| dateDisplay('y')` (year only for impact stories).
- Passed to `| rssDate` for ISO 8601 in RSS feeds.

---

### `tags`

```yaml
tags:
  - posts
  - impact-stories
```

Or as a scalar string for a single tag:

```yaml
tags: posts
```

- Controls which Eleventy collections include the page:
  | Tag value | Collection(s) | Effect |
  | --- | --- | --- |
  | `posts` | `blogPosts`, `allContent`, `feedEntries` | Included in blog; sets `og:type` to `article` |
  | `impact-stories` | `impactStories` | Breadcrumb becomes `← Work`; excluded from `blogPosts` |
  | `digesting` | `allContent`, `feedEntries`, `topics` | Included in the all-content stream and the Atom feed; sets `og:type` to `article` |
  | `case-studies` | neither `blogPosts` nor `impactStories` | Excluded from the main blog listing |
  | `note` | — | Shows a "short-form note" banner in the post body |
  | `photos` | `photos`, `allContent`, `feedEntries`, `topics` | A photograph; uses `layouts/photo.njk`, listed at `/photos/`, sets `og:type` to `article` |

- A page tagged `posts` + `impact-stories` appears under `/work/` breadcrumb but **not** in the blog listing.

---

### `teaser`

```yaml
teaser: "A one-sentence hook for the post."
```

- Rendered as the lead paragraph (`kh-text-body--1`) inside the post body.
- Used as `<meta name="description">`, `og:description`, and `twitter:description` (falling back to `siteConfig.siteInformation.short_description` if absent).
- Also used by listing templates/partials (for example `post-summary.njk`) as summary copy.
- Processed by the `| emdash` filter: write `--` in the teaser and it renders as `—`.
- Avoid HTML in teasers — social cards strip tags with `| striptags`.

---

### `image`

```yaml
image: /blog/my-hero.jpg
```

- Path to the hero image. **Do not include `/images/` — the build adds that prefix automatically.**
  - Write: `image: /blog/my-hero.jpg`
  - Rendered src: `/images/blog/my-hero.jpg`
  - Source file location: `src/site/images/blog/my-hero.jpg`
- For a blog post with an existing screenshot on `https://media.allaboutken.com/`, use the full URL and set `image_meta.width` and `image_meta.height` in pixels. The post and its list thumbnail use the original file directly, without generating responsive copies.
- The post layout wraps it in a `<figure>` with optional caption and credit from `image_meta`.
- The `eleventyImageTransformPlugin` generates responsive `<picture>` sets at build time.
- Used in Schema.org `BlogPosting.image` (`og:image` is **not** derived from this field — see [`og_image`](#og_image)).

> **Gotcha:** `image` is for in-page hero images only. The social sharing card (`og:image`) is auto-generated via a screenshot service. Override it with `og_image`.

---

### `image_meta`

```yaml
image_meta:
  text: "Caption text for the figure."
  credit: 'Photo: <a href="https://example.com">Author</a>.'
  altext: "Alt text for the image."
```

- All sub-fields are optional.
- `text` → rendered as `<figcaption class="kh-figure__caption">` (or `<p itemprop="caption">` on photographs), piped through `| emdash | safe`.
- `credit` → rendered as `<small class="kh-figure__credit">` in `post.njk` and `partials/story-plate.njk` (and `creditText` in `photo.njk`). HTML is allowed (`| safe`).
- `altext` (or `alt`) → used for `<img alt="...">` in `layouts/post.njk`, `partials/story-plate.njk`, `layouts/photo.njk`, and `feed.njk`; `altext` takes precedence. Neither field sets `og:image:alt` (see [`og_image_alt`](#og_image_alt)).
- `width` / `height` → intrinsic pixel dimensions for remote images hosted on `https://media.allaboutken.com/` (which carry `eleventy:ignore` and bypass the build-time image transform).
- For Ken's own photos use: `credit: "Own work."` (not "Photo by Ken Hawkins").

---

### `story_plate`

```yaml
story_plate: body
```

- Only read by `layouts/story.njk`. Absent (the default), the layout shows `image` as a closing plate after the body.
- `body` tells the layout not to render the plate, because the post places it itself with `{% include "partials/story-plate.njk" %}`. Use it when a story needs to close on something *after* the plate, such as a final `.kh-story-flow` visual.
- Placing the plate in the body also puts the plate, and anything after it, in the RSS feed, which carries only the body (`templateContent`).
- `image` and `image_meta` keep working as usual for listings, thumbnails and JSON-LD.

---

### `photo_meta`

```yaml
photo_meta:
  place: "Bundeskunsthalle, Bonn"
  taken: "12 August 2026, 19:03"
  camera: "iPhone 13 mini &middot; &fnof;/1.6 &middot; 1/5556 &middot; 5.1 mm &middot; ISO 50"
  lat: 50.7146
  lon: 7.1221
```

- Only read by `layouts/photo.njk` and the `/photos/` grid.
- `place` is the only field used outside the entry page: the grid prints it under each thumbnail, and `photo.njk` wraps it in Schema.org `contentLocation`.
- `taken` carries the precise time, which `date` does not. Sorting and every collection use `date`, so the two never compete.
- `camera` is display-only. Use HTML entities rather than literal glyphs so the ƒ-stop renders reliably.
- `lat` and `lon` are optional decimal coordinates, kept as two separate fields so `layouts/photo.njk` can build an OpenStreetMap link (`?mlat=…&mlon=…#map=17/…/…`) without string splitting.

---

### `topics`

```yaml
topics:
  - web development
  - Eleventy
  - static sites > incremental builds
```

**Use the controlled vocabulary.** The 32 approved topics and their definitions
are in [`TOPIC_TAXONOMY.md`](./TOPIC_TAXONOMY.md). Pick 2–5, most specific
first. Do not invent a new top-level topic without adding it there — the
taxonomy was consolidated from 158 ad-hoc terms precisely because 73% of them
had exactly one post and could not be browsed.

**Hierarchical topics.** A topic may carry free-form detail after a `>`:

```yaml
  - AI > Claude Code
  - cloud infrastructure > Cloudflare Workers
```

The part before `>` is the **parent** — it must be from the controlled
vocabulary, and it is the only part that groups or counts. The part after is
free-form detail; it displays but never forms a bucket. This is how you keep
specificity without recreating a long tail of one-post topics.

**Use `>` and not `:`.** YAML parses an unquoted `- a: b` list item as an
object rather than a string, which would give a list of mixed types. Quoting
would work but fails silently the day someone forgets, so the separator is a
greater-than sign.

- Not used for collection filtering — `tags` does that. Topics are subject
  matter only.

---

### `featured`

```yaml
featured: 1
featured_note: "Start here if you want one piece on how content models meet AI."
```

- Integer rank (`1` upward) placing an entry in `collections.featured`, rendered in ascending order by `partials/picked.njk` ("Start here").
- Keep the list short and deliberate; omit `featured` on ordinary posts.

---

### `featured_note`

- Optional one-line first-person explanation printed beneath a featured entry's link in `partials/picked.njk` (piped through `| emdash | safe`).

---

### `series`

```yaml
series: Content Action Model
series_part: 2
```

Groups an ordered, multi-part series. Renders as "Part 2 of 4 in Content
Action Model" above the post body, with every part listed and linked.

A series is deliberately **not** a topic: it is ordered, and a post belongs to
exactly one. Topics have neither property, so squeezing a series into them
loses the sequence.

- Use the same `series` string, spelled identically, on every part.
- The nav only renders when two or more posts share the name.

---

### `series_part`

An integer giving reading order within the series. Ties fall back to date.
Reading order need not match publication order — an introduction published the
same day as an origin story can still be part 1.

---

### `series_overview`

```yaml
series_overview: Making new software for Mac OS 9
```

Designates a landing or reading-guide post that introduces the named series
without taking a chapter number. Both `series-nav.njk` and `series-foot.njk`
link to it automatically (picking the first match in candidate order).

---

### `series_companion`

```yaml
series_companion: Making new software for Mac OS 9
```

Links a related side piece back to the named series's overview without giving
it a chapter number or adding it to the ordered part list.

---

### `parentUrl` / `parentLabel`

```yaml
parentUrl: /directory/
parentLabel: Directory
```

- Read by `layouts/digesting.njk` when a non-digest page (such as `/ai/`, `/colophon/`, or `/privacy/`) reuses the compact single-column note layout.
- Overrides the default `← Digesting` (`/digesting`) breadcrumb link and suppresses the `"More things I've been digesting"` footer link when `parentUrl` is set.

---

### `permalink`

```yaml
permalink: /work/2019/impact-story-embl-visual-framework/
```

- Overrides the default Eleventy-generated URL.
- Use a leading `/` and a trailing `/`.
- Required when the post slug doesn't match the desired public URL (e.g., impact stories under `/work/`).

---

### `og_image`

```yaml
og_image: "https://www.allaboutken.com/images/blog/my-image.jpg"
```

- **Full absolute URL required.**
- Overrides the dynamic screenshot service for `og:image` and `twitter:image`.
- If absent, `{% ogImageUrl %}` shortcode generates a screenshot URL automatically.

### `og_image_alt`

```yaml
og_image_alt: "Description of the custom social image."
```

- Describes an explicit `og_image` override in both OpenGraph and Twitter metadata.
- Generated cards use a title-based description because they contain typography and geometry, not the in-page hero photograph. Hero `image_meta` remains independent.
- Supply this alongside a custom image; without it, custom-image alt metadata is omitted rather than describing unrelated imagery.

---

### `og_title`

```yaml
og_title: "Custom social card title"
```

- Overrides the default `{title} | All about Ken Hawkins` for OG/Twitter title.

---

### `og_description`

```yaml
og_description: "Custom description for social sharing."
```

- Overrides the `teaser` (or site default) for OG/Twitter description.

---

### `noindex`

```yaml
noindex: true
```

- Single "not a destination" marker driving four exclusions together:
  1. Emits `<meta name="robots" content="noindex,follow">` in `<head>`.
  2. Omits `data-pagefind-body` on `<main>`, keeping the page out of Pagefind keyword search.
  3. Causes `scripts/generate-embeddings.mjs` to skip the page for semantic search and related-entry neighbours.
  4. Excludes the page from `sitemap.xml`.
- Used for utility and scratch pages (`/search/`, `/404.html`, `/offline/`, `/stats/story-lab/`, `/stats/map-variants/`).

---

### `comment`

```yaml
comment: false
```

- Read by `layouts/post.njk`, `layouts/story.njk`, `layouts/digesting.njk`, and `layouts/photo.njk` (`{% if comment != false %}`).
- Default renders `partials/feedback.njk` ("Was this useful?" button and live remote counter) at the end of the reading column.
- Set `comment: false` (e.g., on `/privacy/`) to suppress the feedback block.

---

### `updated`

```yaml
updated: 2026-03-01
```

- ISO 8601 date. Used as `dateModified` in Schema.org `BlogPosting` JSON-LD (`partials/article-schema.njk`), `<updated>` in the Atom feed (`feed.njk`), and `<lastmod>` in `sitemap.njk`.
- Falls back to `lastUpdated` / `date` where applicable.

---

### `lastUpdated`

```yaml
lastUpdated: 2026-05-09
```

- Used on standalone pages (e.g., `garage.njk`) where `updated` is not conventional.
- Not rendered automatically — templates must explicitly output it.

---

### `digest_link`

```yaml
digest_link: "https://example.com/original-article"
```

- **Only meaningful with `layouts/digesting.njk`.**
- Renders a "Learn more at the source" button at the bottom of the digesting entry.

---

### `href`

```yaml
href: "https://example.com/project"
```

- When present, wraps the hero `<img>` in an `<a href="{{ href }}">` link.

---

### `org`

```yaml
org: EMBL
```

- Organisation short name for impact stories.
- Used in posts that import `partials/orgs.njk` via `{% from "partials/orgs.njk" import orgIntro %}`.

---

### `kens_status`

```yaml
kens_status: published
```

- Editorial workflow marker, and a real gate on publication.
- Vocabulary, in order: `draft` → `final_draft` → `ready_for_publication` → `published`, plus `deprecated` for retired drafts kept at their URL for reference. See [`CONTRIBUTING.md`](../CONTRIBUTING.md).
- **`draft`, `final_draft`, and `deprecated` withhold the entry.** The page still renders at its
  URL, so it can be opened and shared for review, but it is absent from every
  collection (blog index, `/all/`, topics, digesting, featured), from the
  sitemap and the RSS feed, and it carries `<meta name="robots" content="noindex,follow">`.
  That noindex is also what keeps it out of Pagefind and out of the semantic
  embedding corpus, so an unfinished post cannot become a "closest in meaning"
  suggestion on a published one.
- `ready_for_publication`, `published`, and an absent field all publish normally.
  Most older posts have no field at all.
- Because a draft is excluded from the embeddings, it cannot serve as an anchor
  in `scripts/compute-story-lab.mjs`; the generator warns if a named anchor no
  longer resolves.

---

### `oldurl`

```yaml
oldurl: https://www.allaboutken.com/node/22
```

- Records the original Drupal URL for legacy reference. Not used by templates.
- Passthrough `.html` files in `src/site/` handle the actual redirects.

---

### `bodyClass`

```yaml
bodyClass: kh-special-page
```

- CSS class appended to `<body class="kh-stack ...">` via `base.njk`.
- Use sparingly; most page-level styling goes through `cartridgeTheme` set in layout files.

---

### `cartridgeTheme`

```yaml
cartridgeTheme: article
```

- Layout-owned string defining the visual page family. Values: `page`, `home`, `article`, `note`, `story`, `photo`, `profile`, `utility`.
- `layouts/base.njk` defaults to `page`; reading layouts set `article`, `note`, `story`, or `photo`, while standalone pages such as `/`, `/cv/`, `/search/`, and `/stats/` set `home`, `profile`, or `utility`.
- Drives `kh-cartridge kh-cartridge--<theme>` classes on `<body>`, header navigation structure, and display-font preloading (`Anton` and `Science Gothic Cover`).
- Ordinary posts inherit `cartridgeTheme` from their layout and should not repeat it. See the [design guide](../src/site/style-guide/design.njk).

---

### `templateEngineOverride`

```yaml
templateEngineOverride: njk
```

- Set in layout files (`post.njk`, `story.njk`, `digesting.njk`, `photo.njk`) to force Nunjucks processing.
- Rarely needed in post frontmatter — use only if a post mixes template engines.

---

## Suggested read paths

- **Writing a new post:** set `title`, `layout`, `date`, `tags`, `teaser`, `topics`. Add `image` + `image_meta` if you have art.
- **Impact story:** add `tags: [posts, impact-stories]`, `org`, and `permalink` under `/work/`.
- **Digesting entry:** use `layout: layouts/digesting.njk`, `tags: [digesting]`, and `digest_link`.
- **Photograph entry:** use `layout: layouts/photo.njk`, `tags: [photos]`, `image`, `image_meta`, and `photo_meta`.
- **Controlling social sharing:** use `seoTitle`, `og_image` + `og_image_alt`, `og_title`, or `og_description` to override defaults.
