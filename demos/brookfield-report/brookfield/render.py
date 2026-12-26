"""Render the Brookfield report in its wrong and right variants."""
import base64
import calendar
from pathlib import Path
from typing import Literal

from jinja2 import Environment, FileSystemLoader

from .data import load_channels, load_monthly, load_neighbourhoods
from .graphics import (AMBER, FONT_CSS, GREEN, NAVY, PIE_COLOURS, RED, TEAL, line_chart_svg, pie_label_positions,
                       pie_svg, rasterize, rasterize_html, rating_symbol_svg)

ROOT = Path(__file__).resolve().parents[1]
TITLE = "Brookfield District: flood warning coverage 2025"
Variant = Literal["wrong", "right"]
env = Environment(loader=FileSystemLoader(ROOT / "templates"), autoescape=True)
env.globals["zip"] = zip

LINE_ALT = ("Line chart. Coverage rose from 42% in January to 68% in June, fell to 58% in August, then rose every "
            "month to 84% in December. A table of the monthly values follows.")
PIE_ALT = ("Pie chart. In December, nearly half of households confirmed by SMS, and the fewest by siren and radio. "
           "A table of the four shares follows.")
RATING_LABELS = [("on-track", "On track"), ("marginal", "Marginal"), ("off-track", "Off track")]

HOUSE = '<path d="M3 11 L12 3 L21 11 V21 H3 Z" fill="{c}"/><rect x="10" y="14" width="4" height="7" fill="{d}"/>'
COVER_ART = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 210 128" preserveAspectRatio="xMidYMax slice">
<rect width="210" height="128" fill="{NAVY}"/>
<circle cx="168" cy="34" r="16" fill="{AMBER}" opacity=".9"/>
<g fill="#24506d">{''.join(f'<path transform="translate({x},{62 + (i % 3) * 4}) scale(1.6)" d="M3 11 L12 3 L21 11 V21 H3 Z"/>' for i, x in enumerate(range(6, 200, 26)))}</g>
<path d="M0 98 Q26 86 52 98 T104 98 T156 98 T210 98 V128 H0 Z" fill="{TEAL}"/>
<path d="M0 108 Q26 96 52 108 T104 108 T156 108 T210 108 V128 H0 Z" fill="#2b8fa3" opacity=".8"/>
<path d="M0 118 Q26 108 52 118 T104 118 T156 118 T210 118 V128 H0 Z" fill="#9fc3cf" opacity=".6"/>
</svg>'''
BACK_ART = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 210 70" preserveAspectRatio="xMidYMax slice">
<path d="M0 40 Q26 28 52 40 T104 40 T156 40 T210 40 V70 H0 Z" fill="{TEAL}"/>
<path d="M0 52 Q26 42 52 52 T104 52 T156 52 T210 52 V70 H0 Z" fill="#9fc3cf" opacity=".5"/></svg>'''


def _svg_uri(svg: str) -> str:
    return "data:image/svg+xml;base64," + base64.b64encode(svg.encode()).decode()


def _png_uri(png: bytes) -> str:
    return "data:image/png;base64," + base64.b64encode(png).decode()


def _icon(fill: str, door: str) -> str:
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24">{HOUSE.format(c=fill, d=door)}</svg>'


def stylesheet() -> str:
    css = (ROOT / "templates/report.css").read_text()
    for key, svg in {"ART_COVER": COVER_ART, "ART_BACK": BACK_ART, "ICON_ON": _icon(TEAL, "#eef3f6"),
                     "ICON_OFF": _icon("#c5d0d6", "#eef3f6"), "SYM_ON": rating_symbol_svg("on track"),
                     "SYM_MARGINAL": rating_symbol_svg("marginal"), "SYM_OFF": rating_symbol_svg("off track")}.items():
        css = css.replace("{{%s}}" % key, _svg_uri(svg))
    return FONT_CSS + css


def _context() -> dict:
    monthly, channels = load_monthly(), load_channels()
    return dict(
        title=TITLE, css=stylesheet(), monthly=monthly, neighbourhoods=load_neighbourhoods(),
        month_names=[calendar.month_name[i] for i in range(1, 13)],
        line_chart=_png_uri(rasterize(line_chart_svg(monthly), 1400)), line_alt=LINE_ALT,
        pie_plain=_png_uri(rasterize(pie_svg(channels, labels=False), 1000)), pie_labels=pie_label_positions(channels),
        pie_alt=PIE_ALT, legend=list(zip([c for c, _ in channels], PIE_COLOURS)),
        symbols={r: _svg_uri(rating_symbol_svg(r)) for r in ("on track", "marginal", "off track")},
        rating_labels=RATING_LABELS, channels=channels,
    )


def _picture_of(macro: str, ctx: dict, width_mm: float, height_mm: float, *args) -> str:
    """A PNG of the right variant's markup: how a 'wrong' report ends up with a screenshot in it."""
    frag = env.from_string('{% import "macros.html.j2" as m %}{{ m.' + macro + '("right", *args) }}').render(args=args)
    return _png_uri(rasterize_html(frag, width_mm, height_mm, int(width_mm / 25.4 * 300), css=ctx["css"]))


def render_html(variant: Variant) -> str:
    ctx = _context()
    ctx.update(variant=variant, table_picture="")
    ctx["pie_picture"] = _picture_of("pie_drawing", ctx, 58, 58, ctx["pie_plain"], ctx["pie_labels"])
    ctx["monthly_rows"] = [(name, f"{v}%") for (_, v), name in zip(ctx["monthly"], ctx["month_names"])]
    ctx["channel_rows"] = [(c, f"{v}%") for c, v in ctx["channels"]]
    if variant == "wrong":
        ctx["line_alt"] = "Figure 1"
        ctx["table_picture"] = _picture_of("table_block", ctx, 100, 92, ctx["monthly"], ctx["month_names"], "")
    return env.get_template("report.html.j2").render(**ctx)


def render_pdf(variant: Variant, out: Path) -> Path:
    from weasyprint import HTML

    HTML(string=render_html(variant), base_url=str(ROOT)).write_pdf(out, pdf_variant="pdf/ua-2")
    return out
