"""The visual-QA tour: every scene, every line in its own scene, every EDIT label and the long sequences, on this build and on the original.

    python -X utf8 tools/tour.py [NAME..] [--jobs 8]

Writes work/qa/tour/<name>/*.png (sheets for qa_gate.py), work/qa/tour_jp/ (the same ids from the original ROM) and
work/qa/cover/<name>/ (run folders with the text log for textcover.py). NAME: a scene of tools/debug/scenes.tsv, edit_labels, or
movie_<scene>. A run whose ROM, scripts and command have not changed is skipped, so a repeat only does what is missing.
"""
import argparse
import hashlib
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT), str(ROOT / "tools")]
import build  # noqa: E402
import insert  # noqa: E402
import texttime  # noqa: E402
from skill import SCRIPTS  # noqa: E402

sys.path.append(str(SCRIPTS))
import pool  # noqa: E402

QA = ROOT / "work/qa"
DEBUG = ROOT / "tools/debug"
PROBE = Path(SCRIPTS) / "lua/probes/textcover.lua"
MOVIES = {"opening": (60, 1740, 120), "staff_roll_a": (220, 6280, 300), "staff_roll_b": (100, 660, 140), "cut_03": (180, 1240, 60),
          "continue": (60, 1190, 60), "win_perfect": (560, 680, 12)}  # scene: first, last, every n frames
LABELS = 71  # EDIT labels


def command(name, lines):
    """emu.py arguments of one run."""
    if name == "edit_labels":
        return ["--script", DEBUG / "viewer.lua", "--var", "VIEW='edit'", "--var", "FROM=0", "--var", f"TO={LABELS - 1}", "--frames", 6000]
    scene = name.removeprefix("movie_")
    cmd = ["--script", DEBUG / "warp.lua", "--var", f"SCENE='{scene}'"]
    if name != scene:
        lo, hi, step = MOVIES[scene]
        return [*cmd, "--var", "STAY=1", "--shots", ",".join(map(str, range(lo, hi + 1, step))), "--frames", hi + 10]
    if scene in lines:
        return [*cmd, "--script", DEBUG / "texttime.lua", "--var", "STAY=1", "--var", "SHOOT=1", "--var", f"LINES={lines[scene]}", "--frames", 3600]
    return [*cmd, "--frames", 2400]


def sheet(shots, out, *args):
    return pool.run_cmd([sys.executable, "-X", "utf8", f"{SCRIPTS}/sheet.py", *map(str, shots), *map(str, args), "--out", str(out)], out.parent / "sheet.log", 120)


def collect(name, run, out, lines):
    """Turn a finished run into its sheets; 0 if all are there."""
    shutil.rmtree(out, ignore_errors=True)
    out.mkdir(parents=True)
    if name == "edit_labels":
        shots = [run / f"edit_{i:02d}.png" for i in range(LABELS)]
        return any(not s.exists() for s in shots) or sheet(shots, out / "sheet.png", "--crop", "100,194,156,20", "--zoom", 3, "--cols", 2, "--max", 12)
    if name.startswith("movie_"):  # one frame per sheet: four on one could not be read
        lo, hi, step = MOVIES[name.removeprefix("movie_")]
        shots = [f"f{n:06d}.png" for n in range(lo, hi + 1, step)]
    else:
        shots = [f"line_{n}.png" for n in range(1, lines[name] + 1)] if name in lines else ["final.png"]
    for s in shots:
        if not (run / s).exists():
            return 1
        shutil.copy(run / s, out / s)
    return 0


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("names", nargs="*")
    ap.add_argument("--jobs", type=int, default=8)
    a = ap.parse_args()
    lines = texttime.wanted(build.ROM.read_bytes())
    scenes = [r.split("\t")[0] for r in (DEBUG / "scenes.tsv").read_text(encoding="utf-8").splitlines() if r and not r.startswith("#")]
    names = scenes + ["edit_labels"] + [f"movie_{s}" for s in MOVIES]
    if unknown := set(a.names) - set(names):
        ap.error(f"no such run: {', '.join(sorted(unknown))}")
    ranges = ",".join(f"{at:X}-{at:X}" for at in insert.addresses(build.OUT.read_bytes()).values())
    roms = {"": build.OUT, "_jp": build.ROM}
    code = b"".join(p.read_bytes() for p in (PROBE, *sorted(DEBUG.glob("*.lua"))))
    digest = {v: hashlib.sha1(rom.read_bytes() + code).hexdigest() for v, rom in roms.items()}

    def key(job):
        return hashlib.sha1(f"{digest[job[1]]} {command(job[0], lines)}".encode()).hexdigest()

    def run(job):
        name, version = job
        d = QA / f"cover{version}" / name
        shutil.rmtree(d, ignore_errors=True)
        d.mkdir(parents=True)
        cmd = [sys.executable, "-X", "utf8", f"{SCRIPTS}/emu.py", roms[version], "--out", d, *command(name, lines)]
        if not version:
            cmd += ["--script", PROBE, "--var", f"RANGES='{ranges}'"]
        bad = pool.run_cmd([*map(str, cmd)], d / "emu.log", 1200)  # includes the wait for an emulator slot
        if not version:
            shutil.copy(build.OUT.parent / "strings.tsv", d)
        return bad or collect(name, d, QA / f"tour{version}" / name, lines)

    result = pool.run_pool([(n, v) for v in roms for n in a.names or names], run, workers=a.jobs, key=key,
                           marker=lambda j: QA / f"cover{j[1]}" / j[0] / "done")
    bad = {j: r for j, r in result.items() if r.startswith("FAIL")}
    print(f"{len(result) - len(bad)}/{len(result)} runs ok, {sum(r == 'skipped' for r in result.values())} of them unchanged",
          *(f"{n}{v}: {r}, see work/qa/cover{v}/{n}/emu.log" for (n, v), r in bad.items()), sep="\n")
    return bool(bad)


if __name__ == "__main__":
    sys.exit(main())
