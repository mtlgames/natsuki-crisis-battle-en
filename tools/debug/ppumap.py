"""What a PPU dump shows where: BG tile numbers as a grid, sprites as a list (tools/shots.py SCENE --jp --dump makes the dump).

    python -X utf8 tools/debug/ppumap.py work/qa/jp/notice/notice bg 2 [x0,y0,x1,y1]     layer 1-3; cells in screen tiles, scroll applied
    python -X utf8 tools/debug/ppumap.py work/qa/jp/continue/continue obj [x0,y0,x1,y1]  pixels
Cells: tile number, v/h = flipped, .palette. A tile number counts from the layer's tile base; its VRAM byte address is base + number * size.
"""
import re
import sys
from pathlib import Path


def load(prefix):
    ppu = {k: v for k, v in re.findall(r"ppu\.(\S+)=(\S+)", Path(prefix + ".ppu.txt").read_text())}
    return ppu, Path(prefix + ".vram.bin").read_bytes(), Path(prefix + ".oam.bin").read_bytes()


def bg(ppu, vram, n):
    """{(screen column, row): map entry}, byte address of the layer's tiles."""
    p = f"layers[{n - 1}]."
    at, wide, tall = int(ppu[p + "tilemapAddress"]) * 2, ppu[p + "doubleWidth"] == "true", ppu[p + "doubleHeight"] == "true"
    dx, dy = int(ppu[p + "hscroll"]), int(ppu[p + "vscroll"]) + 1
    cells = {}
    for row in range(28):
        for col in range(32):
            x, y = (col + dx // 8) % (64 if wide else 32), (row + dy // 8) % (64 if tall else 32)
            i = at + ((x // 32 + y // 32 * (1 + wide)) * 1024 + y % 32 * 32 + x % 32) * 2
            cells[col, row] = vram[i] | vram[i + 1] << 8
    return cells, int(ppu[p + "chrAddress"]) * 2


def main():
    prefix, kind, *rest = sys.argv[1:]
    ppu, vram, oam = load(prefix)
    if kind == "bg":
        n = int(rest.pop(0))
        x0, y0, x1, y1 = map(int, rest[0].split(",")) if rest else (0, 0, 32, 28)
        cells, base = bg(ppu, vram, n)
        print(f"mode {ppu['bgMode']} layer {n} tiles at {base:04X} hscroll {ppu[f'layers[{n - 1}].hscroll']} vscroll {ppu[f'layers[{n - 1}].vscroll']}")
        for row in range(y0, y1):
            print(f"{row:2}", " ".join(f"{e & 1023:03X}{'v' if e >> 15 else ''}{'h' if e >> 14 & 1 else ''}.{e >> 10 & 7}" for col in range(x0, x1) for e in [cells[col, row]]))
        return
    x0, y0, x1, y1 = map(int, rest[0].split(",")) if rest else (0, 0, 256, 224)
    print({k: v for k, v in ppu.items() if k.startswith("oam")})
    for i in range(128):
        x, y, t, a = oam[i * 4:i * 4 + 4]
        hi = oam[512 + i // 4] >> i % 4 * 2 & 3
        x -= (hi & 1) << 8
        if x0 <= x < x1 and y0 <= y < y1:
            print(f"{i:3} x {x:3} y {y:3} tile {t | (a & 1) << 8:03X} {'big' if hi & 2 else 'small'} pal {a >> 1 & 7} prio {a >> 4 & 3} {'h' if a & 64 else ''}{'v' if a & 128 else ''}")


if __name__ == "__main__":
    main()
