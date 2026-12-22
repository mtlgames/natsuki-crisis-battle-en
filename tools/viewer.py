"""Show every string of the game in its own box (tools/debug/viewer.lua); fail unless each id was shot and its pixels are the typeset ones.

    python -X utf8 tools/viewer.py [--rom ROM] [--out work/qa/view] [--only battle] [--jobs 8] [--torture | --no-check]

Shots: OUT/<table>_<id>.png. Table sizes come from tools/textdump.py. Exit 1 lists the ids that are missing or drawn wrong.
--torture builds a test ROM first: every ASCII character and lines as wide as the box, in place of the first strings of each table.
--no-check only wants a shot of each id: for the original ROM.
"""
import argparse
import re
import shutil
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from itertools import product
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT), str(ROOT / "tools")]
import bdf  # noqa: E402
import build  # noqa: E402
import textgfx  # noqa: E402
from skill import SCRIPTS  # noqa: E402
from textdump import ROM, tables  # noqa: E402

BLOCK = {"cutscene": 5, "card": 5, "edit": 36, "battle": 4}  # ids per cold boot; an EDIT label takes 20 frames, the rest ~300
BLANK = 1100  # bytes: a one-colour 256x239 PNG is smaller
# Text area on a shot (x0, y0, x1, y1), and the dimmest channel that counts as ink
AREA = {"cutscene": (0, 172, 256, 232), "card": (40, 125, 248, 148), "edit": (160, 196, 256, 212), "battle": (24, 47, 232, 71)}
INK = {"cutscene": 200, "card": 200, "edit": 180, "battle": 200}


def full_line(name):
    """A line exactly as wide as the table's box."""
    font, limit = textgfx.FONT[name], textgfx.limits()[name]
    body = "W" * (limit // bdf.advance("W", font) - 2)
    return next(t for tail in product("WMnti", repeat=4) if bdf.width(t := body + "".join(tail), font) == limit)


def torture():
    """{id: text}: all of ASCII in every box, double spaces included, then two lines that fill the box to the last pixel."""
    limit, out = textgfx.limits(), {}
    for name, font in textgfx.FONT.items():
        lines, line = [], "  "
        for c in map(chr, range(33, 127)):
            if c == "|":  # the script's line break
                continue
            if bdf.width(line + c, font) > limit[name]:
                lines, line = [*lines, line], ""
            line += c
        full = full_line(name)
        lines += [line, full, full]
        n = textgfx.LINES[name]
        texts = ["|".join(lines[i:i + n]) for i in range(0, len(lines), n)]
        ids = [i for i, table, *_ in textgfx.texts() if table == name]
        out |= dict(zip(ids, (t if name != "battle" else ("<F2>", "<F3>")[k % 2] + t for k, t in enumerate(texts)), strict=False))
    return out


def expected(name, text, limit):
    """{(x, y)} of the ink on a shot."""
    lines = textgfx.layout(name, text, limit)
    x0, bases = {"cutscene": (0, (187, 211)), "card": (56, (139,)), "edit": (160, (206,)),
                 "battle": (24, (62,) if len(lines) == 1 else (56, 67))}[name]
    return {(x0 + x + dx, y + dy) for (x, line), y in zip(lines, bases) for dx, dy in bdf.pixels(line, textgfx.FONT[name])}


def wrong(shot, name, text, limit):
    """What differs between a shot's text area and the typeset ink; empty = nothing."""
    im = Image.open(shot).convert("RGB")
    x0, y0, x1, y1 = AREA[name]
    got = {(x, y) for y in range(y0, y1) for x in range(x0, x1) if min(im.getpixel((x, y))) >= INK[name]}
    want = expected(name, text, limit)
    if got == want:
        return ""
    return f"{len(want - got)} pixels missing, {len(got - want)} extra, first at {min(got ^ want)}"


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
    ap.add_argument("--torture", action="store_true")
    ap.add_argument("--no-check", action="store_true")
    a = ap.parse_args()
    out, override = (ROOT / a.out).resolve(), {}
    out.mkdir(parents=True, exist_ok=True)
    if a.torture:
        override, a.rom = torture(), out / "torture.sfc"
        a.rom.write_bytes(build.build(override=override))
    counts = {name: len(ptrs) for name, _, ptrs in tables(ROM.read_bytes())}
    if a.only:
        counts = {a.only: counts[a.only]}
    if a.torture:  # only the strings that were replaced
        counts = {name: sum(i.startswith(name) for i in override) for name in counts}
    for old in (p for name in counts for p in out.glob(f"{name}_*.png")):
        old.unlink()
    jobs = [(t, lo, min(lo + BLOCK[t], n) - 1) for t, n in counts.items() for lo in range(0, n, BLOCK[t])]
    with ThreadPoolExecutor(a.jobs) as ex:
        missing = [m for ms in ex.map(lambda j: run(j, (ROOT / a.rom).resolve(), out), jobs) for m in ms]
    total = sum(counts.values())
    print(f"{total - len(missing)}/{total} strings shown -> {out}")
    bad = []
    if not a.no_check:
        limit = textgfx.limits()
        for _, name, slots, _, text in textgfx.texts(override):
            shots = [out / f"{name}_{i:02d}.png" for i in slots if i < counts.get(name, 0)]
            bad += [f"{s.stem}: {w}" for s in shots if s.exists() and (w := wrong(s, name, text, limit[name]))]
        print(f"{total - len(missing) - len(bad)} match the typeset text pixel for pixel")
    for m in missing + bad:
        print("MISS" if m in missing else "WRONG", m)
    return 1 if missing or bad else 0


if __name__ == "__main__":
    sys.exit(main())
