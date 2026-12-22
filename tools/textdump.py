"""Decode every known string table of the original ROM (recon view; phase 4 turns this into script/).

    python -X utf8 tools/textdump.py [OUT.tsv]     table, index, pointer, bytes used, text
<XX>/<XXXX> marks a code the table does not name; "/" would be ambiguous, so a line break prints as |.
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ROM = ROOT / "rom" / "Natsuki Crisis Battle (Japan).sfc"
CTRL8 = {0xFE: "|", 0xF0: "<F0>", 0xF1: "<F1>", 0xF2: "<F2>", 0xF3: "<F3>"}


def load(name):
    rows = (ROOT / "tbl" / name).read_text(encoding="utf-8").splitlines()
    return {bytes.fromhex(k): v for k, v in (r.split("=", 1) for r in rows if r and not r.startswith("#"))}


T8, T16 = load("jp8.tbl"), load("jp16.tbl")


def dec16(rom, at):
    """(text, end offset) of a u16 string: FFFF ends it, FFFE breaks the line."""
    out = []
    while True:
        w = rom[at:at + 2]
        at += 2
        if w == b"\xff\xff":
            return "".join(out), at
        out.append("|" if w == b"\xfe\xff" else T16.get(w, f"<{w[1]:02X}{w[0]:02X}>"))


def dec8(rom, at):
    """(text, end offset) of a byte string: FF ends it, FE breaks the line, F0-F3 place the text and the tail."""
    out = []
    while rom[at] != 0xFF:
        b = rom[at]
        out.append(CTRL8.get(b) or T8.get(bytes([b]), f"<{b:02X}>"))
        at += 1
    return "".join(out), at + 1


def ptrs24(rom, at, n):
    return [(rom[at + i * 3 + 2] & 0x3F) << 16 | rom[at + i * 3] | rom[at + i * 3 + 1] << 8 for i in range(n)]


def ptrs16(rom, at, n):
    return [at & 0xFF0000 | rom[at + i * 2] | rom[at + i * 2 + 1] << 8 for i in range(n)]


def tables(rom):
    """(name, decoder, pointer list) for each table in docs/re/text.md."""
    return [
        ("cutscene", dec16, ptrs24(rom, 0x25DB2, 35)),
        ("card", dec16, ptrs24(rom, 0x26385, 10)),
        ("edit", dec16, ptrs24(rom, 0x339B4, 71)),
        ("battle", dec8, ptrs16(rom, 0x319D5, 22)),
    ]


def main():
    rom = ROM.read_bytes()
    rows = []
    for name, dec, ptrs in tables(rom):
        for i, p in enumerate(ptrs):
            text, end = dec(rom, p)
            rows.append(f"{name}\t{i}\t{p:06X}\t{end - p}\t{text}")
    text = "\n".join(rows) + "\n"
    if len(sys.argv) > 1:
        Path(sys.argv[1]).write_text(text, encoding="utf-8")
        print(len(rows), "strings")
    else:
        print(text, end="")


if __name__ == "__main__":
    main()
