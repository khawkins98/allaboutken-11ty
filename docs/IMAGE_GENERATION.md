# Image generation

Generate hero images for blog posts using Together AI's FLUX.2-dev model via the browser-based image generator at `/image-generator/`. Posts also use Gemini (Nano Banana) for the same Japanese blockprint style when generating hero art outside the browser tool.

Style is Japanese blockprint -- high-contrast black ink woodcut on cream with sparse warm amber accent.

## Setup

1. Get an API key at <https://api.together.ai/settings/api-keys>
2. Open `/image-generator/` in your browser and paste the key (check "Remember in this browser" to save it in localStorage)

## Workflow

1. Write your subject prompt -- go abstract and evocative, not literal. One subject per image.
2. Optionally add reference images to guide style, composition, or combine elements from multiple sources.
3. Adjust guidance and steps if needed (defaults: guidance 1.5, steps 20)
4. Click Generate -- three images render sequentially (~60--90s; first image at ~25s so you can start judging the prompt while the rest generate)
5. Click an image to select it, then drag the corner handles to crop and adjust Saturation, Contrast, Hue, Black point, or White point with the built-in sliders if needed
6. Enter a descriptive filename (no `.jpg`), click Save -- the browser prompts you to save to `src/site/images/blog/`
7. Copy the frontmatter snippet and paste it into your post
8. Write real `altext` and `image_meta.text` after reviewing the actual image (the snippet marks both `text` and `altext` as `[DRAFT]`)

The URL updates as you change options, so setups are bookmarkable. See the Tips & FAQ at the bottom of the page for cost, reference images, steps, and reproducibility.

## Writing prompts

Go abstract and evocative, not literal. "A lone sailboat on open water, no harbor or dock visible" is a better image for a search post than "a search results page." Think about the feeling of the post, not its subject matter.

One subject per image. The blockprint style does the visual heavy lifting -- the prompt just needs a clear composition. Birds, kites, sailboats, paths, rivers, and seeds work well. Screens and interfaces don't.

FLUX.2-dev can't render text. The style prefix already includes "no text, no words." Don't try to work around this. Don't prompt for named people or brands either.

### Prompts that worked

For a post about site search without external services:
- "a lone sailboat on open water, no harbor or dock visible, just horizon"
- "a kite flying high with its string cut, drifting freely against clouds"
- "paths worn into grass by footsteps, no paved road, just natural routes"

For a post about governance transformation:
- "a cracked wall with light flooding through the gap"
- "roots breaking through pavement and reaching toward open air"
- "footprints leading away from a maze, out into open ground"

## Image credits

`image_meta.credit` renders as `<small class="kh-figure__credit">` and `image_meta.text` renders as `<figcaption class="kh-figure__caption">` beneath the hero image. Both are output with `| safe` (and `text` passes through `| emdash`), so inline HTML links work.

### AI-generated image

Scene description (written after seeing the result, not the prompt verbatim) in `text`, with the FLUX.2-dev attribution in `credit`:

```yaml
image_meta:
  text: "Glowing points in a dark field -- vectors finding each other by meaning, not by name."
  credit: "Image made with <a href='https://huggingface.co/black-forest-labs/FLUX.2-dev'>FLUX.2-dev</a>."
  altext: 'Woodcut-style print of glowing amber and white orbs scattered across a dark background with rough white hatching marks'
```

For hero art generated with Gemini (Nano Banana):

```yaml
image_meta:
  text: "Nine knotted steps combed out into three clean lines."
  credit: "Image generated with Gemini (Nano Banana)."
  altext: "Woodcut-style print on cream paper showing a dense tangle of dark knotted black-ink ropes on the left untangling cleanly into three crisp parallel warm amber cords stretching to the right."
```

### Ken's own photo

Location/scene context in `text` and `"Own work."` in `credit`:

```yaml
image_meta:
  text: "At Bangkok's OneSiam Skywalk — multiple pathways converging in a complex urban transit hub."
  credit: "Own work."
  altext: "Escalators and elevated walkways at Bangkok's OneSiam Skywalk — multiple pathways converging in a complex urban transit hub"
```

### Screenshot or own creation

Same as own photo: scene/context description in `text` and `credit: "Own work."`.

### Writing credits

Describe the image as rendered, not what the prompt asked for. `altext` describes what a viewer sees -- write both fields after looking at the actual image. The generator marks both `text` and `altext` with `[DRAFT — ...]` placeholders to remind you.

The FLUX.2-dev attribution string is baked into the generator's `CONFIG` object (in `src/site/image-generator.njk`).

## Post-processing

The Save dialog writes the cropped and level-adjusted JPEG into `src/site/images/blog/`:

- **Crop** -- use the in-browser crop handles before saving; a tighter crop almost always looks better as a hero image.
- **Levels and colour** -- use the built-in Saturation, Contrast, Hue, Black point, and White point sliders right under the crop canvas if the generated print looks too flat or too hot (no external image editor required).

Don't worry about resizing, format conversion, or compression. Eleventy's image plugin handles all of that at build time.
