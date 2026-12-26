import re

from brookfield.verify import extract_text, page_diff_ratio, tag_outline, verapdf_failures


def test_both_pass_verapdf_ua2(built):
    assert verapdf_failures(built["wrong"]) == 0
    assert verapdf_failures(built["right"]) == 0


def test_pages_look_the_same(built):
    for page in (1, 2, 3, 4):
        assert page_diff_ratio(built["wrong"], built["right"], page) <= 0.005, page


def test_right_text_has_answers(built):
    text = extract_text(built["right"])
    assert re.search(r"July\s+64%", text)
    assert re.search(r"SMS\s+46%", text)
    assert re.search(r"Riverside\s+Off track", text)


def test_wrong_text_lacks_answers(built):
    text = extract_text(built["wrong"])
    assert "64%" not in text
    assert "46%" not in text
    assert "July" not in text


def test_right_tags_carry_ratings(built):
    outline = "\n".join(tag_outline(built["right"]))
    assert re.search(r'"Riverside"\n\s*TD\n\s*Span \(inline\)\n\s*"Off track"', outline)


def test_wrong_tags_have_no_headings(built):
    assert not [line for line in tag_outline(built["wrong"]) if re.match(r"\s*H\d", line)]


def test_right_tags_have_headings(built):
    heads = [line.strip().split()[0] for line in tag_outline(built["right"]) if re.match(r"\s*H\d", line)]
    assert heads[0] == "H1" and "H2" in heads and "H3" in heads


def test_wrong_figure_alt_is_number(built):
    figures = [line.strip() for line in tag_outline(built["wrong"]) if line.strip().startswith("Figure")]
    assert "Figure [Figure 1]" in figures and "Figure [Table 1]" in figures


def test_versions_recorded(built):
    text = (built["right"].parent / "versions.txt").read_text()
    for needle in ("WeasyPrint", "pikepdf 10.18.5", "veraPDF 1.30", "pdftotext version"):
        assert needle in text
