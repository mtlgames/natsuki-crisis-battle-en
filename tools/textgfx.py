"""English text as tiles: every string is typeset here at build time; asm/text.asm only copies the tiles and types them out.

    python -X utf8 tools/textgfx.py     typesets all of script/, writes work/boxes_text.tsv for the width gate (boxes.py)

The script is 82 fixed strings with no variables, so the game needs no font of its own. Records and engine: docs/re/text.md.
Line widths come from docs/boxes.tsv. A string without English gets marker text: its id, then filler to the end of the box.
"""
import json
import re

import bdf
import extract
import textdump

BOXES = textdump.ROOT / "docs" / "boxes.tsv"
FONT = {"cutscene": "helvR12", "card": "helvR12", "edit": "helvR10", "battle": "helvR10"}
LINES = {"cutscene": 2, "card": 1, "edit": 1, "battle": 2}
LEFT = {"cutscene": 16, "edit": 4, "battle": 4}  # first pixel of a line in its box; a card is centred
BASE = {"cutscene": 12, "card": 12, "edit": 7}  # baseline in the 16-pixel line; "STEP 01" beside an EDIT label stands on 6
# Scenes 19, 21 and 22 move on with their animation: a second line is cut off or gone at once (tools/texttime.py). Japanese: one line too
ONE_LINE = {"cutscene_28", "cutscene_29", "cutscene_31", "cutscene_32", "cutscene_34"}
FILLER = "The quick brown fox jumps over the lazy dog. " * 3
COLS = 26  # battle box, tiles inside the frame


def limits():
    """{group: widest line in pixels}, measured in the game."""
    rows = [r.split("\t") for r in BOXES.read_text(encoding="utf-8").splitlines() if r and not r.startswith("#")]
    return {r[0]: int(r[2]) for r in rows}


def marker(id_, jp, limit):
    """`[id]` and filler, cut to the box; as many lines as the Japanese. An 8x8 string keeps its tail and row codes."""
    name = id_.split("_")[0]
    out = []
    for n in range(len(jp.strip("|").split("|"))):
        text = (f"[{id_}] " if n == 0 else "") + FILLER
        while bdf.width(text, FONT[name]) > limit:
            text = text[:-1]
        out.append(text.rstrip())
    return re.match(r"(?:<F\d>)*", jp)[0] + "|".join(out)


def layout(name, text, limit):
    """[(x of the line's first pixel, line)]. A second line hangs under the first word after "Speaker: "."""
    lines = re.sub(r"<F\d>", "", text).split("|")
    if len(lines) > LINES[name]:
        raise ValueError(f"{name}: {len(lines)} lines, the box holds {LINES[name]}: {text!r}")
    said = re.match(r"[A-Z][\w' -]*: ", lines[0])
    hang = bdf.advance(said[0], FONT[name]) if said else 0
    for line, at in zip(lines, (0, hang)):
        if at + bdf.width(line, FONT[name]) > limit:
            raise ValueError(f"{name}: {at + bdf.width(line, FONT[name])} px, the box holds {limit}: {line!r}")
    if name == "card":  # the card's 22 columns start at screen x 56; centre on the screen (128)
        return [(72 - bdf.width(lines[0], FONT[name]) // 2, lines[0])]
    return [(LEFT[name] + at, line) for line, at in zip(lines, (0, hang))]


def tiles(ink, cols, rows, paper=0):
    """2bpp tiles, row by row: colour 1 where ink = {(x, y)}, else colour `paper` (0 or 3)."""
    out = bytearray((b"\xff" if paper else b"\x00") * (cols * rows * 16))
    for x, y in ink:
        if not (0 <= x < cols * 8 and 0 <= y < rows * 8):
            raise ValueError(f"ink at {x},{y} outside {cols}x{rows} tiles")
        at, bit = (y // 8 * cols + x // 8) * 16 + y % 8 * 2, 0x80 >> x % 8
        out[at] |= bit
        out[at + 1] &= ~bit
    return bytes(out)


def record16(name, text, limit):
    """16x16 engine: one word per 8-pixel column (0 = next column, FFFE = next line), FFFF, tile bytes (u16), tiles.

    Tiles are in VRAM order: 16 columns, their top row then their bottom row. The columns of line 2 follow those of line 1."""
    lines = layout(name, text, limit)
    if name == "cutscene":
        cols = [(x + bdf.width(line, FONT[name]) + 7) // 8 for x, line in lines]
        codes = b"\xfe\xff".join(bytes(2 * n) for n in cols)
    else:
        cols, codes = [{"card": 22, "edit": 12}[name]], b""  # drawn whole, on a map the game holds
    blocks = -(-sum(cols) // 16)
    if blocks > 4:
        raise ValueError(f"{name}: {sum(cols)} columns, the line buffer holds 64: {text!r}")
    ink = [(first + x + dx, BASE[name] + dy) for (x, line), first in zip(lines, (0, cols[0] * 8)) for dx, dy in bdf.pixels(line, FONT[name])]
    data = tiles({(x % 128, y + x // 128 * 16) for x, y in ink}, 16, blocks * 2)
    return codes + b"\xff\xff" + len(data).to_bytes(2, "little") + data


def record8(text, limit):
    """8x8 engine: (header without the tile address, tiles).

    Header: tail (0 right, 1 left), columns of line 1, first and end column of line 2 (0, 0 = one line).
    Tiles: 5 rows of 26, one box row each: rows 1-3 with line 1 alone, then rows 2-3 with both lines (they share row 2)."""
    lines = layout("battle", text, limit)
    ink = [{(x + dx, base + dy) for dx, dy in bdf.pixels(line, FONT["battle"])} for (x, line), base in
           zip(lines, (15,) if len(lines) == 1 else (9, 20))]
    ends = [(x + bdf.width(line, FONT["battle"]) + 7) // 8 for x, line in lines]
    second = [lines[1][0] // 8, ends[1]] if len(lines) == 2 else [0, 0]
    data = tiles(ink[0], COLS, 3, 3) + tiles(set().union(*ink), COLS, 3, 3)[COLS * 16:]
    return bytes([int("<F3>" in text), ends[0], *second]), data


def texts(override=None):
    """[(id, table, slots, Japanese, text)]: text = English, or a marker where there is none. override = {id: text}."""
    limit, out = limits(), []
    for name, *_ in textdump.TABLES:
        for e in json.loads((extract.SCRIPT / f"{name}.json").read_text(encoding="utf-8")):
            text = (override or {}).get(e["id"]) or e["en"] or marker(e["id"], e["jp"], limit[name])
            if e["id"] in ONE_LINE and "|" in text:
                raise ValueError(f"{e['id']}: one line only, the scene does not wait: {text!r}")
            out.append((e["id"], name, e["slots"], e["jp"], text))
    return out


def main():
    limit, rows = limits(), []
    for id_, name, _, jp, text in texts():
        record8(text, limit[name]) if name == "battle" else record16(name, text, limit[name])
        rows.append("\t".join((id_, name, *(re.sub(r"<F\d>", "", t).replace("|", "\\n") for t in (jp, text)))))
    path = textdump.ROOT / "work" / "boxes_text.tsv"
    path.write_text("\n".join(rows) + "\n", encoding="utf-8", newline="\n")
    print(f"{len(rows)} strings fit their boxes; wrote {path.relative_to(textdump.ROOT)}")


if __name__ == "__main__":
    main()
