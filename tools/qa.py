"""The phase-8 gate: the build is current and boots, every string was shown in its scene, centred lettering is centred, every sheet has a verdict.

    python -X utf8 tools/qa.py          about a minute; reads the sheets of the last tools/tour.py, does not tour
    python -X utf8 tools/qa.py --init   after a tour: put its sheets into the visual-QA manifest
Verdicts come from the skill's vqa.py: see AGENTS.md.
"""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ROM = "build/natsuki_crisis_battle_en.sfc"
GATE = ["qa_gate.py", "check", "work/qa/manifest.tsv", "work/qa/verdicts", "--polish", "docs/polish.md"]
INIT = ["qa_gate.py", "init", "work/qa/manifest.tsv", "work/qa/tour", "--glob", "*.png", "--build", ROM, "--text-src", "script/**",
        "--export", "build/text.tsv", "--cover", "work/qa/cover", "--strings", "build/strings.tsv"]
RED, SCREEN = "255,0,0", "0,70,256,65"
CENTRED = {  # what: (inside of its box on the shot, ink colour, scenes)
    "speech bubble": ("186,98,52,28", "181,49,24", ["continue", "continue_hurry"]),
    "game over": ("0,70,256,45", "0,0,198", ["game_over"]),
    "sign": ("165,146,26,14", "0,0,0", ["edit_00"]),
    "stamp": ("178,165,38,10", "57,16,0", ["select_vs_kocho"]),
    "notice": ("0,95,256,80", "255,255,255", ["notice"]),
    "card": ("0,125,256,22", "255,255,255", [f"card_{i:02d}" for i in range(9)]),
    "fight call": (SCREEN, RED, ["round_0", "round_1", "round_2", "round_3", "round_begin", "win_perfect", "draw", "lose", "hyaku_ready", "hyaku_begin",
                                 *(f"win_{i:02d}" for i in range(12)), "hyaku_01", "hyaku_11", "hyaku_100"])}


def tool(*args):
    return subprocess.Popen([sys.executable, "-X", "utf8", "tools/skillrun.py", *args], cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                            text=True, encoding="utf-8", errors="replace")


def main():
    if "--init" in sys.argv[1:]:
        r = tool(*INIT)
        print(r.communicate()[0])
        return r.returncode
    if subprocess.run([sys.executable, "-X", "utf8", "build.py"], cwd=ROOT).returncode:
        return 1
    runs = {"smoke": tool("emu.py", ROM, "--out", "work/qa/smoke", "--route", "tools/routes/boot.txt", "--smoke"),
            "coverage": tool("textcover.py", "work/qa/cover", "build/strings.tsv"), "verdicts": tool(*GATE)}
    for what, (rect, ink, scenes) in CENTRED.items():
        for s in scenes:  # 5 px between the margins = 2.5 px off centre: NAME WINS and NAME LOSES share one x, midway between theirs
            runs[f"{what} in {s}"] = tool("inkbox.py", f"work/qa/tour/{s}/final.png", rect, "--ink", ink, "--diff", "12", "--tol", "5" if ink == RED else "3")
    bad = 0
    for name, r in runs.items():
        out = r.communicate()[0].strip()
        bad += bool(r.returncode)
        if r.returncode or name in ("smoke", "coverage", "verdicts"):
            print(f"{'FAILED' if r.returncode else 'ok'}: {name}\n   " + "\n   ".join(out.splitlines()[-12:]))
    print(f"{len(runs) - bad}/{len(runs)} checks ok")
    return bool(bad)


if __name__ == "__main__":
    sys.exit(main())
