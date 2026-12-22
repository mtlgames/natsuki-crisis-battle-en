"""Story pass: send every chapter without a current verdict to the review agent and record what it says.

    python -X utf8 tools/story_review.py [--dry]     --dry: only list the chapters that still need a review

Run it after every script edit. It rebuilds the chapter files (tools/batches.py chapters), re-hashes the manifest, reviews what changed and prints each
report; Minors go to docs/polish.md. Agent: the harness's setting, docs/decisions.md D8.
"""
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from skill import SKILL

ROOT = Path(__file__).resolve().parents[1]
AGENT = "claude:claude-opus-5-6:high"
STORY = ROOT / "work/qa/story"
PY = [sys.executable, "-X", "utf8"]


def run(*args, **kw):
    return subprocess.run([*PY, *map(str, args)], cwd=ROOT, text=True, encoding="utf-8", **kw)


def review(chapter):
    prompt = "\n\n".join(f"# {p.name}\n\n{p.read_text(encoding='utf-8')}" for p in
                         (ROOT / "docs/story-reviewer-brief.md", ROOT / "docs/synopsis.md", ROOT / "glossary.md", chapter))
    report = STORY / "reports" / f"{chapter.stem}.md"
    report.parent.mkdir(parents=True, exist_ok=True)
    run(Path(SKILL) / "scripts/review_agent.py", AGENT, "--out", report, input=prompt, check=True)
    return report


def main():
    gate = Path(SKILL) / "scripts/qa_gate.py"
    manifest, verdicts = STORY / "manifest.tsv", STORY / "verdicts"
    run("tools/batches.py", "chapters", check=True)
    run(gate, "init", manifest, STORY / "chapters", "--glob", "*.txt", check=True)
    with tempfile.TemporaryDirectory() as chunks:
        run(gate, "todo", manifest, verdicts, "--size", 1, "--out-dir", chunks, check=True)
        todo = {line.split("\t")[0] for p in Path(chunks).glob("*.txt") for line in p.read_text(encoding="utf-8").splitlines()}
    chapters = [p for p in sorted((STORY / "chapters").glob("*.txt")) if p.stem in todo]
    print("to review:", *[p.stem for p in chapters])
    if "--dry" in sys.argv:
        return
    with ThreadPoolExecutor(4) as pool:
        for report, chapter in zip(pool.map(review, chapters), chapters):
            print(f"\n===== {chapter.stem}\n{report.read_text(encoding='utf-8')}")
            run(gate, "verdict", report, verdicts / f"{chapter.stem}.tsv", "--polish", ROOT / "docs/polish.md")


if __name__ == "__main__":
    main()
