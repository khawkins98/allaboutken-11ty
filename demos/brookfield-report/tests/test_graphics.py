from brookfield.data import load_monthly, load_channels
from brookfield.graphics import (line_chart_svg, pie_svg, pie_label_positions,
                                 rating_symbol_svg, rasterize, rasterize_html)


def test_line_chart_has_no_july_label():
    svg = line_chart_svg(load_monthly())
    assert "64%" not in svg
    for shown in ("42%", "68%", "58%", "84%"):
        assert shown in svg


def test_pie_labels_toggle():
    assert "46%" in pie_svg(load_channels(), labels=True)
    assert "46%" not in pie_svg(load_channels(), labels=False)


def test_pie_label_positions_cover_every_channel():
    pos = pie_label_positions(load_channels())
    assert [p[0] for p in pos] == ["46%", "27%", "15%", "12%"]
    assert all(0 <= x <= 100 and 0 <= y <= 100 for _, x, y in pos)


def test_rating_symbols_differ():
    shapes = {r: rating_symbol_svg(r) for r in ("on track", "marginal", "off track")}
    assert len(set(shapes.values())) == 3


def test_rasterize_returns_png_of_requested_width():
    png = rasterize(line_chart_svg(load_monthly()), width_px=600)
    assert png.startswith(b"\x89PNG")
    from PIL import Image
    import io
    assert Image.open(io.BytesIO(png)).width == 600


def test_rasterize_html_renders_text_as_pixels():
    png = rasterize_html("<p>64%</p>", width_mm=20, height_mm=10, width_px=200)
    assert png.startswith(b"\x89PNG")
