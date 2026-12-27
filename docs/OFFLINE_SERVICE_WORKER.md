# Offline and service worker behavior

Source files:

- `src/site/sw.js` — service worker lifecycle, navigation-only fetch handling, and cache trimming
- `src/site/offline.njk` — offline fallback page (`/offline/`)
- `src/site/scripts.js` — client-side service worker registration
- `config/eleventy/assets-and-search.js` — passthrough copy for `src/site/**/*.js` so `sw.js` is available at `/sw.js`

## Architecture summary

The site uses a single service worker (`/sw.js`) registered from `src/site/scripts.js` with:

- `scope: '/'`
- unconditional registration attempt when `'serviceWorker' in navigator`

The worker uses one versioned Cache Storage bucket:

- Cache name: `kh-pages-v2` (`VERSION = "v2"`)
- Install pre-cache target: `/offline/`
- Capacity cap: `MAX_PAGES = 50` visited pages (plus `/offline/`)

## Runtime behavior

`src/site/sw.js` intercepts **same-origin navigation requests only** (`request.mode === "navigate"` and `new URL(request.url).origin === self.location.origin`). Everything else — CSS, images, fonts, the HuggingFace semantic-search model, and analytics — goes straight to the network without service-worker interception.

For matching page navigations, it uses a network-first strategy:

1. It tries `fetch(request)`.
2. If `response.ok` is true, it deletes any existing entry for `request`, stores a cloned response in `kh-pages-v2` (refreshing insertion order), and calls `trim(cache)` so only the 50 most recently visited pages (plus `/offline/`) are kept.
3. On network failure, it looks up `cache.match(request)` in `kh-pages-v2`.
4. If the requested page has not been visited before, it falls back to `cache.match("/offline/")`.

Worker lifecycle behavior:

- `install`: opens `kh-pages-v2`, pre-caches `/offline/`, and calls `self.skipWaiting()`
- `activate`: deletes every other Cache Storage bucket on the origin (including legacy `pwabuilder-offline`) and calls `self.clients.claim()`

## Current scope and limits

- Only same-origin HTML page navigations are cached by the service worker; subresources rely on standard HTTP caching (and Transformers.js manages its own Cache API entries for the embedding model).
- Pages not among the 50 most recently visited navigations show `/offline/` when offline.

## Safe update workflow

When changing offline behavior:

1. Update `src/site/sw.js` (and `src/site/offline.njk` or `src/site/scripts.js` if fallback markup or registration changes).
2. Bump `VERSION` in `src/site/sw.js` whenever cached page semantics change so `activate` discards older caches automatically.
3. Run `yarn build` so generated output reflects current worker and fallback page output.
4. Hard refresh once after deploy to verify the updated worker activates and trims cleanly.

## Related docs

- [`ELEVENTY_CONFIG.md`](ELEVENTY_CONFIG.md) for passthrough copy details that expose `sw.js` at the site root
- [`DEVELOPMENT_SETUP.md`](DEVELOPMENT_SETUP.md) for local workflow and troubleshooting context
