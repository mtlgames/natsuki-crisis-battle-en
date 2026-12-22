"""Show every string of the game in its own box (tools/debug/viewer.lua) and fail unless each id was drawn and shot.

    python -X utf8 tools/viewer.py [--rom build/natsuki_crisis_battle_en.sfc] [--out work/qa/view] [--only battle] [--jobs 8]

Shots: OUT/<table>_<id>.png. Table sizes come from tools/textdump.py. Exit 1 lists the ids that are missing.
"""
import argparse
import re
import shutil
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from skill import SCRIPTS  # noqa: E402
from textdump import ROM, tables  # noqa: E402

BLOCK = {"cutscene": 7, "card": 5, "edit": 71, "battle": 8}  # ids per cold boot; an EDIT label takes 20 frames, the rest ~300
BLANK = 1100  # bytes: a one-colour 256x239 PNG is smaller


def run(job, rom, out):
    table, lo, hi = job
    d = out / "_run" / f"{table}_{lo:02d}"
    shutil.rmtree(d, ignore_errors=True)  # an old shot must not stand in for a missing one
    r = subprocess.run([sys.executable, "-X", "utf8", str(Path(SCRIPTS) / "emu.py"), str(rom), "--out", str(d), "--script",
                        str(ROOT / "tools/debug/viewer.lua"), "--var", f"VIEW='{table}'", "--var", f"FROM={lo}", "--var", f"TO={hi}",
                        "--frames", str(1500 + 600 * (hi - lo + 1))], capture_output=True, text=True, encoding="utf-8", errors="replace")
    log = d / "log.txt"
    seen = {int(i) for i in re.findall(rf"^VIEW {table} (\d+)", log.read_text(encoding="utf-8"), re.M)} if log.exists() else set()
    missing = []
    for i in range(lo, hi + 1):
        shot = d / f"{table}_{i:02d}.png"
        if i in seen and shot.exists() and shot.stat().st_size > BLANK:
            shutil.copy(shot, out / shot.name)
        else:
            missing.append(f"{table}_{i:02d} (emu.py exit {r.returncode}, {d})")
    return missing


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--rom", default="build/natsuki_crisis_battle_en.sfc")
    ap.add_argument("--out", default="work/qa/view")
    ap.add_argument("--only", choices=list(BLOCK))
    ap.add_argument("--jobs", type=int, default=8)
    a = ap.parse_args()
    out = (ROOT / a.out).resolve()
    out.mkdir(parents=True, exist_ok=True)
    for old in out.glob("*.png"):
        old.unlink()
    counts = {name: len(ptrs) for name, _, ptrs in tables(ROM.read_bytes())}
    jobs = [(t, lo, min(lo + n, counts[t]) - 1) for t, n in BLOCK.items() if a.only in (None, t) for lo in range(0, counts[t], n)]
    with ThreadPoolExecutor(a.jobs) as ex:
        missing = [m for ms in ex.map(lambda j: run(j, (ROOT / a.rom).resolve(), out), jobs) for m in ms]
    total = sum(hi - lo + 1 for _, lo, hi in jobs)
    print(f"{total - len(missing)}/{total} strings shown -> {out}")
    for m in missing:
        print("MISS", m)
    return 1 if missing else 0


if __name__ == "__main__":
    sys.exit(main())
