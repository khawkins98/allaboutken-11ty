# Perfectly wrong, perfectly right: a demonstration PDF pair

Design for the worked example in the draft post
`src/site/posts/20261221-machine-actionable-pdfs.njk` (PR #203).

## Intent

The post argues that a report can satisfy automated accessibility checks and
still fail people and machines, and proposes a publishing brief to close that
gap. Its real-world evidence is messy: the UN SDG Report 2025 fails PDF/UA
outright, and Anthropic's *Evidence from scaling agents at Anthropic* makes no
PDF/UA claim. Neither is a clean demonstration.

So we build a controlled pair. Two versions of one fictional four-page report
that **look the same** and **both pass veraPDF's automated PDF/UA-2 checks**.
One is "perfectly wrong": its alt text is present but useless, its values live
only in pictures, its reading order is scrambled. The other follows the
publishing brief. The SDG and Anthropic reports then serve as evidence that
every planted defect occurs in the wild.

Success: a reader opens both files, sees no difference, and then sees in the
post what a screen reader would get, what text extraction returns, and how an
AI assistant answers fixed questions. The contrast makes the case for the brief
without the reader having to trust a messy real-world example.

## Goals

- Two PDFs, `wrong` and `right`, rendered from one source so they are visually
  indistinguishable.
- Both pass veraPDF 1.30.4 automated checks for PDF/UA-2 with zero failures.
- Each planted defect in `wrong` is footnoted in the post to its real-world
  sighting (SDG or Anthropic) or a close analogue, stated precisely. A defect
  with no sighting or analogue is dropped.
- The machine-relevant differences are in the **content** (values in raster
  images vs live text; drawn order), not only in tags, because text extractors
  largely ignore tags.
- Reproducible: a downloadable kit with source, build script and results.
- Replaces the current two-page Brookfield worked example, reusing its data.

## Non-goals

- Claiming `wrong` conforms to PDF/UA. It passes the **automated** checks
  only; PDF/UA also requires human judgement on alt text and reading order,
  which `wrong` fails. The post says this explicitly.
- Screen reader user testing (still an open item before publication).
- Testing many AI models. Copilot runs are labelled as anecdote.
- InDesign or Word production routes.

## Anti-goals (would make this a failure even if it works)

- A strawman: defects that no real publisher produces.
- Any visible difference between the two versions.
- `wrong` failing veraPDF, which would reduce it to "a broken file" — exactly
  the weakness of the SDG example.
- Real organizations' names, logos or branding.

## Constraints

- veraPDF installed via `brew install verapdf` (formula 1.30.4, matching the
  version the post already cites; pulls OpenJDK because local Java is a stub).
  Validate with `verapdf -f ua2`.
- Avoid what fails UA-2 in veraPDF: missing or empty Alt, untagged content,
  missing title or `DisplayDocTitle`, the bare `H` tag, irregular table rows,
  internal links whose destinations are not structure destinations, embedded
  files without `AFRelationship` or `Desc`.
- Skipped heading levels have no UA-2 rule, so they are allowed as a defect.
- All data fictional and labelled so on every page.
- Site gotchas: PNG previews used in the post go through the image transform;
  PDFs, CSVs and the ZIP are plain downloads.

## Approaches considered

1. **HTML/CSS rendered with WeasyPrint (chosen by Ken).** One template and
   stylesheet, a variant flag, pixel-comparable output, full control over DOM
   order (which drives both tag order and drawn order) and over what is live
   text vs raster. Risk: WeasyPrint's UA-2 output is unproven against veraPDF;
   real publishers rarely produce reports this way (mitigated by footnoting
   each defect to the wild).
2. Extend the Word → LibreOffice → pikepdf pipeline. Most realistic and already
   proven for UA-2, but multi-column icon layouts are painful and two
   identical-looking files with different structure would fight the tool.
   Kept as the fallback if WeasyPrint cannot pass UA-2.
3. Typst. Scriptable, but tagged export supports PDF/UA-1 only.

## The report

"Brookfield District: flood warning coverage 2025" (fictional). A4, four
pages, the same design in both versions.

| Page | Content |
|---|---|
| 1. Cover | Title, district, year, a decorative illustration, two headline figures in large type ("84% of households reached in December", "12 monthly tests"), "Fictional data" label. |
| 2. Findings (multi-column) | Two text columns with section headings; a sidebar callout; **Figure 1**: monthly coverage line chart (existing 12 values, July unlabelled); **Figure 2**: pie chart of how households confirmed receipt (SMS, app, phone call, siren-and-radio; new fictional shares, printed as labels on the slices); an icon row ("8 in 10 households…", one icon per 10%). |
| 3. Neighbourhoods and annex | **Figure 3**: a grid of five neighbourhoods each rated by coloured symbol only (on track / marginal / off track, legend below, SDG-style); **Table 1**: the 12 monthly values; method note. |
| 4. Back cover | Contact block, how to cite, data availability statement, licence, "Fictional data". |

Data: the existing `warning-coverage.csv` (monthly values) plus two new small
fictional datasets (channel shares; neighbourhood ratings), each a CSV.

## Planted defects in `wrong`, and the fix in `right`

| # | `wrong` | Real-world sighting | `right` |
|---|---|---|---|
| D1 | Figure 1 and 2 are raster images; values exist only as pixels; alt text "Figure 1", "Figure 2" | Anthropic: 16 raster figures, alt "Figure N" | Same pictures, with descriptive alt text that summarizes the pattern and points to Table 1; pie labels drawn as live text |
| D2 | Neighbourhood ratings carried only by symbol colour/shape; legend separate | SDG p. 45: hollow amber circle, legend apart | Each rating has its text label in the tagged content (visually unchanged, e.g. text matched to the symbol, or a tagged table behind the grid — builder's call, provided the look is unchanged) |
| D3 | Visual headings tagged as `P` | SDG: 149 `Heading_-_Primary` mapped to `P` | `H1`–`H3`, sequential |
| D4 | Drawn order and tag order scrambled across columns on page 2 (sidebar and column 2 before column 1) | SDG p. 4: introduction drawn at position 31 of 53 (stream order; SDG's tags were correct — note this difference in the post) | Logical order: heading, column 1, column 2, figures, sidebar |
| D5 | Table 1 is an image, alt "Table 1" | Anthropic pattern (figure-number alt on a raster) | Real tagged table with header row and row headers |
| D6 | No links between figures and Table 1; no data files | Both reports: no tables, no embedded files | Figure ↔ table links (structure destinations), CSVs associated with each figure (`AFRelationship /Data`) and offered as separate downloads |

Dropped pending a real sighting: meaningful icons marked as artifacts. The icon
row is present in both versions; in both, its meaning is also stated in the
adjacent text, so it is not a planted defect.

## Fixed questions for the AI test

Asked of both versions, written before the runs, fresh sessions, Copilot CLI
1.0.130-1 with MAI Code 2 Flash, web denied:

1. What share of households were reached in July? (Unlabelled on the chart; only in Table 1.)
2. Which neighbourhood is rated off track? (Symbol only in `wrong`.)
3. What share of households confirmed receipt by SMS? (Pie label.)

Protocol (builder's call, matching the Figure 3 test): one question per
session. For each version and question: PDF attached ×3, whole-report text from
default `pdftotext` ×1. That is 3 questions × 2 versions × 4 = 24 sessions.
Record answers and token counts as in the Figure 3 test (subtract the
18,800-token empty-request baseline).

## Evidence to produce for the post

- One shared image of the pages (they look the same).
- Per version: a short "what a screen reader would follow" (tag tree outline)
  and "what `pdftotext` returns" for page 2.
- veraPDF UA-2 summaries for both (0 failures).
- The defect table above, with footnotes to SDG/Anthropic.
- The AI results and token counts.

## Post changes

- The "Can you recover the July figure?" section becomes the pair: download
  both, compare, then the evidence.
- The `associated-data` FAQ answer describes the new build (WeasyPrint +
  pikepdf) instead of LibreOffice.
- The old `warning-coverage.pdf` and `.docx` are replaced by the pair and the
  kit. The invisible-table experiment and its downloads stay as they are.
- The claim is always "passes veraPDF's automated PDF/UA-2 checks".

## Build sequence and fallback (builder's call)

Start with a short spike: render a one-page variant of page 2 through
WeasyPrint with `--pdf-variant pdf/ua-2` and run veraPDF. Scripted pikepdf
repairs after WeasyPrint are acceptable, including tag-tree edits (role maps,
alt text, table headers, PDF 2.0 setup), as long as they live in the kit's
build script and the FAQ describes them. Fall back to Word → LibreOffice only
if a UA-2 pass is not achievable from WeasyPrint output; in that case come back
to Ken before relaxing the identical-look goal.

## Decided by Ken

- Build a controlled pair; real reports become supporting evidence.
- Same visual design for both; only structure and content encoding differ.
- WeasyPrint route.
- veraPDF installed locally is fine.
- Close analogues of real-world defects are allowed. Each footnote states
  exactly what the real report did and how the planted defect differs (e.g.
  "SDG: drawn order scrambled, tags correct; here the tags are scrambled too").
  D4–D6 stay as designed.
- Report the AI results whatever they show. Question 2 relies on a symbol, as
  in the SDG case; the questions are not tuned after the runs to make `wrong`
  fail. If the attached-PDF runs do not differ, the post says so and the
  contrast rests on extracted text and token cost.

## Builder's calls (flagged in the design)

- Reuse the Brookfield subject and data (my call: keeps continuity with the existing post).
- Annex table appears in both versions; image in `wrong`, real table in `right` (my call: keeps the pages identical).
- Target UA-2 only (my call: one profile, simpler claim).
- Source lives in `demos/brookfield-report/` at the repo root (outside Eleventy's `src/site` input); built PDFs, CSVs and the kit ZIP go to `src/site/images/blog/warning-coverage/`.
- Left to the builder: exact fonts (open licence, embedded), colours, illustration and icon art (simple original SVG), chart rendering method, raster resolution, the pixel-diff tolerance used to prove the versions look the same, and how pikepdf finishes links and attachments.
