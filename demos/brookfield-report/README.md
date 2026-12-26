# Brookfield District: one report, built wrong and built right

A fictional four-page report, rendered twice from one template. The two PDFs
look the same. Both pass veraPDF's automated PDF/UA-2 checks. Only one of them
works for someone using a screen reader or for software that reads the text.

Passing the automated checks is not the same as conforming to PDF/UA. The
standard also needs a person to judge whether alt text is meaningful and
whether the reading order makes sense. `brookfield-wrong.pdf` fails those
human checks on purpose.

Every number is invented. Brookfield District does not exist.

## What differs

| | `brookfield-wrong.pdf` | `brookfield-right.pdf` |
|---|---|---|
| Charts | Pictures with alt text "Figure 1", "Figure 2" | The same pictures, with alt text that describes the pattern, then an invisible tagged table of every value laid over each chart |
| Neighbourhood ratings | Symbol only; each symbol's alt text is "Rating" | The symbol is decoration; the rating is invisible text in a tagged table |
| Headings | Styled paragraphs | `H1`–`H3` in order |
| Page 2 reading order | Sidebar, second column, heading, first column | Heading, first column, second column, sidebar |
| Table 1 | A picture of the table, alt text "Table 1" | A tagged table with row and column headers |
| Links and data | None | Figure 1 and Table 1 link to each other; each figure's CSV is attached to it (`AFRelationship /Data`) |

The wrong version's pictures of the pie and the table are made by rendering the
right version's own markup and rasterizing it, the way a screenshot ends up in a
real report. That is also why the pages match.

The invisible tables are ordinary HTML tables laid over each chart, with their
text in a marker colour (`rgb(1, 2, 3)`). `brookfield/finish.py` switches text
drawn in that colour to PDF text rendering mode 3 (`3 Tr`): it stays in the file
and in the tags but is not drawn. Keep the tables narrow with right-aligned row
labels, or text extraction reads them as two columns.

## Build

Needs [uv](https://docs.astral.sh/uv/), Poppler (`pdftotext`, `pdftoppm`,
`pdfinfo`), Pango and veraPDF. On macOS with Homebrew:

    brew install poppler pango verapdf

Then, in this directory:

    ./dev python build.py out          # both PDFs, versions.txt and out/evidence/
    ./dev python -m pytest -q          # rebuilds and checks everything
    ./dev python -m ai.run out         # optional: the Copilot questions (needs GitHub Copilot CLI)

`./dev` sets the library path WeasyPrint needs on Apple Silicon and runs the
command through `uv`.

## What the checks prove

- Both files: zero failed checks in veraPDF's PDF/UA-2 profile.
- The pages look the same: rendered at 100 dpi, no more than 0.5% of pixels
  differ, ignoring drift of one pixel.
- The right file's extracted text pairs "July 64%", "SMS 46%" and Riverside
  with "Off track"; the wrong file's text contains none of them.
- The right file's tags give Riverside's rating as text; the wrong file's give
  a graphic called "Rating".
- Only the right file uses text rendering mode 3, and its overlay text is not
  drawn: the page comparison above would catch it.

They do not test screen reader navigation with people who use one.

## Files

- `data/` the three fictional datasets
- `templates/` the HTML template and stylesheet shared by both variants
- `brookfield/` rendering, graphics, finishing with pikepdf, verification
- `ai/run.py` the fixed questions for GitHub Copilot
- `out/evidence/` extracted text, tag outlines, veraPDF results, page differences and AI results from the published build; `ai-results-first-build.csv` is from the build before the invisible tables
- `spike/NOTES.md` what WeasyPrint needed to pass PDF/UA-2

Code: Apache-2.0, as for the rest of the site's repository. Report content and data: CC BY 4.0. Fonts: IBM Plex Sans and Anton, SIL Open Font Licence (`assets/fonts/`).
