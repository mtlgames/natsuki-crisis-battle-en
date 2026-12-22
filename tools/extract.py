"""script/<table>.json: one entry per string of the original ROM, and back to bytes for the build.

    python -X utf8 tools/extract.py     writes only the files that are missing: English is never overwritten

id = table and first pointer index (same as the viewer's shot names); slots = every pointer index that shares the string;
at = file offset in the dump; scene = where it is shown (docs/re/modes.md ids); speaker = the name written into the string;
jp / en: | breaks the line, <F0>-<F3> place an 8x8 box and its tail (docs/re/text.md).
"""
import json
import re

import textdump

SCRIPT = textdump.ROOT / "script"
# First cutscene string of each scene ($1214), from the LDX #base sites in the scenes' init code: docs/re/text.md
SCENE_BASE = {0: 0, 2: 1, 4: 2, 7: 3, 9: 4, 11: 5, 13: 6, 14: 7, 17: 8, 18: 12, 20: 13, 22: 14, 24: 15, 25: 16, 26: 18, 27: 20,
              28: 19, 30: 17, 31: 21, 33: 22}
SCRIPTS, OPS = 0x31A01, {0: 1, 2: 1, 3: 1, 4: 1, 5: 1, 6: 3, 7: 1, 8: 1, 0xFF: 0}  # battle conversations: op, argument bytes


def conversations(rom):
    """{battle line: conversation id}, by walking the 10 conversation scripts; fails on an op that is not in OPS."""
    starts = textdump.pointers(rom, SCRIPTS, 10, 2)
    lines = {}
    for n, (at, end) in enumerate(zip(starts, [*starts[1:], 0x31B00])):
        while at < end:
            op = rom[at]
            if op == 0:
                lines[rom[at + 1]] = n
            at += 1 + OPS[op]
        assert at == end, f"conversation {n} ends at {at:06X}, not {end:06X}"
    return lines


def entries(rom, name, dec, ptrs):
    talk = conversations(rom)
    out = []
    for i, p in enumerate(ptrs):
        if p in ptrs[:i]:
            continue
        jp = dec(rom, p)[0]
        slots = [j for j, q in enumerate(ptrs) if q == p]
        e = {"id": f"{name}_{i:02d}", "slots": slots, "at": f"{p:06X}"}
        if name == "cutscene":
            e["scene"] = [SCENE_BASE[max(b for b in SCENE_BASE if b <= j)] for j in slots]
        elif name == "battle":
            e["scene"] = [talk[i]]
        elif name == "card":
            e["scene"] = [j - 1 for j in slots if j]  # index = $1214 + 1; string 0 alone is never shown
        said = re.match(r"(?:<F\d>)*　*([^　「]+)「", jp)
        if said:
            e["speaker"] = said[1]
        out.append(e | {"jp": jp, "en": ""})
    return out


def load(field):
    """{table: [(slots, bytes)]} in ROM order, for repack.repack(); a string with no text in `field` keeps its Japanese."""
    texts = {}
    for name, dec, *_ in textdump.TABLES:
        rows = json.loads((SCRIPT / f"{name}.json").read_text(encoding="utf-8"))
        rows.sort(key=lambda e: e["at"])
        texts[name] = [(e["slots"], textdump.encode(e[field] or e["jp"], textdump.ENC[dec])) for e in rows]
    return texts


def main():
    rom = textdump.ROM.read_bytes()
    SCRIPT.mkdir(exist_ok=True)
    for name, dec, ptrs in textdump.tables(rom):
        path = SCRIPT / f"{name}.json"
        if path.exists():
            print(f"{path.name}: exists, kept")
            continue
        rows = entries(rom, name, dec, ptrs)
        path.write_text(json.dumps(rows, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
        print(f"{path.name}: {len(rows)} strings")


if __name__ == "__main__":
    main()
