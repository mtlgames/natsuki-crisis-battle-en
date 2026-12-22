"""check.py: the repo's one-command check. The pre-commit hook runs this; exit code gates the commit.

    python -X utf8 tools/check.py            tests, text lint, docs/polish.md ticked (about 15 s)
    python -X utf8 tools/check.py --full     also build, then every check that needs the emulator: widths against docs/boxes.tsv, all strings and the
                                             widest lines in their boxes, cutscene timing (real script and longest text), every scene state, story pass

Independent steps run at the same time, one pytest process per test file; emu.py itself queues for the machine's emulator slots.
The full check's output goes to work/qa/check/<step>.log, its last lines are printed.
"""
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LOGS = ROOT / "work/qa/check"
ROM = "build/natsuki_crisis_battle_en.sfc"
SKILL = "tools/skillrun.py"
FULL = {"torture": "tools/viewer.py --torture --out work/qa/torture",  # makes the shots docs/boxes.tsv names
        "viewer": "tools/viewer.py",
        "timing_longest": "tools/texttime.py",
        "timing_real": f"tools/texttime.py --rom {ROM} --out work/qa/time_real",
        "scenes": f"{SKILL} scene_states.py regen tools/debug/scenes.tsv --rom {ROM} --warp tools/debug/warp.lua --out work/states --jobs 8",
        "story": f"{SKILL} qa_gate.py check work/qa/story/manifest.tsv work/qa/story/verdicts --polish docs/polish.md"}


def start(*args, **kw):
    return subprocess.Popen([sys.executable, "-X", "utf8", *args], cwd=ROOT, **kw)


def quick():
    files = sorted((ROOT / "tests").glob("test_*.py"))
    assert files, "no tests found"
    runs = [start("-m", "pytest", "-q", "-p", "no:cacheprovider", str(f)) for f in files] + [start("tools/batches.py", "lint")]
    bad = any([r.wait() for r in runs])
    unticked = [line for line in (ROOT / "docs/polish.md").read_text(encoding="utf-8").splitlines() if line.startswith("- [ ]")]
    if unticked:
        print("docs/polish.md: not ruled on yet:", *unticked, sep="\n")
    return bad or bool(unticked)


def full():
    """Names of the failed steps."""
    LOGS.mkdir(parents=True, exist_ok=True)
    for step in "build.py", "tools/textgfx.py":  # the ROM and work/boxes_text.tsv the others read
        if start(step).wait():
            return [step]
    t0, runs, bad = time.time(), {}, []
    for name, step in FULL.items():
        with open(LOGS / f"{name}.log", "wb") as log:
            runs[name] = start(*step.split(), stdout=log, stderr=subprocess.STDOUT)
    while runs:
        for name in [n for n, r in runs.items() if r.poll() is not None]:
            code = runs.pop(name).returncode
            tail = (LOGS / f"{name}.log").read_text(encoding="utf-8", errors="replace").splitlines()[-(25 if code else 1):]
            print(f"== {name}: {'FAILED' if code else 'ok'} after {time.time() - t0:.0f} s", *tail, sep="\n   ", flush=True)
            if code:
                bad.append(name)
        time.sleep(0.5)
    if start(SKILL, "boxes.py", "work/boxes_text.tsv", "docs/boxes.tsv").wait():  # needs the torture shots
        bad.append("boxes")
    return bad


if __name__ == "__main__":
    if quick():
        sys.exit("check.py: FAILED")
    if "--full" in sys.argv[1:]:
        failed = full()
        sys.exit(f"check.py --full: FAILED: {', '.join(failed)}" if failed else 0)
