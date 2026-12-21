"""Finish a rendered PDF: structure destinations for links, data files for the right variant."""
from pathlib import Path

import pikepdf
from pikepdf import Array, Dictionary, Name

DATA = Path(__file__).resolve().parents[1] / "data"
ATTACHMENTS = {  # file → (description, how to find its structure element)
    "monthly.csv": ("Monthly share of households reached, the data behind Figure 1 and Table 1", ("Figure", "Line chart")),
    "channels.csv": ("How households confirmed the December test, the data behind Figure 2", ("Figure", "Pie chart")),
    "neighbourhoods.csv": ("2025 rating for each neighbourhood, the data behind Figure 3", ("Table", 2)),
}
# Tables in document order: the line chart's overlay, the pie's overlay, the ratings, Table 1.
LINK_TARGETS = {"table-1": ("Table", 3), "figure-1": ("Figure", "Line chart")}
MARKER = (1 / 255, 2 / 255, 3 / 255)  # the fill colour report.css gives text that should be invisible
SHOW_TEXT = {"Tj", "TJ", "'", '"'}


def _kids(e):
    k = e.get("/K")
    return list(k) if isinstance(k, Array) else [k] if k is not None else []


def _elements(pdf) -> list[Dictionary]:
    out, stack = [], _kids(pdf.Root.StructTreeRoot)
    while stack:
        e = stack.pop(0)
        if isinstance(e, Dictionary) and "/S" in e:
            out.append(e)
            stack[:0] = _kids(e)
    return out


def _find(pdf, kind: str, key) -> Dictionary:
    matches = [e for e in _elements(pdf) if e.S == Name("/" + kind)]
    if isinstance(key, int):
        return matches[key]
    found = [e for e in matches if str(e.get("/Alt", "")).startswith(key)]
    if len(found) != 1:
        raise ValueError(f"expected one {kind} with alt text starting {key!r}, found {len(found)}")
    return found[0]


def _structure_links(pdf) -> None:
    names = pdf.Root.Names.Dests.Names
    dests = {str(names[i]): names[i + 1] for i in range(0, len(names), 2)}
    for page in pdf.pages:
        for annot in page.get("/Annots", []):
            if "/Dest" not in annot:
                continue
            name = str(annot.Dest)
            target = _find(pdf, *LINK_TARGETS[name])
            del annot["/Dest"]
            annot.A = Dictionary(S=Name.GoTo, D=dests[name], SD=Array([target, Name.XYZ, None, None, None]))
    del pdf.Root.Names["/Dests"]


def _attach_data(pdf) -> None:
    for filename, (description, (kind, key)) in ATTACHMENTS.items():
        spec = pikepdf.AttachedFileSpec(pdf, (DATA / filename).read_bytes(), description=description,
                                        filename=filename, mime_type="text/csv", relationship=Name.Data)
        pdf.attachments[filename] = spec
        _find(pdf, kind, key).AF = Array([spec.obj])


def _is_marker(operands) -> bool:
    return len(operands) == 3 and all(abs(float(v) - m) < 1e-3 for v, m in zip(operands, MARKER))


def _hide_marked_text(pdf) -> int:
    """Set text rendering mode 3 (neither fill nor stroke) on text drawn in the marker colour."""
    hidden = 0
    for page in pdf.pages:
        ops, out, fill, saved = pikepdf.parse_content_stream(page), [], False, []
        for operands, op in ops:
            name = str(op)
            if name == "q":
                saved.append(fill)
            elif name == "Q":
                fill = saved.pop() if saved else False
            elif name == "rg":
                fill = _is_marker(operands)
            elif name in {"g", "k", "sc", "scn", "cs"}:
                fill = False
            if name in SHOW_TEXT:
                out.append(([3 if fill else 0], pikepdf.Operator("Tr")))
                hidden += fill
            out.append((operands, op))
        page.Contents = pdf.make_stream(pikepdf.unparse_content_stream(out))
    return hidden


def finish(variant: str, pdf_path: Path) -> Path:
    with pikepdf.open(pdf_path, allow_overwriting_input=True) as pdf:
        if variant == "right":
            if not _hide_marked_text(pdf):
                raise ValueError("the right variant has no invisible table text")
            _structure_links(pdf)
            _attach_data(pdf)
        pdf.save(pdf_path)
    return pdf_path
