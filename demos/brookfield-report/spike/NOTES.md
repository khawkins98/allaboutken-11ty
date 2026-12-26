# Spike: WeasyPrint 70.0 → PDF/UA-2 → veraPDF 1.30.0 — GO

Environment: `export DYLD_FALLBACK_LIBRARY_PATH=/opt/homebrew/lib` and run
`python -m weasyprint` (the `weasyprint` console script fails to load GLib).

First render failed three UA-2 rules; all are avoidable or scriptable:

| Rule | Cause | Fix |
|---|---|---|
| ISO 32005 Table 5 Document-Caption; UA-2 8.2.5.27 | `<figcaption>` becomes a Caption outside a valid parent | Write captions as `<p class="cap">` |
| UA-2 8.8 (bookmarks) | Heading outlines use page destinations | CSS `h1,h2,h3{bookmark-level:none}` |
| UA-2 8.8 (links) | Internal links use named page destinations | pikepdf: replace `/Dest` with a GoTo action carrying `/SD [structElem /XYZ null null null]`, remove `/Names/Dests` |

After the fixes: PASS.

Observed tagging:
- Tag order and content-stream order both follow DOM order; CSS grid placement
  does not change either. `pdftotext -raw` returns the sidebar first when it
  is first in the DOM. So D4 scrambles drawn order and tags together.
- `<p class="h2">` stays `P`; `<h2>` becomes `H2`. `<aside>`, `<figure>` → `NonStruct`.
- `<img alt>` → `Figure` with `/Alt`.
- `<table>` with `<th scope>` → Table/THead/TBody/TR/TH/TD; TH get `/ID`s.
- Link annotation is tagged (`P` > `Link`, `StructParent` set).
- Structure elements have no IDs, so the repair finds link targets by
  structure type and ordinal (e.g. first `Table`, first `Figure`).
