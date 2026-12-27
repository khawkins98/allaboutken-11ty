# Eleventy configuration modules

`eleventy.js` is the assembly point. It keeps the server options, general
filters and returned directory/template configuration visible in one place,
then calls the registration modules in this directory.

Each registration module exports a function that accepts the Eleventy
configuration object (`images.js` exports `registerImagePlugin` and
`registerImageTransform`; `escape.js` exports shared HTML/SVG escaping and
pluralisation helpers rather than registering Eleventy hooks itself). Do not
rename a registered filter, shortcode or collection when moving code between
modules; templates depend on those names as the public API.

| Module | Responsibility |
| --- | --- |
| `escape.js` | Shared `esc` and `plural` helpers for shortcodes that interpolate strings into raw HTML/SVG |
| `images.js` | Responsive image plugin and output-path transform |
| `timeline.js` | Archive grouping (`groupByMonth`), register timeline (`pulseMonths`, `collapseEmptyYears`) and sequence `neighbourhood` |
| `topic-visuals.js` | Hierarchical topic helpers (`topicParent`, `topicChild`, `topicParents`, `topicPageSlug`, `topicTally`) and `topicSparkline` / `monthSparkline` shortcodes |
| `semantic-visuals.js` | `sortByScore` filter and static `semanticMap`, `semanticMatrix`, `semanticArc` and `semanticForce` SVG shortcodes |
| `stats.js` | Timeline `trackWidth`, `seriesPosts` navigation and `lengthFrame` word-count percentile |
| `markdown.js` | Markdown-it setup (anchors, em-dashes, responsive `.kh-table-scroll` table wrapper) and `markdown`, `marginnote`, `pullquote`, `standout`, `codeAndDemo`, `ogImageUrl` shortcodes |
| `assets-and-search.js` | Passthrough copies, image watch target and Pagefind `eleventy.after` hook (skipped when `isBootstrap` is true) |
| `collections.js` | Publication gating (`published`, `notDeprecated` filters) and `impactStories`, `blogPosts`, `photos`, `feedEntries`, `featured`, `topics` and `allContent` collections |

Prefer a new module only when a concern has its own dependencies or lifecycle.
A one-off filter that is useful across the site still belongs in `eleventy.js`.
