"""Cold-boot proof shots of the scenes named, side by side with the original if asked.

    python -X utf8 tools/shots.py SCENE.. [--jp] [--out work/qa/shots] [--at N,N..] [--dump]

Runs the English build (--jp: the original ROM) with tools/debug/warp.lua, up to 8 scenes at once (emu.py queues for a free slot), and
leaves OUT/<scene>.png (the proof shot). --at N,N: also OUT/<scene>_N.png, N frames after the boot's last warp step is reached (STAY).
--dump: OUT/<scene>/<scene>.vram.bin and friends at the proof shot.
"""
import argparse
import shutil
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from skill import SCRIPTS

ROOT = Path(__file__).resolve().parents[1]
ROMS = {False: ROOT / "build/natsuki_crisis_battle_en.sfc", True: ROOT / "rom/Natsuki Crisis Battle (Japan).sfc"}


def shoot(scene, a):
    run = a.out / scene
    cmd = [sys.executable, "-X", "utf8", f"{SCRIPTS}/emu.py", ROMS[a.jp], "--out", run, "--frames", "2400"]
    if a.dump:
        cmd += ["--script", ROOT / "tools/debug/dumpend.lua"]
    cmd += ["--script", ROOT / "tools/debug/warp.lua", "--var", f"SCENE='{scene}'"]
    if a.at:
        cmd += ["--var", "STAY=1", "--shots", a.at]
        cmd[cmd.index("--frames") + 1] = str(max(map(int, a.at.split(","))) + 1)
    r = subprocess.run([*map(str, cmd)], cwd=ROOT, capture_output=True, text=True, encoding="utf-8")
    if r.returncode:
        return f"{scene}: exit {r.returncode}\n{r.stdout[-600:]}{r.stderr[-600:]}"
    shutil.copy(run / "final.png", a.out / f"{scene}.png")
    return ""


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("scenes", nargs="+")
    ap.add_argument("--jp", action="store_true")
    ap.add_argument("--dump", action="store_true")
    ap.add_argument("--at", default="", help="frames (from boot) to shoot, the run goes on past the proof shot")
    ap.add_argument("--out", type=Path, default=ROOT / "work/qa/shots")
    a = ap.parse_args()
    a.out = a.out.resolve()
    a.out.mkdir(parents=True, exist_ok=True)
    with ThreadPoolExecutor(8) as pool:
        bad = [e for e in pool.map(lambda s: shoot(s, a), a.scenes) if e]
    print("\n".join(bad) or f"{len(a.scenes)} scenes in {a.out}")
    sys.exit(bool(bad))


if __name__ == "__main__":
    main()
