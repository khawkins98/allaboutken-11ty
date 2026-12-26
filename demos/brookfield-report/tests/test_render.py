import re
from html.parser import HTMLParser

import pytest

from brookfield.render import render_html


class Tags(HTMLParser):
    def __init__(self):
        super().__init__()
        self.events = []  # (tag, attrs dict)
        self.text = []

    def handle_starttag(self, tag, attrs):
        self.events.append((tag, dict(attrs)))

    def handle_data(self, data):
        self.text.append(data)


def parse(html):
    p = Tags()
    p.feed(html)
    return p


@pytest.fixture(scope="module")
def wrong():
    return render_html("wrong")


@pytest.fixture(scope="module")
def right():
    return render_html("right")


def strip_data_uris(html):
    return re.sub(r'data:[^"\']+', "", html)


def test_wrong_has_no_heading_elements(wrong):
    assert not [t for t, _ in parse(wrong).events if re.fullmatch(r"h[1-6]", t)]


def test_right_headings_sequential(right):
    levels = [int(t[1]) for t, _ in parse(right).events if re.fullmatch(r"h[1-6]", t)]
    assert levels[0] == 1
    assert all(b <= a + 1 for a, b in zip(levels, levels[1:]))
    assert levels.count(1) == 1


def test_wrong_page2_dom_order(wrong):
    page2 = wrong[wrong.index('id="page-findings"'):wrong.index('id="page-neighbourhoods"')]
    assert page2.index('class="sidebar') < page2.index('class="col col-1')
    assert page2.index('class="col col-2') < page2.index('class="col col-1')


def test_right_page2_dom_order(right):
    page2 = right[right.index('id="page-findings"'):right.index('id="page-neighbourhoods"')]
    order = [page2.index(k) for k in ('class="h2', 'class="col col-1', 'class="col col-2', 'class="sidebar')]
    assert order == sorted(order)


def test_right_table_has_row_headers(right):
    events = parse(right).events
    assert any(t == "th" and a.get("scope") == "row" for t, a in events)
    assert any(t == "th" and a.get("scope") == "col" for t, a in events)


def test_wrong_has_no_table_elements(wrong):
    assert not [t for t, _ in parse(wrong).events if t == "table"]


def test_wrong_figure_alts_are_numbers(wrong):
    alts = [a.get("alt") for t, a in parse(wrong).events if t == "img" and a.get("alt")]
    assert "Figure 1" in alts and "Figure 2" in alts and "Table 1" in alts


def test_right_figure_alts_describe(right):
    alts = [a.get("alt", "") for t, a in parse(right).events if t == "img"]
    assert any(a.startswith("Line chart") and "84%" in a for a in alts)
    pie = [a for a in alts if a.startswith("Pie chart")]
    assert len(pie) == 1 and "SMS" in pie[0] and "table" in pie[0] and "%" not in pie[0]


def test_right_overlays_tables_on_charts(right):
    assert right.count('<table class="overlay"') == 2
    assert re.search(r'<td class="rating-cell sym-off-track">Off track</td>', right)


def test_wrong_html_has_no_answers(wrong):
    p = parse(strip_data_uris(wrong))
    visible = " ".join(p.text) + " " + " ".join(a.get("alt", "") for t, a in p.events if t == "img")
    assert "64%" not in visible
    assert "46%" not in visible
    assert re.search(r"Riverside(?:(?!</div>).)*off track", strip_data_uris(wrong), re.I | re.S) is None


def test_right_has_answers(right):
    text = strip_data_uris(right)
    assert re.search(r"July</th>\s*<td>64%", text)
    assert "46%" in text
    assert re.search(r"Riverside(?:(?!</tr>).)*Off track", text, re.S)


def test_right_links_figure_and_table(right):
    hrefs = [a.get("href") for t, a in parse(right).events if t == "a"]
    assert "#table-1" in hrefs and "#figure-1" in hrefs


def test_every_page_says_fictional(right, wrong):
    for html in (right, wrong):
        assert html.count("Fictional data") >= 4
