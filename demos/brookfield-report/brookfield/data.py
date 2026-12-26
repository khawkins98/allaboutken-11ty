"""Load the fictional Brookfield datasets."""
import csv
from pathlib import Path

DATA = Path(__file__).resolve().parents[1] / "data"


def _rows(name: str) -> list[dict]:
    with open(DATA / name, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def load_monthly() -> list[tuple[str, int]]:
    return [(r["Month"], int(r["Households reached (%)"])) for r in _rows("monthly.csv")]


def load_channels() -> list[tuple[str, int]]:
    return [(r["Channel"], int(r["Share of households (%)"])) for r in _rows("channels.csv")]


def load_neighbourhoods() -> list[tuple[str, str]]:
    return [(r["Neighbourhood"], r["Rating"]) for r in _rows("neighbourhoods.csv")]
