# Hosting media on media.allaboutken.com

`https://media.allaboutken.com/` is Ken's own static host for screenshots, GIFs
and short clips: assets that shouldn't live in this repo, or that are also
used outside the site (GitHub issues, other projects). Files are uploaded with
a command on Ken's machine called `media-upload`.

**The upload tool is private, and only works from Ken's machine.** It lives in
Ken's private infrastructure repository and isn't part of this repo. Nothing
here, and nothing you add, should describe how uploads reach the server.

## When to use it, and when not to

**Keep post images in this repo by default** (`src/site/images/blog/`, see
[CLAUDE.md](../CLAUDE.md) → *Image paths are rewritten at build time*). In-repo
images go through the Eleventy image transform, which gives responsive sizes,
modern formats and `lint:images` coverage. They are also versioned with the post.

Use `media.allaboutken.com` for:

- **Short video clips and animated GIFs,** which are too heavy for the repo and
  aren't transformed anyway.
- **Assets shared beyond the site,** such as the same screenshot in a post and
  a GitHub issue.
- **Images you'll want to update in place** under a stable URL (see `--name`
  below).

Don't use it for:

- **Hero images.** The frontmatter `image` field expects a local `/blog/…` path.
- **Anything that isn't public yet.** Everything uploaded is publicly
  reachable as soon as it's uploaded, whether or not the post is published.

## For agents: check before you plan around it

```bash
command -v media-upload
```

**If that prints nothing, stop and ask Ken.** Don't try to upload another way
(no `scp`, `ssh`, `curl` or API calls), don't go looking for server or
credential details, and don't recreate the tool. Tell Ken which files you
would upload and what you'd name them, and leave the URLs as clearly marked
placeholders (for example `TODO-MEDIA-URL`) until he has run the command.

If uploads fail with a connection or SSH error, report it to Ken. Uploads only
work from his usual network, and that's expected, not something to work around.

## Usage

```bash
media-upload --url screenshot.png                       # prints the URL; copies it to the clipboard
media-upload --url --name blog/<post-slug>/demo.mp4 demo.mp4   # chosen, replaceable path
media-upload --dry-run screenshot.png                   # check and name only; nothing uploaded
```

The URL is printed on stdout, one line per file. Without `--url` the clipboard
gets a Markdown `![](…)` link for images. Posts here are Nunjucks, so use
`--url` and write the HTML below.

| Option | Effect |
|---|---|
| *(default)* | Content-hash name such as `https://media.allaboutken.com/3f9a1c0d2b7e.png`. Permanent and cached for a year; a changed file gets a new URL. Uploading the same file again gives the same URL. |
| `--name PATH` | Publishes at `https://media.allaboutken.com/n/PATH`. `PATH` is lowercase `a-z 0-9 . _ -`, with `/` between folders, and must end in the file's own extension. For this site use `blog/<post-slug>/<file>`. One file per run. |
| `--force` | With `--name`: replace an existing file. Without it, an existing name is refused. |
| `--url` | Copy bare URLs to the clipboard instead of Markdown. |
| `--dry-run` | Run every check and print the would-be URL without uploading. |

**Allowed types:** `png jpg gif webp avif svg mp4`. Before uploading, the tool:

- strips metadata, including GPS and dates;
- keeps colour profiles and image orientation;
- refuses files whose content doesn't match their extension;
- refuses SVGs that contain editor metadata, local paths, embedded `data:`
  content or character entities.

`webm` and `heic` are refused, so convert to `mp4` or `jpg` first. Audio in an
MP4 is kept, so remove it first if it shouldn't be public.

**Choosing a name style.** Use the default hash name for anything that won't
change. Use `--name` for an image you expect to update, like a diagram that
evolves. A `--name` replacement shows up at Cloudflare straight away, but a
browser that already loaded the old version may keep showing it for up to
about two hours.

## Embedding in a post

**Every `<img>` pointing at `media.allaboutken.com` must carry
`eleventy:ignore`.** Without it the image transform tries to fetch and
re-encode the remote file at build time and emits a `/.11ty/image/?src=…` URL
that 404s in production. See [CLAUDE.md](../CLAUDE.md) → *Live remote images
must carry `eleventy:ignore`*. Write HTML, not Markdown image syntax, so the
attribute can be added:

```html
<figure>
  <img eleventy:ignore src="https://media.allaboutken.com/3f9a1c0d2b7e.png" width="1280" height="800" loading="lazy" alt="Describe what the image shows.">
  <figcaption class="kh-figure__caption">Caption text. Own work.</figcaption>
</figure>
```

- **Set `width` and `height`** to the file's real pixel size, so the layout
  doesn't jump. On macOS: `sips -g pixelWidth -g pixelHeight file.png`.
- **Write real `alt` text,** as for any image.
- **Credit Ken's own media as "Own work."** (see CLAUDE.md → *Image
  attribution*).

Short clips go in `<video>`, which the image transform doesn't touch:

```html
<figure>
  <video src="https://media.allaboutken.com/n/blog/<post-slug>/demo.mp4" width="1280" height="720" controls muted playsinline preload="metadata"></video>
  <figcaption class="kh-figure__caption">What the clip shows. Own work.</figcaption>
</figure>
```

Use `autoplay loop muted playsinline` (no `controls`) only for short,
silent, GIF-like loops. Respect reduced motion in any surrounding script.

## Checking it

- `yarn build`, then `grep -rl "\.11ty/image" build --include="*.html"` should
  print nothing. If it lists the page, an `eleventy:ignore` is missing.
- Open the URL directly: it should load from anywhere, with no login.
- `allaboutken.com` sets no Content-Security-Policy, and the service worker
  only handles same-origin navigations, so neither interferes with these
  files. If either changes, `media.allaboutken.com` needs allowing for
  `img-src` and `media-src`.

## Removing or changing a file

Only Ken can delete files. Ask him, and say which URL. Hashed files are never
replaced: upload the new version and update the link. `--name` files can be
replaced with `--force`.
