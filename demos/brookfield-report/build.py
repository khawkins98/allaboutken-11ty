"""Build both variants: uv run via ./dev python build.py [outdir]"""
import subprocess
import sys
from importlib.metadata import version
from pathlib import Path

from brookfield.finish import finish
from brookfield.render import render_pdf
from brookfield.verify import write_evidence


def _first_line(cmd: list[str]) -> str:
    out = subprocess.run(cmd, capture_output=True, text=True)
    return ((out.stdout or "") + (out.stderr or "")).strip().splitlines()[0]


def build(outdir: Path) -> dict[str, Path]:
    outdir.mkdir(parents=True, exist_ok=True)
    built = {}
    for variant in ("wrong", "right"):
        built[variant] = finish(variant, render_pdf(variant, outdir / f"brookfield-{variant}.pdf"))
    (outdir / "versions.txt").write_text("\n".join([
        f"WeasyPrint {version('weasyprint')}", f"pikepdf {version('pikepdf')}", f"pypdf {version('pypdf')}",
        _first_line(["verapdf", "--version"]), _first_line(["pdftotext", "-v"]),
    ]) + "\n")
    return built


if __name__ == "__main__":
    out = Path(sys.argv[1] if len(sys.argv) > 1 else "out")
    built = build(out)
    write_evidence(built, out / "evidence")
    for v, p in built.items():
        print(v, p)
