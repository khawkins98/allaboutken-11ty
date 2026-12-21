"""Ask GitHub Copilot the fixed questions about both variants and record answers and token counts.

Run: ./dev python -m ai.run [outdir]   (needs out/brookfield-*.pdf from build.py)
"""
import csv
import re
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
QUESTIONS = {
    "Q1": ("what share of households were reached in July?", "64%"),
    "Q2": ("which neighbourhood is rated off track?", "Riverside"),
    "Q3": ("what share of households confirmed receipt by SMS?", "46%"),
}
FLAGS = ["--model", "mai-code-2-flash", "--no-custom-instructions", "--disable-builtin-mcps",
         "--deny-tool", "url", "--deny-url", "https://*", "--deny-url", "http://*"]
ATTACH_RUNS, TEXT_RUNS = 3, 1
CHROME = re.compile(r"^\s*(!|built-in GitHub MCP|Changes\s|AI Credits\s|Tokens\s|Resume\s)")


def _count(token: str) -> int:
    return round(float(token[:-1]) * 1000) if token.endswith("k") else int(token)


def parse_copilot_output(text: str, exit_code: int) -> dict:
    tokens = re.search(r"Tokens\s+↑\s*([\d.]+k?)(?:\s*\([^)]*\))?\s*•\s*↓\s*([\d.]+k?)", text)
    failed = exit_code != 0 or "Execution failed" in text or not tokens
    answer = "\n".join(line for line in text.splitlines() if line.strip() and not CHROME.match(line)).strip()
    return {
        "status": "ERROR" if failed else "OK",
        "answer": answer,
        "input_tokens": _count(tokens.group(1)) if tokens else "",
        "output_tokens": _count(tokens.group(2)) if tokens else "",
    }


def _prompt(question: str, mode: str, report_text: str = "") -> str:
    tail = "Give the exact answer, cite the page and explain briefly what evidence you used. If you cannot establish the answer, say so."
    if mode == "attached":
        return f"According to the attached report, {question} {tail}"
    return (f"Using only the report text below, from the Brookfield District report Flood warning coverage 2025, "
            f"{question} {tail}\n\n--- REPORT TEXT ---\n{report_text}")


def _session(prompt: str, extra: list[str], pdf: Path | None) -> dict:
    with tempfile.TemporaryDirectory() as tmp:
        if pdf:
            shutil.copy(pdf, Path(tmp) / "report.pdf")
            extra = extra + ["--attachment", str(Path(tmp) / "report.pdf")]
        try:
            proc = subprocess.run(["copilot", *FLAGS, *extra, "-p", prompt], cwd=tmp, capture_output=True,
                                  text=True, timeout=600)
            return parse_copilot_output(proc.stdout + proc.stderr, proc.returncode)
        except subprocess.TimeoutExpired:
            return parse_copilot_output("timeout", 124)


def _jobs(outdir: Path):
    yield ("baseline", "-", "empty", 1, "Reply with the single word OK.", ["--deny-tool", "shell"], None)
    for variant in ("wrong", "right"):
        pdf = outdir / f"brookfield-{variant}.pdf"
        text = subprocess.run(["pdftotext", str(pdf), "-"], capture_output=True, text=True, check=True).stdout
        for qid, (question, _) in QUESTIONS.items():
            for run in range(1, ATTACH_RUNS + 1):
                yield (variant, qid, "attached", run, _prompt(question, "attached"),
                       ["--allow-tool", "shell", "--allow-tool", "read"], pdf)
            for run in range(1, TEXT_RUNS + 1):
                yield (variant, qid, "text", run, _prompt(question, "text", text), ["--deny-tool", "shell"], None)


def run_all(outdir: Path = ROOT / "out") -> Path:
    jobs = list(_jobs(outdir))
    with ThreadPoolExecutor(max_workers=4) as pool:
        results = list(pool.map(lambda j: _session(j[4], j[5], j[6]), jobs))
    path = outdir / "evidence" / "ai-results.csv"
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["variant", "question", "mode", "run", "status", "expected", "answer", "input_tokens",
                    "output_tokens", "correct"])
        for (variant, qid, mode, run, *_), r in zip(jobs, results):
            expected = QUESTIONS.get(qid, ("", ""))[1]
            w.writerow([variant, qid, mode, run, r["status"], expected, r["answer"], r["input_tokens"],
                        r["output_tokens"], ""])
    return path


if __name__ == "__main__":
    print(run_all(Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "out"))
