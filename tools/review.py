"""Independent reviews with the review agent (docs/decisions.md D8), several at a time.

    python -X utf8 tools/review.py batches b001 b002 ..   -> work/review/<batch>.report.md, from work/review/<batch>.txt
    python -X utf8 tools/review.py story [CHAPTER ..]      -> work/qa/story/reports/<chapter>.md, from
                                                              work/qa/story/chapters/<chapter>.txt

The prompt holds the brief, the glossary, the style reference, the synopsis and the text itself, so the reviewer needs no
tools. A report that is there and newer than its input is kept."""
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
AGENT = "claude:claude-opus-5-6:high"
AT_ONCE = 5
KINDS = {"batches": ("docs/reviewer-brief.md", "work/review", "work/review", ".report.md"),
         "story": ("docs/story-reviewer-brief.md", "work/qa/story/chapters", "work/qa/story/reports", ".md")}


def review(kind, name):
    brief, source, reports, suffix = KINDS[kind]
    text, out = ROOT / source / f"{name}.txt", ROOT / reports / f"{name}{suffix}"
    if out.is_file() and out.stat().st_size and out.stat().st_mtime > text.stat().st_mtime:
        return name, "kept"
    out.parent.mkdir(parents=True, exist_ok=True)
    parts = [f"===== {f} =====\n" + (ROOT / f).read_text(encoding="utf-8")
             for f in (brief, "glossary.md", "docs/style-reference.md", "docs/synopsis.md")]
    prompt = "\n\n".join(["Follow the first document below. Everything you need is in this prompt; don't open files. "
                          "Reply with the report only.", *parts, f"===== {name}: the text to review =====\n"
                          + text.read_text(encoding="utf-8")])
    r = subprocess.run([sys.executable, "-X", "utf8", str(ROOT / "tools/sk.py"), "review_agent.py", AGENT, "--out", str(out)],
                       input=prompt, text=True, encoding="utf-8", capture_output=True, cwd=ROOT)
    return name, "ok" if r.returncode == 0 else f"FAILED {(r.stdout + r.stderr)[-400:]}"


if __name__ == "__main__":
    if len(sys.argv) < 2 or sys.argv[1] not in KINDS:
        sys.exit(__doc__)
    chosen = sys.argv[2:] or sorted(p.stem for p in (ROOT / KINDS[sys.argv[1]][1]).glob("*.txt"))
    failed = False
    with ThreadPoolExecutor(AT_ONCE) as pool:
        for name, result in pool.map(lambda n: review(sys.argv[1], n), chosen):
            print(name, result, flush=True)
            failed |= result.startswith("FAILED")
    sys.exit(failed)
