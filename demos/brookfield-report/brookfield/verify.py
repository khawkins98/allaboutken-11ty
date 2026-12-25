"""Evidence for the post: validation, renders, extracted text and tag outlines."""
import re
import subprocess
import tempfile
from pathlib import Path

from PIL import Image, ImageChops


def verapdf_failures(pdf: Path) -> int:
    xml = subprocess.run(["verapdf", "-f", "ua2", "--format", "xml", str(pdf)], capture_output=True, text=True).stdout
    if 'isCompliant="true"' in xml:
        return 0
    return sum(int(n) for n in re.findall(r'status="failed" failedChecks="(\d+)"', xml)) or 1


def extract_text(pdf: Path) -> str:
    return subprocess.run(["pdftotext", str(pdf), "-"], capture_output=True, text=True, check=True).stdout


def tag_outline(pdf: Path) -> list[str]:
    raw = subprocess.run(["pdfinfo", "-struct-text", str(pdf)], capture_output=True, check=True).stdout
    lines = []
    for line in raw.decode("utf-8", errors="replace").splitlines():
        if re.match(r"\s*/", line):
            continue
        line = re.sub(r'\["(.*?)\s*"\]', r"[\1]", line.replace("\x00", "")).rstrip(":")
        lines.append(line)
    return lines


def _render(pdf: Path, page: int, dpi: int, tmp: Path) -> Image.Image:
    stem = tmp / f"{pdf.stem}-{page}"
    subprocess.run(["pdftoppm", "-r", str(dpi), "-f", str(page), "-l", str(page), "-singlefile", "-png",
                    str(pdf), str(stem)], check=True)
    return Image.open(f"{stem}.png").convert("RGB")


def page_diff_ratio(a: Path, b: Path, page: int, dpi: int = 100, threshold: int = 32) -> float:
    """Share of pixels that differ by more than the threshold from every pixel within one pixel
    of the same spot in the other render, so sub-pixel drift does not count as a visible change."""
    with tempfile.TemporaryDirectory() as tmp:
        ia, ib = _render(a, page, dpi, Path(tmp)), _render(b, page, dpi, Path(tmp))
        best = None
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                d = ImageChops.difference(ia, ImageChops.offset(ib, dx, dy)).convert("L")
                best = d if best is None else ImageChops.darker(best, d)
        diff = best.point(lambda v: 255 if v > threshold else 0)
        pixels = diff.get_flattened_data() if hasattr(diff, "get_flattened_data") else diff.getdata()
        return sum(1 for v in pixels if v) / (diff.width * diff.height)


def write_evidence(built: dict[str, Path], outdir: Path) -> None:
    outdir.mkdir(parents=True, exist_ok=True)
    for variant, pdf in built.items():
        (outdir / f"{variant}-text.txt").write_text(extract_text(pdf))
        (outdir / f"{variant}-tags.txt").write_text("\n".join(tag_outline(pdf)) + "\n")
        (outdir / f"{variant}-verapdf.txt").write_text(f"veraPDF PDF/UA-2 failed checks: {verapdf_failures(pdf)}\n")
    (outdir / "page-diff.txt").write_text("".join(
        f"page {p}: {page_diff_ratio(built['wrong'], built['right'], p):.4%} of pixels differ\n" for p in (1, 2, 3, 4)))
