# Perfectly wrong PDF pair Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build two visually identical four-page fictional reports, `wrong` and `right`, that both pass veraPDF's automated PDF/UA-2 checks, measure how people-facing structure and AI answers differ, and put the pair in the post.

**Architecture:** One Jinja2 HTML template and one stylesheet render both variants through WeasyPrint (`pdf/ua-2`); the variant flag controls DOM order, tag types, alt text, raster vs live text, tables and links. A pikepdf finishing step adds associated CSVs and any structure repairs the spike shows are needed. A verification module and a Copilot runner produce the evidence the post cites.

**Tech Stack:** Python via `uv`, WeasyPrint, Jinja2, CairoSVG, pikepdf 10.18.5, pypdf 7.4.2, Pillow, pytest; Poppler (`pdftotext`, `pdftoppm`); veraPDF 1.30.4 (Homebrew); GitHub Copilot CLI 1.0.130-1.

**Spec:** `docs/superpowers/specs/2026-12-21-perfectly-wrong-pdf-design.md`

## Global Constraints

- Both PDFs: veraPDF 1.30.4, `verapdf -f ua2`, zero failed checks.
- Claim wording in the post: "passes veraPDF's automated PDF/UA-2 checks", never "PDF/UA compliant".
- Every page carries the label "Fictional data". No real organization names, logos or branding.
- Visually indistinguishable: per-page renders at 100 dpi differ by at most 0.5% of pixels, with a per-pixel channel difference threshold of 32.
- Copilot: CLI 1.0.130-1, `--model mai-code-2-flash`, `--no-custom-instructions --disable-builtin-mcps --deny-tool url --deny-url 'https://*' --deny-url 'http://*'`; text runs add `--deny-tool shell`; attachment runs add `--allow-tool shell --allow-tool read --attachment <pdf>`; flags passed as a shell array (zsh does not word-split). Empty-request baseline: 18,800 input tokens.
- Source in `demos/brookfield-report/`; published outputs in `src/site/images/blog/warning-coverage/`.
- Commit prefixes allowed by the hook: `content | feature | fix | ci | chore`; subject ≤ 72 chars, no trailing period.
- Footnotes state exactly what the real report did and how the planted defect differs.

## Fixed data (copied into CSVs in Task 1)

- `monthly.csv`: identical bytes to the existing `src/site/images/blog/warning-coverage/warning-coverage.csv` (2025-01 … 2025-12: 42, 45, 49, 55, 61, 68, 64, 58, 66, 72, 78, 84).
- `channels.csv` (how households confirmed receipt, December, %): SMS 46, App 27, Phone call 15, Siren and radio 12.
- `neighbourhoods.csv` (2025 rating): Old Town on track; Hillcrest on track; Millbrook marginal; Eastfield marginal; Riverside off track. Symbols: on track = solid green dot; marginal = hollow amber circle; off track = solid red triangle.
- Fixed AI questions:
  1. "What share of households were reached in July?" → 64%
  2. "Which neighbourhood is rated off track?" → Riverside
  3. "What share of households confirmed receipt by SMS?" → 46%

## Review Focus

1. Font fallback differing between variants (e.g. live text vs rasterized labels) silently breaks "looks the same" → pixel-diff test in Task 5.
2. `wrong` leaking an answer as text (caption, alt text, metadata, CSV) defeats the comparison → text-absence tests in Task 5.
3. Attached CSV differing from the download (line endings, BOM) → byte-equality test in Task 4.
4. A Copilot run that errors or times out recorded as an answer → runner marks `Execution failed`/non-zero exit as `ERROR`, test in Task 6.
5. Tool versions drifting between spike and final build → `versions.txt` written by the build and checked in Task 5.

---

### Task 0: Spike — can WeasyPrint pass PDF/UA-2? (go/no-go)

**Files:**
- Create: `demos/brookfield-report/spike/page2.html`, `demos/brookfield-report/spike/NOTES.md`

- [ ] **Step 1: Install tools**

Run: `brew install verapdf pango && verapdf --version`
Expected: a line containing `1.30.4`.

- [ ] **Step 2: Render a rough page 2** (two columns, an SVG chart with `<img alt>`, an `h2`, a tagged table) with
`uv run --with weasyprint weasyprint --pdf-variant pdf/ua-2 spike/page2.html spike/page2.pdf`

- [ ] **Step 3: Validate**

Run: `verapdf -f ua2 --format text spike/page2.pdf`
Expected for GO: `PASS`. Otherwise list each failed rule in `NOTES.md` and try a pikepdf repair for each; GO if all are repairable by script.

- [ ] **Step 4: Record** in `NOTES.md`: WeasyPrint version, failed rules and repairs, whether `<p>` styled as heading and DOM-reordered columns survive into tags and content-stream order (`pdftotext -raw`), and how WeasyPrint tags `<img>` alt and `<table>` headers.

**STOP if NO-GO:** report to Ken before any fallback (spec: Build sequence and fallback).

- [ ] **Step 5: Commit** `chore: Spike WeasyPrint PDF/UA-2 output for the demo pair`

### Task 1: Data and project skeleton

**Files:**
- Create: `demos/brookfield-report/pyproject.toml`, `data/monthly.csv`, `data/channels.csv`, `data/neighbourhoods.csv`, `brookfield/__init__.py`, `brookfield/data.py`, `tests/test_data.py`

**Interfaces:**
- Produces: `load_monthly() -> list[tuple[str, int]]`, `load_channels() -> list[tuple[str, int]]`, `load_neighbourhoods() -> list[tuple[str, str]]` (rating values exactly `"on track" | "marginal" | "off track"`).

- [ ] **Step 1: Failing tests** `test_monthly_matches_published_csv` (bytes equal to `src/site/images/blog/warning-coverage/warning-coverage.csv`), `test_channels_sum_to_100` (`== [("SMS",46),("App",27),("Phone call",15),("Siren and radio",12)]`), `test_one_neighbourhood_off_track` (only `("Riverside","off track")`).
- [ ] **Step 2: Run** `uv run pytest tests/test_data.py -v` → FAIL.
- [ ] **Step 3: Implement** the CSVs and loaders (`csv.DictReader`; `pyproject.toml` pins weasyprint (spike version), jinja2, cairosvg, pikepdf==10.18.5, pypdf==7.4.2, pillow, pytest).
- [ ] **Step 4: Run** → PASS.
- [ ] **Step 5: Commit** `chore: Add Brookfield demo data and loaders`

### Task 2: Graphics

**Files:**
- Create: `brookfield/graphics.py`, `assets/illustration.svg`, `assets/icon-household.svg`, `tests/test_graphics.py`

**Interfaces:**
- Consumes: Task 1 loaders.
- Produces: `line_chart_svg(monthly) -> str`, `pie_svg(channels, labels: bool) -> str`, `rating_symbol_svg(rating) -> str`, `rasterize(svg: str, width_px: int) -> bytes` (PNG via CairoSVG).

Line chart labels January, June, August and December values only; July is unlabelled (spec). Pie with `labels=True` draws percentages inside slices; `right` draws the same pie with `labels=False` and overlays live text at identical positions (`pie_label_positions(channels) -> list[tuple[str, float, float]]`, also produced here).

- [ ] **Step 1: Failing tests** `test_line_chart_has_no_july_label` (`"64%" not in svg`), `test_pie_labels_toggle` (`"46%" in pie_svg(..., True)` and not in `pie_svg(..., False)`), `test_rasterize_returns_png` (starts with `b"\x89PNG"`).
- [ ] **Step 2: Run** → FAIL. **Step 3: Implement.** **Step 4: Run** → PASS.
- [ ] **Step 5: Commit** `chore: Draw charts, symbols and icons for the demo pair`

### Task 3: Template and variants

**Files:**
- Create: `templates/report.html.j2`, `templates/report.css`, `brookfield/render.py`, `tests/test_render.py`

**Interfaces:**
- Consumes: Tasks 1–2.
- Produces: `render_html(variant: Literal["wrong","right"]) -> str`, `render_pdf(variant, out: Path) -> Path` (WeasyPrint, `pdf_variant="pdf/ua-2"`, document title "Brookfield District: flood warning coverage 2025", `lang="en-GB"`).

Variant differences (spec defect table; everything else identical):

| | `wrong` | `right` |
|---|---|---|
| D1 Figures 1–2 | `<img>` PNG, alt `Figure 1` / `Figure 2` | same PNG for Figure 1 with descriptive alt ending "…Table 1 on page 3 lists every month."; Figure 2 pie unlabelled image + live-text labels |
| D2 Ratings | symbol `<img>` alt `Rating` per row, no text | symbol plus visually hidden-in-layout but tagged rating text (method must not change pixels) |
| D3 Headings | `<p class="h1/h2/h3">` | `<h1>`–`<h3>` sequential, same classes |
| D4 Page 2 order | DOM: sidebar, column 2, heading, column 1, figures | DOM: heading, column 1, column 2, figures, sidebar; CSS grid places both identically |
| D5 Table 1 | PNG of the table, alt `Table 1` | `<table>` with `<th scope="col">` and `<th scope="row">` |
| D6 Links | none | Figure 1 → Table 1 and back |

- [ ] **Step 1: Failing tests** `test_wrong_has_no_heading_elements`, `test_right_headings_sequential` (`h1` then `h2` before any `h3`), `test_wrong_page2_dom_order` (sidebar index < column-1 index), `test_right_table_has_row_headers`, `test_wrong_html_has_no_answers` (none of `"64%"`, `"Riverside"` adjacent to `"off track"`, `"46%"` in text nodes or alt).
- [ ] **Step 2: Run** → FAIL. **Step 3: Implement.** **Step 4: Run** → PASS.
- [ ] **Step 5: Commit** `chore: Template the wrong and right report variants`

### Task 4: Finishing with pikepdf

**Files:**
- Create: `brookfield/finish.py`, `tests/test_finish.py`, `build.py`

**Interfaces:**
- Consumes: `render_pdf`.
- Produces: `finish(variant, pdf: Path) -> Path` (in place); `build.py` CLI `uv run python build.py` writing `out/brookfield-wrong.pdf`, `out/brookfield-right.pdf`, `out/versions.txt`.

`right`: attach `monthly.csv` to the Figure 1 structure element, `channels.csv` to Figure 2, `neighbourhoods.csv` to Figure 3, each `AFRelationship /Data` with `Desc`; ensure link destinations are structure destinations; apply the spike's repairs. `wrong`: spike repairs only.

- [ ] **Step 1: Failing tests** `test_right_has_three_data_attachments` (relationship `/Data`, each with `Desc`), `test_attached_csv_matches_download` (bytes equal to `data/*.csv`), `test_wrong_has_no_attachments`, `test_both_have_four_pages`.
- [ ] **Step 2: Run** → FAIL. **Step 3: Implement.** **Step 4: Run** → PASS.
- [ ] **Step 5: Commit** `chore: Finish the demo PDFs with data attachments and links`

### Task 5: Verification

**Files:**
- Create: `brookfield/verify.py`, `tests/test_verify.py`

**Interfaces:**
- Produces: `verapdf_failures(pdf) -> int`, `page_diff_ratio(a, b, page) -> float`, `extract_text(pdf) -> str` (`pdftotext` default), `tag_outline(pdf) -> list[str]` (structure types in order, with Alt), written to `out/evidence/<variant>-tags.txt` and `<variant>-text.txt`.

- [ ] **Step 1: Failing tests**
  - `test_both_pass_verapdf_ua2` → `verapdf_failures(...) == 0` for both.
  - `test_pages_look_the_same` → `page_diff_ratio(...) <= 0.005` for pages 1–4.
  - `test_right_text_has_answers` → `"July"` and `"64%"` on one line; `"Riverside"` with `"off track"`; `"46%"`.
  - `test_wrong_text_lacks_answers` → none of the above.
  - `test_wrong_tags_have_no_headings`, `test_wrong_figure_alt_is_number` (`Alt == "Figure 1"`).
  - `test_versions_recorded` → `out/versions.txt` lists weasyprint, pikepdf 10.18.5, veraPDF 1.30.4, Poppler.
- [ ] **Step 2: Run** → FAIL. **Step 3: Implement.** **Step 4: Run** `uv run python build.py && uv run pytest -v` → all PASS.
- [ ] **Step 5: Commit** `chore: Verify the demo pair against veraPDF, renders and text`

### Task 6: Copilot runs

**Files:**
- Create: `ai/run.py`, `tests/test_ai_parse.py`, output `out/evidence/ai-results.csv`

**Interfaces:**
- Produces: `parse_copilot_output(text: str) -> dict` with keys `answer`, `input_tokens`, `output_tokens`, `status` (`OK` | `ERROR`); `run_all() -> Path`.

Protocol: 3 questions × 2 variants × (attachment ×3 + full-text ×1) = 24 sessions, one question per session, fresh temp directory each, prompts formed exactly like the Figure 3 test ("According to the attached report, … If you cannot establish the figure, say so." / "Using only the report text below, …"). Plus one empty-request baseline. Columns: variant, question, mode, run, status, answer, input_tokens, output_tokens, correct (manual Y/N column left blank for Ken's check).

- [ ] **Step 1: Failing tests** `test_parse_tokens` (`"Tokens     ↑ 41.3k • ↓ 153"` → 41300, 153), `test_parse_cached_tokens` (`"↑ 19.0k (9.7k cached) • ↓ 61"` → 19000, 61), `test_parse_execution_failed_is_error`.
- [ ] **Step 2: Run** → FAIL. **Step 3: Implement.** **Step 4: Run** → PASS.
- [ ] **Step 5: Run** `uv run python ai/run.py` → 25 rows, no `ERROR` (rerun only errored rows, noting reruns).
- [ ] **Step 6: Commit** `chore: Run the fixed Copilot questions on both demo PDFs`

### Task 7: Publish files and kit

**Files:**
- Create: `src/site/images/blog/warning-coverage/brookfield-wrong.pdf`, `brookfield-right.pdf`, `brookfield-kit.zip`, `src/site/images/blog/brookfield-pages.png` (all four pages side by side, from `right` at 100 dpi)
- Delete: `src/site/images/blog/warning-coverage/warning-coverage.pdf`, `warning-coverage.docx`
- Keep: `warning-coverage.csv`, `experimental-overlay.pdf`, `placement-kit.zip`

Kit = `demos/brookfield-report` minus `.venv`, `__pycache__`, `spike/`, plus `out/`; a `README.md` with the run commands and the claim wording.

- [ ] **Step 1:** Run `grep -rn "warning-coverage.pdf\|warning-coverage.docx" src/` → only the post (fixed in Task 8).
- [ ] **Step 2:** Copy, zip, create the PNG; `unzip -l` shows `build.py`, `templates/`, `data/`, `out/evidence/`.
- [ ] **Step 3: Commit** `content: Publish the wrong and right demo PDFs and kit`

### Task 8: Post update

**Files:**
- Modify: `src/site/posts/20261221-machine-actionable-pdfs.njk` (worked-example section, `associated-data` FAQ, `table-placement` mentions of "the report")

- [ ] **Step 1:** Replace `<h2 id="worked-example">` section with the pair: pages image (alt describes the four pages), downloads (wrong PDF, right PDF, kit), the defect table with footnotes per Global Constraints, "what a screen reader follows" and "what pdftotext returns" excerpts from `out/evidence/`, veraPDF result, AI results and token counts from `ai-results.csv` reported as found (spec: report whatever happens).
- [ ] **Step 2:** Rewrite `associated-data` build description (WeasyPrint + pikepdf, versions from `versions.txt`); drop LibreOffice/Word references that no longer apply.
- [ ] **Step 3:** `yarn build && yarn lint:links && yarn lint:images` → all pass; `grep -c "PDF/UA compliant" <post>` → 0.
- [ ] **Step 4: Commit** `content: Replace the July example with the wrong and right pair`, push, confirm PR checks pass, update PR test plan.
