"""Charts, symbols and rasterization for the Brookfield report."""
import math
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FONTS = ROOT / "assets/fonts"
NAVY, TEAL, AMBER, GREEN, RED, MIST = "#14314a", "#1f7a8c", "#bf7800", "#008745", "#b42318", "#eef3f6"
PIE_COLOURS = [NAVY, TEAL, AMBER, "#6b7f8c"]
FONT_CSS = f"""
@font-face {{ font-family: "Plex"; src: url("{(FONTS/'IBMPlexSans-Regular.woff2').as_uri()}"); font-weight: 400; }}
@font-face {{ font-family: "Plex"; src: url("{(FONTS/'IBMPlexSans-SemiBold.woff2').as_uri()}"); font-weight: 600; }}
@font-face {{ font-family: "Anton"; src: url("{(FONTS/'Anton-Latin.woff2').as_uri()}"); }}
"""
MONTH_INITIALS = "JFMAMJJASOND"
LABELLED_MONTHS = (0, 5, 7, 11)  # January, June, August, December. July is left unlabelled on purpose.


def line_chart_svg(monthly: list[tuple[str, int]]) -> str:
    w, h, left, right, top, bottom = 600, 300, 40, 20, 30, 40
    xs = [left + i * (w - left - right) / 11 for i in range(12)]
    ys = [top + (100 - v) * (h - top - bottom) / 70 for _, v in monthly]  # axis 30–100%
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" font-family="Plex">',
             f'<rect width="{w}" height="{h}" fill="{MIST}"/>']
    for pct in (40, 60, 80, 100):
        y = top + (100 - pct) * (h - top - bottom) / 70
        parts.append(f'<line x1="{left}" x2="{w-right}" y1="{y:.1f}" y2="{y:.1f}" stroke="#c5d0d6" stroke-width="1"/>')
    for i, x in enumerate(xs):
        parts.append(f'<text x="{x:.1f}" y="{h-14}" font-size="16" text-anchor="middle" fill="#405b69">{MONTH_INITIALS[i]}</text>')
    parts.append('<polyline fill="none" stroke="%s" stroke-width="4" points="%s"/>'
                 % (NAVY, " ".join(f"{x:.1f},{y:.1f}" for x, y in zip(xs, ys))))
    for i, (x, y) in enumerate(zip(xs, ys)):
        parts.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="5" fill="{NAVY}"/>')
        if i in LABELLED_MONTHS:
            parts.append(f'<text x="{x:.1f}" y="{y-12:.1f}" font-size="18" font-weight="600" '
                         f'text-anchor="middle" fill="{NAVY}">{monthly[i][1]}%</text>')
    parts.append("</svg>")
    return "".join(parts)


def _slices(channels):
    total, start = sum(v for _, v in channels), -math.pi / 2
    for name, v in channels:
        sweep = 2 * math.pi * v / total
        yield name, v, start, start + sweep
        start += sweep


def pie_label_positions(channels: list[tuple[str, int]]) -> list[tuple[str, float, float]]:
    """Label text and its centre as percentages of the pie's square box."""
    out = []
    for _, v, a, b in _slices(channels):
        mid = (a + b) / 2
        out.append((f"{v}%", 50 + 31 * math.cos(mid), 50 + 31 * math.sin(mid)))
    return out


def pie_svg(channels: list[tuple[str, int]], labels: bool) -> str:
    c, r = 150, 140
    parts = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 300 300" font-family="Plex">']
    for (name, v, a, b), colour in zip(_slices(channels), PIE_COLOURS):
        large = 1 if b - a > math.pi else 0
        x1, y1, x2, y2 = c + r * math.cos(a), c + r * math.sin(a), c + r * math.cos(b), c + r * math.sin(b)
        parts.append(f'<path d="M{c},{c} L{x1:.2f},{y1:.2f} A{r},{r} 0 {large} 1 {x2:.2f},{y2:.2f} Z" '
                     f'fill="{colour}" stroke="#fff" stroke-width="3"/>')
    if labels:
        for text, x, y in pie_label_positions(channels):
            parts.append(f'<text x="{x*3:.1f}" y="{y*3+8:.1f}" font-size="24" font-weight="600" '
                         f'text-anchor="middle" fill="#fff">{text}</text>')
    parts.append("</svg>")
    return "".join(parts)


def rating_symbol_svg(rating: str) -> str:
    shape = {
        "on track": f'<circle cx="12" cy="12" r="9" fill="{GREEN}"/>',
        "marginal": f'<circle cx="12" cy="12" r="7.5" fill="none" stroke="{AMBER}" stroke-width="3.5"/>',
        "off track": f'<path d="M12 3 L21.5 20 L2.5 20 Z" fill="{RED}"/>',
    }[rating]
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24">{shape}</svg>'


def rasterize_html(html: str, width_mm: float, height_mm: float, width_px: int, css: str = "") -> bytes:
    """Render an HTML fragment on a page of exactly this size and return a PNG of it."""
    from weasyprint import HTML

    doc = (f"<!DOCTYPE html><html lang='en-GB'><head><meta charset='utf-8'><style>{FONT_CSS}"
           f"{css}@page {{ size: {width_mm}mm {height_mm}mm; margin: 0 }} body {{ margin: 0; font-family: Plex }}"
           f"</style></head><body>{html}</body></html>")
    with tempfile.TemporaryDirectory() as tmp:
        pdf = Path(tmp) / "frag.pdf"
        HTML(string=doc, base_url=str(ROOT)).write_pdf(pdf)
        subprocess.run(["pdftoppm", "-png", "-singlefile", "-scale-to-x", str(width_px), "-scale-to-y", "-1",
                        str(pdf), str(Path(tmp) / "frag")], check=True)
        return (Path(tmp) / "frag.png").read_bytes()


def rasterize(svg: str, width_px: int) -> bytes:
    vb = [float(n) for n in svg.split('viewBox="')[1].split('"')[0].split()]
    width_mm = 100.0
    height_mm = width_mm * vb[3] / vb[2]
    return rasterize_html(f'<div style="width:{width_mm}mm;height:{height_mm}mm">'
                          f'{svg.replace("<svg ", "<svg width=\"100%\" height=\"100%\" ", 1)}</div>',
                          width_mm, height_mm, width_px)
