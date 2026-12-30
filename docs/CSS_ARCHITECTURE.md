# CSS architecture

---

## Sass entry point

All styles are compiled from a single entry point:

```
src/components/vf-componenet-rollup/index.scss
```

> **Note:** the directory name `vf-componenet-rollup` (with the transposed letters in "component") is a legacy typo. **Do not rename it** — renaming would break the build and any tooling that references the path by name.

The entry point uses `@use` (not `@import`) to pull in partials:

| Partial | Purpose |
|---|---|
| `normalize` | CSS normalisation reset |
| `kh-content` | Main content, reading measure, margin notes, figures and demo styles |
| `settings` | Sass breakpoint variables |
| `semantic-search` | Keyword and semantic search UI styles |
| `kh-datasheet` | Datasheet register primitives, lists, panels, spec tables and entry foot |
| `kh-dataviz` | Publishing pulse timeline, sequence rail, length gauge and corpus map styles |
| `kh-scrolly` | Pinned-graphic scroll-driven region layout (`.kh-scrolly`) |
| `kh-story` | Full-page story cover, body, colophon and `.kh-story-flow` rules |
| `kh-story-lab` | Experimental chart and workbench styles for `/stats/story-lab/` |
| `kh-photos` | Full-width photograph entry figure and `/photos/` grid styles |
| `kh-cartridge` | Palette, shared shell, homepage cover and article composition |
| `kh-cartridge-system` | Indexes, notes, photos, stories, controls and live reference |
| `kh-collage` | Cut-paper editorial figure (`.kh-collage`) and pointer-parallax rules |

---

The retired ambient-effect source remains in `src/components/kh-ambience/` for the lighting tutorial. It is not imported into the shared bundle.

## Current visual system

The [design guide](../src/site/style-guide/design.njk) explains visual intent.
The [component reference](../src/site/style-guide/components.njk) maintains markup,
variants and usage contracts. Verify implementation against the named Sass module
and template before changing either guide; a live sample does not exercise every
page context.
The base layout defaults to `cartridgeTheme: page`; entry layouts choose their
reading variant. The cartridge mixins are included after the older components,
so stable markup and class names can retain their API while receiving the new
palette and hierarchy. Do not repeat theme flags in every post.

## CSS-free viewing mode

The entire custom stylesheet is scoped under a single root selector:

```scss
body:has(#kh-css-toggle:checked) {
  /* all custom styles go here */
}
```

A visible labeled checkbox control (`#kh-css-toggle`, "CSS — Turn the design off") in the site footer (`src/site/_includes/footer.njk`, checked by default) controls whether styles are applied. When unchecked, the page renders with browser defaults only (and reveals the `.kh-css-off-note` banner at the top of `base.njk`), enabling an inspectable CSS-free reading mode. Standalone documents without the global footer (`/social/*` cards and `/image-generator/`) include a `hidden` checked `#kh-css-toggle` input so they still activate the scope.

**This means every new style rule must be written inside the `body:has(#kh-css-toggle:checked)` block.** Rules placed outside this scope will apply unconditionally and break the CSS-free mode.

The only exceptions are rules that must apply regardless of the toggle, such as `html { scroll-behavior: smooth }` and `@media (prefers-reduced-motion)` which appear before the root selector in `index.scss`.

---

## Breakpoints

Breakpoint variables are defined in `_settings.scss`:

| Variable | Value |
|---|---|
| `$kh-breakpoint--sm` | `600px` |
| `$kh-breakpoint--md` | `846px` |
| `$kh-breakpoint--lg` | `1024px` |
| `$kh-breakpoint--xl` | `1300px` |
| `$kh-breakpoint--sm-down` | `599px` (one below sm) |
| `$kh-breakpoint--md-down` | `845px` (one below md) |
| `$kh-breakpoint--lg-down` | `1023px` (one below lg) |

Use `@media (min-width: $kh-breakpoint--md)` for mobile-first breakpoints.

---

## Nesting and selector limits

The Stylelint configuration enforces:

- **Max nesting depth: 3** for regular rules. Blockless at-rules (`@media`, `@supports`) are exempt and do not count toward the depth.
- **Max compound selectors: 3** per rule.
- **Number precision: 4** decimal places.

Keep selectors flat. Nest only when there is a direct parent–child relationship that cannot be expressed otherwise.

---

## Adding new styles

1. Open (or create) the relevant partial under `src/components/vf-componenet-rollup/`.
2. Place all rules inside the `body:has(#kh-css-toggle:checked)` mixin or block. If you are adding to a partial that is `@include`d by `index.scss`, your rules are already inside that scope as long as you follow the existing file structure.
3. Use `@use` to import any settings variables you need — do not use `@import`.
4. Run `yarn lint:css` before committing to catch nesting depth, compound-selector, and duplicate-selector violations.
5. Run `yarn sass` (or `yarn dev`) to verify the compiled CSS is valid.

---

## Linting

```bash
yarn lint:css         # check all SCSS/CSS files
yarn lint:css:fix     # auto-fix fixable violations
```

The linter is configured in `.stylelintrc.json` using `stylelint-config-recommended-scss` and `@stylistic/stylelint-plugin`.
