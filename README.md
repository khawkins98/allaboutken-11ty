![Earlier homepage design for allaboutken.com](.github/site-hero.jpg)

*Earlier homepage design. See the [design guide](src/site/style-guide/design.njk) for the current visual system.*

# allaboutken.com

[My personal site](https://www.allaboutken.com/) and digital playground, with writing about digital transformation, web platform engineering, and practical AI. Built on Eleventy, hosted on Vercel.

Most posts are practitioner-level takes and technical tutorials. The [Work section](https://www.allaboutken.com/work/) collects impact stories from real projects: design systems, platform migrations, editorial tooling, with actual metrics where I have them.

## What's interesting

- **Semantic search without a backend.** Build-time vector embeddings (MiniLM-L6-v2 via Transformers.js) + in-browser cosine similarity. Same model runs both sides. No API keys, no server. [Read the post](https://www.allaboutken.com/posts/20260302-semantic-search-browser-embeddings/)
- **Keyword search via Pagefind.** Rust-based static indexer, ~10 KB JS on the client. Runs as an Eleventy after-hook. [Read the post](https://www.allaboutken.com/posts/20260228-replacing-lunr-with-pagefind/)
- **CSS-free viewing mode.** All custom styles are scoped under `body:has(#kh-css-toggle:checked)`. The site renders legibly with zero CSS. [Read the post](https://www.allaboutken.com/posts/20250906-css-naked-css-only/)
- **AI-assisted image generation pipeline.** Browser-based tool (`/image-generator/`) for generating consistent blog hero images via Together AI. Documented in `docs/IMAGE_GENERATION.md`. [Read the post](https://www.allaboutken.com/posts/20260303-generating-blog-art/)
- **Readable image filenames.** Eleventy Image normally hashes filenames (`a1b2c3d4.avif`). A custom `filenameFormat` keeps them human-readable (`blog-my-photo-600.avif`). [Read the post](https://www.allaboutken.com/posts/20250907-deterministic-image-filenames/)
- **Feedback buttons without JavaScript.** A Cloudflare Worker acts as a CGI script for a static site -- thumbs up/down with no JS, no framework. [Read the post](https://www.allaboutken.com/posts/20260220-feedback-buttons-cgi-pattern/)

## Quick start

Use the [development setup guide](docs/DEVELOPMENT_SETUP.md) for Node/Yarn prerequisites and first-time setup.

```bash
yarn install
yarn build
yarn dev
```

Open [localhost:8080](http://localhost:8080/). The first build creates semantic-search data and caches its model; it can take several minutes. For routine previews after setup, use `yarn dev`. The [script reference](docs/SCRIPTS.md) covers production checks and the rest of the commands.

## Stack

| Layer           | Choice                                                                        |
| --------------- | ----------------------------------------------------------------------------- |
| Site generator  | [Eleventy](https://www.11ty.dev/)                                          |
| CSS             | Sass, scoped to a toggle                                                      |
| Keyword search  | [Pagefind](https://pagefind.app/)                                             |
| Semantic search | [Transformers.js](https://huggingface.co/docs/transformers.js) + MiniLM-L6-v2 |
| Deployment      | Vercel hosting, GitHub Actions build checks                            |
| Templates       | Nunjucks + Markdown                                                           |

## Repository layout

```
src/site/         Templates, posts, data, includes
src/components/   Sass entry point and component styles
scripts/          Build-time tooling (embeddings, derived data, lint checks)
config/eleventy/  Concern-specific Eleventy registration modules
docs/             Editorial handbook, publishing workflow, reviewer roles
eleventy.js       Eleventy assembly, shared filters, server and directory config
```

For the full stack breakdown and design principles, see the [colophon](https://www.allaboutken.com/colophon/).
For contribution workflow and commit/PR conventions, see [`CONTRIBUTING.md`](CONTRIBUTING.md).
For hook setup and commit/PR title enforcement details, see [`docs/GIT_HOOKS.md`](docs/GIT_HOOKS.md).
For font asset placement and build wiring, see [`docs/FONTS.md`](docs/FONTS.md).
For offline/service-worker architecture and cache behavior, see [`docs/OFFLINE_SERVICE_WORKER.md`](docs/OFFLINE_SERVICE_WORKER.md).
For the full documentation map, see [`docs/README.md`](docs/README.md).
For command behavior and script lifecycle details, see [`docs/SCRIPTS.md`](docs/SCRIPTS.md).

## Social cards

All pages auto-generate OpenGraph/Twitter card images via [Eleventy's Screenshot Service](https://www.11ty.dev/docs/services/opengraph/):

- Card pages live at `/social/<page-url>/`
- Override with `og_image: 'https://full-url.jpg'` in frontmatter

<!-- Link to a blog post here once written -->

## Monitoring

- [Analytics](https://khawkins98.goatcounter.com/)
- [Link backs](https://webmention.io/settings/sites)
