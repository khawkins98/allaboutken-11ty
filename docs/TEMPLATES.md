# Templates guide

This project uses Eleventy + Nunjucks. Most pages in `src/site/` declare a `layout` in frontmatter, and the layout pulls in shared partials.

## Layout hierarchy

Page templates live in `src/site/`. Layouts and shared fragments are resolved from `src/site/_includes/`.

| Layout | File | Used by | Notes |
| --- | --- | --- | --- |
| Base | `src/site/_includes/layouts/base.njk` | Most pages | Global `<head>`, OG/Twitter tags, header, footer, scripts and default cartridge theme |
| Post | `src/site/_includes/layouts/post.njk` | Long-form posts and impact stories | Wraps content in article structure, hero image, JSON-LD, feedback block |
| Story | `src/site/_includes/layouts/story.njk` | Scroll-driven entries built around `.kh-scrolly` regions | Quiet cover, one centred reading column, full-width scrolly regions and plates, `image` as a closing plate (or placed in the body with `partials/story-plate.njk` when `story_plate: body`), colophon (date, words, topics, ref, contents) at the end. Header comment lists what a post must provide |
| Digesting | `src/site/_includes/layouts/digesting.njk` | Digest entries and selected standalone pages | Lightweight article layout with digest source link support |
| Photo | `src/site/_includes/layouts/photo.njk` | Single-photograph entries | Image at full grid width, caption, place and camera details below; listed at `/photos/` |
| Social card | `src/site/_includes/layouts/social-card.njk` | `/social/*` pages | Screenshot-service target for OG images |

`post.njk`, `story.njk`, `digesting.njk` and `photo.njk` all use `layout: layouts/base.njk`, so `base.njk` is the shared foundation.

## Visual defaults

`base.njk` supplies `cartridgeTheme: page`. `post.njk`, `digesting.njk`,
`story.njk` and `photo.njk` override it to `article`, `note`, `story` and
`photo`. The homepage, CV and utility pages select their variant in page
frontmatter. The base supplies body classes, navigation, and preloads for IBM Plex Sans,
League Mono, Anton, and (on `home`, `page`, `profile`, and `utility` pages)
Science Gothic Cover.
New entries normally need no theme frontmatter. Standalone social cards use
same-origin fonts and the same palette on their fixed screenshot canvas.

## Common partials and macros

| Partial / macro | File | Where used |
| --- | --- | --- |
| Global footer | `src/site/_includes/footer.njk` | Included by `layouts/base.njk` |
| Ambience background | `src/site/_includes/partials/ambience.njk` | Retained implementation; omitted by the current shell |
| Search box | `src/site/_includes/partials/search-box.njk` | Blog, Digesting, All listing pages |
| Post summary card | `src/site/_includes/partials/post-summary.njk` | Home, Blog, All |
| Pager | `src/site/_includes/partials/pager.njk` | Paginated index pages |
| Organization intro macro | `src/site/_includes/partials/orgs.njk` | Imported by impact-story posts |
| Story plate | `src/site/_includes/partials/story-plate.njk` | `layouts/story.njk`, or a story body that sets `story_plate: body` |

## Nunjucks patterns used in this repo

### 1) Frontmatter + layout selection

```yaml
---
title: Example page
layout: layouts/post.njk
templateEngineOverride: njk
---
```

### 2) Include reusable partials

```njk
{% include "partials/post-summary.njk" %}
```

### 3) Import and call macros

```njk
{% from "partials/orgs.njk" import orgIntro %}
{{ orgIntro(org) }}
```

### 4) Use paired shortcodes registered from `config/eleventy/markdown.js`

```njk
{% markdown %}
## Heading
Paragraph in markdown.
{% endmarkdown %}
```

```njk
{% codeAndDemo 'html' %}
<button class="kh-button">Demo</button>
{% endcodeAndDemo %}
```

## Creating a new template

1. Create a page in `src/site/` (`.njk` or `.md`).
2. Add frontmatter with `title` and `layout`.
3. Add `templateEngineOverride` only when needed (for mixed engine behavior).
4. If the page should be in a collection, set `tags`.
5. Add `permalink` if you need a custom URL shape.

For field semantics, use [`FRONTMATTER.md`](FRONTMATTER.md). For filters/shortcodes/collections, use [`ELEVENTY_CONFIG.md`](ELEVENTY_CONFIG.md). For global JSON data files, use [`DATA_FILES.md`](DATA_FILES.md).

## Modifying existing layouts safely

1. Update the layout/partial in `src/site/_includes/`.
2. Check every consumer template that includes/imports it.
3. Run `yarn build` to confirm the generated site still compiles.
