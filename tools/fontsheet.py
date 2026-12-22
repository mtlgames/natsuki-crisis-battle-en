"""Render the 16x16 kanji font out of a WRAM dump (font at $7F:4000, code -> offset table at $C2:5E1B).

    python -X utf8 tools/fontsheet.py work/qa/dcut/d.ram.bin work/font16.png [FIRST END]   (hex, END at most 140: the table stops there)
Each cell shows the glyph at 3x with its hex code above it.
"""
import sys
from pathlib import Path
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
ROM = (ROOT / "rom" / "Natsuki Crisis Battle (Japan).sfc").read_bytes()
OFFS = 0x25E1B


def tile2(b):
    return [[((b[y * 2] >> (7 - x)) & 1) | (((b[y * 2 + 1] >> (7 - x)) & 1) << 1) for x in range(8)] for y in range(8)]


def glyph(ram, code):
    """16x16 pixel rows of a code: two 2bpp tiles on top, two at +0x100."""
    off = int.from_bytes(ROM[OFFS + code * 2:OFFS + code * 2 + 2], "little")
    base = 0x10000 + 0x4000 + off
    rows = []
    for half in (base, base + 0x100):
        a, b = tile2(ram[half:half + 16]), tile2(ram[half + 16:half + 32])
        rows += [a[y] + b[y] for y in range(8)]
    return rows


def main():
    ram = Path(sys.argv[1]).read_bytes()
    lo, hi = (int(v, 16) for v in sys.argv[3:5]) if len(sys.argv) > 4 else (0, 0x140)
    cols, cw, ch = 20, 56, 66
    n = hi - lo
    im = Image.new("RGB", (cols * cw, -(-n // cols) * ch), (0, 0, 60))
    dr = ImageDraw.Draw(im)
    shades = [(0, 0, 0), (110, 110, 110), (180, 180, 180), (255, 255, 255)]
    for i in range(n):
        x, y = i % cols * cw + 4, i // cols * ch
        dr.text((x, y), f"{lo + i:03X}", fill=(255, 220, 0))
        for gy, row in enumerate(glyph(ram, lo + i)):
            for gx, v in enumerate(row):
                dr.rectangle((x + gx * 3, y + 13 + gy * 3, x + gx * 3 + 2, y + 15 + gy * 3), fill=shades[v])
    im.save(sys.argv[2])
    print(sys.argv[2], im.size)


if __name__ == "__main__":
    main()
