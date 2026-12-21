from pathlib import Path

import pikepdf

DATA = Path(__file__).resolve().parents[1] / "data"


def kids(e):
    k = e.get("/K")
    return list(k) if isinstance(k, pikepdf.Array) else [k] if k is not None else []


def struct_elems(pdf):
    out, stack = [], kids(pdf.Root.StructTreeRoot)
    while stack:
        e = stack.pop(0)
        if isinstance(e, pikepdf.Dictionary) and "/S" in e:
            out.append(e)
            stack[:0] = kids(e)
    return out


def data_files(pdf):
    found = {}
    for e in struct_elems(pdf):
        for spec in e.get("/AF", []):
            found[str(spec.UF)] = (str(e.S), spec)
    return found


def test_both_have_four_pages(built):
    for v in ("wrong", "right"):
        assert len(pikepdf.open(built[v]).pages) == 4


def test_right_has_three_data_attachments(built):
    pdf = pikepdf.open(built["right"])
    files = data_files(pdf)
    assert sorted(files) == ["channels.csv", "monthly.csv", "neighbourhoods.csv"]
    for _, spec in files.values():
        assert spec.AFRelationship == pikepdf.Name.Data
        assert str(spec.Desc)


def test_attachments_sit_on_the_right_elements(built):
    files = data_files(pikepdf.open(built["right"]))
    assert files["monthly.csv"][0] == "/Figure"
    assert files["channels.csv"][0] == "/Figure"
    assert files["neighbourhoods.csv"][0] == "/Table"


def test_attached_csv_matches_download(built):
    pdf = pikepdf.open(built["right"])
    for name, (_, spec) in data_files(pdf).items():
        assert spec.EF.F.read_bytes() == (DATA / name).read_bytes()


def test_wrong_has_no_attachments(built):
    pdf = pikepdf.open(built["wrong"])
    assert data_files(pdf) == {}
    assert len(pdf.attachments) == 0


def test_right_links_use_structure_destinations(built):
    pdf = pikepdf.open(built["right"])
    links = [a for p in pdf.pages for a in p.get("/Annots", []) if a.Subtype == "/Link"]
    assert len(links) == 2
    for a in links:
        assert "/Dest" not in a
        assert a.A.S == "/GoTo" and isinstance(a.A.SD[0], pikepdf.Dictionary)
    targets = sorted(str(a.A.SD[0].S) for a in links)
    assert targets == ["/Figure", "/Table"]
