"""The game's two text codecs and its string tables (tools/extract.py turns them into script/).

    python -X utf8 tools/textdump.py [OUT.tsv]     table, index, pointer, bytes used, text
<XX>/<XXXX> marks a code the table does not name; "/" would be ambiguous, so a line break prints as |.
"""
import re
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


def codes(table, breaks, width):
    """{character or <code>: bytes}, the inverse of a decoder's lookups."""
    enc = {v: k for k, v in table.items()}
    assert len(enc) == len(table), "two codes share a character: decoding would lose which"
    return enc | breaks | {"width": width}


E16 = codes(T16, {"|": b"\xfe\xff"}, 2)
E8 = codes(T8, {v: bytes([k]) for k, v in CTRL8.items()}, 1)


def encode(text, enc):
    """Bytes of a decoded string, end code included."""
    out = bytearray()
    for tok in re.findall(r"<[0-9A-F]{2,4}>|.", text, re.S):
        if tok in enc:
            out += enc[tok]
        elif len(tok) == 2 + 2 * enc["width"]:
            out += int(tok[1:-1], 16).to_bytes(enc["width"], "little")
        else:
            raise ValueError(f"no code for {tok!r} in {text!r}")
    return bytes(out) + b"\xff" * enc["width"]


ENC = {dec16: E16, dec8: E8}

# (name, decoder, pointer table offset, count, pointer bytes): docs/re/text.md
TABLES = [
    ("cutscene", dec16, 0x25DB2, 35, 3),
    ("card", dec16, 0x26385, 10, 3),
    ("edit", dec16, 0x339B4, 71, 3),
    ("battle", dec8, 0x319D5, 22, 2),
]


def pointers(rom, at, n, width):
    """File offsets a table names; a 16-bit pointer (width 2) is in the table's own bank."""
    return [at & 0xFF0000 | int.from_bytes(rom[p:p + 2], "little") if width == 2 else
            int.from_bytes(rom[p:p + 3], "little") & 0x3FFFFF for p in range(at, at + n * width, width)]


def tables(rom):
    """(name, decoder, pointer list) for each table."""
    return [(name, dec, pointers(rom, at, n, width)) for name, dec, at, n, width in TABLES]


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
