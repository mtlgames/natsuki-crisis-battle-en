"""Play every cutscene and conversation in its own scene and fail if one cuts a line off before it is typed out.

    python -X utf8 tools/texttime.py [--rom ROM] [--out work/qa/time] [--only cut_16] [--jobs 8]

Default: a test ROM where every cutscene and battle string has two lines as wide as the box, the longest text a translator can write.
The viewer can't see this: it shows all strings in one scene that waits. Prints, per line, the frames it took and stayed complete.
"""
import argparse
import re
import shutil
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT), str(ROOT / "tools")]
import build  # noqa: E402
import extract  # noqa: E402
import textgfx  # noqa: E402
import viewer  # noqa: E402
from skill import SCRIPTS  # noqa: E402

EMU = str(Path(SCRIPTS) / "emu.py")
READ = 80  # frames a finished line must stay; most of it was read while it typed. The Japanese has 89 at the least (scene 19)


def longest():
    """{id: two full lines} for every string of the two talking tables."""
    full = {name: viewer.full_line(name) for name in ("cutscene", "battle")}
    return {id_: "".join(re.findall(r"<F[23]>", jp)) + "|".join([full[name]] * (1 if id_ in textgfx.ONE_LINE else 2))
            for id_, name, _, jp, _ in textgfx.texts() if name in full}


def wanted(rom):
    """{scene: lines it must show}: the scripts' scene fields and the battle conversations."""
    want = {}
    for b, scene in extract.SCENE_BASE.items():
        end = min([x for x in extract.SCENE_BASE if x > b], default=35)
        want[f"cut_{scene:02d}"] = end - b
    want |= {"cut_23": want["cut_15"], "cut_24": want["cut_16"], "cut_25": want["cut_18"]}  # the same scenes in uniform
    for n in extract.conversations(rom).values():
        want[f"talk_{n:02d}"] = want.get(f"talk_{n:02d}", 0) + 1
    return want


def run(scene, count, rom, out):
    d = out / scene
    shutil.rmtree(d, ignore_errors=True)
    r = subprocess.run([sys.executable, "-X", "utf8", EMU, str(rom), "--out", str(d), "--script", str(ROOT / "tools/debug/warp.lua"),
                        "--script", str(ROOT / "tools/debug/texttime.lua"), "--var", f"SCENE='{scene}'", "--var", "STAY=1", "--var",
                        f"LINES={count}", "--frames", "2700"],capture_output=True, text=True, encoding="utf-8", errors="replace")
    log = (d / "log.txt").read_text(encoding="utf-8") if (d / "log.txt").exists() else ""
    return judge(scene, count, log, f"emu.py exit {r.returncode}, {d}")


def judge(scene, count, log, where):
    """(timing lines, problems) of one scene's log."""
    own = "battle_" if scene.startswith("talk_") else f"scene_{int(scene[-2:])}/"  # the run may go on into another scene
    at = {}
    for what, line, f in re.findall(r"^TEXT (\w+) (\S+) f(\d+)", log, re.M):
        if line.startswith(own):
            at.setdefault(line, {}).setdefault(what, int(f))
    bad = [f"{scene}: {line} CUT OFF" for line, t in at.items() if "done" not in t]
    bad += [f"{scene}: {line} complete for only {t['gone'] - t['done']} frames" for line, t in at.items()
            if "done" in t and t.get("gone", t["done"] + READ) - t["done"] < READ]
    if len(at) < count:
        bad.append(f"{scene}: {len(at)} of {count} lines shown ({where})")
    text = [f"{scene} {line}: typed in {t['done'] - t['start']}, then stays {t['gone'] - t['done'] if 'gone' in t else 'on'}"
            for line, t in at.items() if "start" in t and "done" in t]
    return text, bad


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--rom", type=Path)
    ap.add_argument("--out", type=Path, default=ROOT / "work/qa/time")
    ap.add_argument("--only")
    ap.add_argument("--jobs", type=int, default=8)
    a = ap.parse_args()
    out = a.out.resolve()
    out.mkdir(parents=True, exist_ok=True)
    rom = a.rom
    if not rom:
        rom = out / "longest.sfc"
        rom.write_bytes(build.build(override=longest()))
    want = {s: n for s, n in wanted(build.ROM.read_bytes()).items() if a.only in (None, s)}
    with ThreadPoolExecutor(a.jobs) as ex:
        results = list(ex.map(lambda s: run(s, want[s], rom.resolve(), out), want))
    for text, _ in results:
        print(*text, sep="\n")
    bad = [b for _, bs in results for b in bs]
    print(f"{len(want)} scenes, {len(bad)} problems", *bad, sep="\n")
    return 1 if bad or not want else 0


if __name__ == "__main__":
    sys.exit(main())
