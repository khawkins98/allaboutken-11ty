from pathlib import Path
from brookfield.data import load_monthly, load_channels, load_neighbourhoods

ROOT = Path(__file__).resolve().parents[1]
PUBLISHED = ROOT.parents[1] / "src/site/images/blog/warning-coverage/warning-coverage.csv"


def test_monthly_matches_published_csv():
    assert (ROOT / "data/monthly.csv").read_bytes() == PUBLISHED.read_bytes()
    assert [v for _, v in load_monthly()] == [42, 45, 49, 55, 61, 68, 64, 58, 66, 72, 78, 84]


def test_channels_sum_to_100():
    assert load_channels() == [("SMS", 46), ("App", 27), ("Phone call", 15), ("Siren and radio", 12)]


def test_one_neighbourhood_off_track():
    rows = load_neighbourhoods()
    assert len(rows) == 5
    assert [r for r in rows if r[1] == "off track"] == [("Riverside", "off track")]
