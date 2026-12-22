"""Text drawn as tiles (docs/re/graphics.md, G7-G14): open a packed block, draw the English on its cells, pack it again.

Each group is a function(blocks) that edits Block objects; apply() runs them all for the build. Arrangements (which tile sits where on the
screen) were read from the original with tools/shots.py --jp --dump and tools/debug/ppumap.py. Look at the result with tools/shots.py.
"""
from PIL import Image, ImageDraw, ImageFont

import bdf
import lz
import textdump

FONTS = textdump.ROOT / "fonts"


class Block:
    """An LZSS block as tiles; get and put take (tile, x, y)."""

    def __init__(self, rom, at, bpp):
        packed, self.end = lz.decompress(rom, at)
        self.at, self.bpp, self.data = at, bpp, bytearray(lz.interleave(packed))

    def _bits(self, tile, x, y):
        for bit, plane in enumerate((0, 1, 16, 17)[:self.bpp]):
            yield bit, tile * self.bpp * 8 + y * 2 + plane, 0x80 >> x

    def get(self, tile, x, y):
        return sum(bool(self.data[at] & mask) << bit for bit, at, mask in self._bits(tile, x, y))

    def put(self, tile, x, y, c):
        for bit, at, mask in self._bits(tile, x, y):
            self.data[at] = self.data[at] | mask if c >> bit & 1 else self.data[at] & ~mask

    def resize(self, tiles):
        self.data = self.data[:tiles * self.bpp * 8].ljust(tiles * self.bpp * 8, b"\0")

    def words(self):
        """A tilemap block as a list of map entries."""
        return [int.from_bytes(self.data[i:i + 2], "little") for i in range(0, len(self.data), 2)]

    def set_words(self, words):
        self.data = bytearray(b"".join(w.to_bytes(2, "little") for w in words))

    def save(self, rom, out, store):
        """In place when it fits, else in free space with every loader pointed there."""
        packed = lz.compress(lz.deinterleave(bytes(self.data)))
        if self.at + len(packed) <= self.end:
            out[self.at:self.at + len(packed)] = packed
            return
        new = store(packed)
        for site in lz.blocks(rom)[self.at]:  # LDX #lo / STX $69 / LDA #bank
            out[site + 1:site + 3], out[site + 6] = (new & 0xFFFF).to_bytes(2, "little"), new >> 16


class Cells:
    """A picture made of tiles: {(column, row): tile}. Drawing outside its cells raises, unless spill is set."""

    def __init__(self, block, cells, spill=False):
        self.block, self.cells, self.spill = block, cells, spill

    @classmethod
    def grid(cls, block, rows, **kw):
        """rows = lists of tile numbers, None = no cell."""
        return cls(block, {(c, r): t for r, row in enumerate(rows) for c, t in enumerate(row) if t is not None}, **kw)

    def get(self, x, y):
        t = self.cells.get((x // 8, y // 8))
        return None if t is None else self.block.get(t, x % 8, y % 8)

    def put(self, x, y, c):
        t = self.cells.get((x // 8, y // 8))
        if t is not None:
            self.block.put(t, x % 8, y % 8, c)
        elif not self.spill:
            raise ValueError(f"no tile at {x},{y} (colour {c})")

    def size(self):
        return max(c for c, _ in self.cells) * 8 + 8, max(r for _, r in self.cells) * 8 + 8

    def replace(self, box, colours, by):
        """Inside box (x0, y0, x1, y1) turn the colours into `by`: takes the old lettering off its paper."""
        for y in range(box[1], box[3]):
            for x in range(box[0], box[2]):
                if self.get(x, y) in colours:
                    self.put(x, y, by)

    def draw(self, ink, x, y, colour):
        for dx, dy in ink:
            self.put(x + dx, y + dy, colour)


def sprites(*places):
    """Cells of sprites: (tile, x, y in cells, 16x16?) with the 16-tile rows of sprite memory."""
    out = {}
    for tile, col, row, big in places:
        for r in range(1 + big):
            for c in range(1 + big):
                out[col + c, row + r] = tile + r * 16 + c
    return out


def label(text, font):
    """Bitmap text: (pixels with the baseline at y 0, width)."""
    return bdf.pixels(text, font), bdf.width(text, font)


def lettering(text, name, size, gap=1, stretch=1.0):
    """TrueType text without smoothing, `stretch` times as tall: {(x, y)} from the top left of its ink."""
    font, pen, ink = ImageFont.truetype(str(FONTS / name), size * 4), 0, set()
    for before, c in zip(" " + text, text):
        pen -= 3 * (before + c == "VA")  # both lean away from each other
        im = Image.new("L", (size * 12, size * 12))
        ImageDraw.Draw(im).text((size * 4, size * 8), c, font=font, fill=255, anchor="ls")
        im = im.resize((size * 3, round(size * 3 * stretch)), Image.BOX)
        glyph = {(x, y) for x in range(im.width) for y in range(im.height) if im.getpixel((x, y)) > 127}
        left = min(x for x, _ in glyph)
        ink |= {(pen + x - left, y) for x, y in glyph}
        pen += max(x for x, _ in glyph) - left + 1 + gap
    top = min(y for _, y in ink)
    return {(x, y - top) for x, y in ink}


def place(ink, box):
    """The offset that centres ink in box."""
    xs, ys = [x for x, _ in ink], [y for _, y in ink]
    return (box[0] + box[2] - min(xs) - max(xs) - 1) // 2, (box[1] + box[3] - min(ys) - max(ys) - 1) // 2


def centred(cells, ink, box, colour):
    cells.draw(ink, *place(ink, box), colour)


def clear(cells):
    for c, r in cells.cells:
        for i in range(64):
            cells.put(c * 8 + i % 8, r * 8 + i // 8, 0)


def ring(ink):
    """The pixels around ink, corners included."""
    return {(x + i, y + j) for x, y in ink for i in (-1, 0, 1) for j in (-1, 0, 1)} - set(ink)


# ---- the groups ----

HUD = ["Natsuki", "Rina", "Yanagisawa", "Kandori", "Endo", "Hondo", "Bigaro", "Tsuguo", "Natsuki", "Rina", "Kandori", "Disciple"]  # by character id
HUD_TABLE = 0x00D2BB  # 8 bytes a character: u16 source (0x2DD5 + offset in the block), bytes of a tile row, VRAM word for 1P, for 2P
HUD_RIGHT = 0xA00  # bytes from 1P's copy of the names to 2P's; asm/letters.asm hud_side adds it


def hud(blocks):
    """G7: names under the life bars, 8 cells for each side. Two copies: 1P's start at the left edge, 2P's (HUD_RIGHT) end at the right one."""
    tiles, names = blocks(0x070020, 2), sorted(set(HUD), key=HUD.index)
    half = -(-len(names) // 2) * 32
    assert half * 16 == HUD_RIGHT
    tiles.resize(half * 2)
    tiles.data[:] = bytes(len(tiles.data))
    first = {name: i // 2 * 32 + i % 2 * 8 for i, name in enumerate(names)}
    size = {}
    for name in names:
        ink, _ = label(name, "helvB10")
        left, right = min(x for x, _ in ink), max(x for x, _ in ink)
        size[name] = -(-(right - left + 3) // 8)
        assert size[name] <= 8
        for copy, x in ((0, 1 - left), (half, size[name] * 8 - 2 - right)):
            cells = Cells.grid(tiles, [[copy + first[name] + r * 16 + c for c in range(size[name])] for r in range(2)])
            cells.draw(ring(ink), x, 12, 3)
            cells.draw(ink, x, 12, 1)
    for i, name in enumerate(HUD):
        entry = (0x2DD5 + first[name] * 16, size[name] * 16, 0x5280, 0x5300 - size[name] * 8)
        blocks.out[HUD_TABLE + i * 8:HUD_TABLE + i * 8 + 8] = b"".join(v.to_bytes(2, "little") for v in entry)


def bubbles(blocks):
    """G8, G9: Natsuki on the continue screen and at game over; both are 16x16 sprites side by side."""
    tiles = blocks(0x173697, 4)
    for first, right, x, lines in ((0x44, 39, 2, ("PRESS", "START")), (0x60, 48, 0, ("HURRY,", "HURRY!"))):  # the smile right of 39 stays
        cells = Cells(tiles, sprites(*((first + i * 2, i % 3 * 2, i // 3 * 2, 1) for i in range(6))))
        cells.replace((0, 6, right, 31), {3, 5}, 6)
        for text, y in zip(lines, (15, 26)):
            cells.draw(label(text, "helvB10")[0], x, y, 3)
    gasp = Cells(tiles, sprites((0x2E, 0, 0, 1), (0x40, 2, 0, 1), (0x42, 4, 0, 1)))
    gasp.replace((0, 0, 48, 16), {1, 2}, 0)
    centred(gasp, lettering("NOOO!", "Knewave-Regular.ttf", 13), (0, 0, 48, 16), 1)


def game_over(blocks):
    """G10: two words on layer 1, a childish drawl like the original's."""
    tiles = blocks(0x142EDA, 4)
    # x: together the words stand in the middle of the screen. y 9 keeps off OVAAR's top row, which is two cells short of the others
    for text, right, rows in (("GAAME", 87, [range(0x01, 0x0C), range(0x11, 0x1C), [*range(0x0C, 0x10), *range(0x20, 0x27)], [*range(0x1C, 0x20), *range(0x30, 0x37)]]),
                              ("OVAAR", 87, [[*range(0x28, 0x30), 0x40, 0x41], [*range(0x38, 0x40), 0x50, 0x51, 0x52], range(0x43, 0x4F), range(0x53, 0x5F)])):
        cells = Cells.grid(tiles, rows)
        clear(cells)
        ink = lettering(text, "Knewave-Regular.ttf", 21, gap=2, stretch=1.2)
        x, y = right - 1 - max(x for x, _ in ink), 9
        cells.draw(ring(ink), x, y, 2)
        cells.draw(ink, x, y, 1)
    clear(Cells.grid(tiles, [[0x10, 0x27, 0x37, 0x42, 0x4F]]))  # tails and marks above and below the words


BANNER = {  # block 161452, 24 pixels wide: rows of tiles, first and last row whose left edge is the cloth's, rise per 10 px to the right, first text row
    "partly unrolled": ([(0xB3, 0xB4, 0xB5), (0xC3, 0xC4, 0xC5), (0xD3, 0xD4, 0xD5)], 9, 14, 3, 10, 18),
    "swinging left": ([(t, t + 1, t + 2) for t in (0xB6, 0xC6, 0xD6, 0xE6, 0xB9, 0xC9, 0xD9)], 14, 46, 3, 10, 99),
    "swinging right": ([(0xFC, 0xFD, 0xFE), (0x100, 0x101, 0xEF), (0x108, 0x109, 0xFF), (0x102, 0x103, 0x104), (0x10A, 0x10B, 0x10C), (0x105, 0x106, 0x107)], 12, 44, 3, 8, 99),
    "straight": ([(t, t + 1, t + 2) for t in (0xBC, 0xCC, 0xDC, 0xEC, 0xF0, 0xF3, 0xF6)], 14, 48, 0, 10, 99)}
BANNER_LETTERS = {
    "N": ("##...##", "###..##", "####.##", "##.####", "##..###", "##...##"),
    "A": ("..###..", ".##.##.", "##...##", "#######", "##...##", "##...##"),
    "O": (".#####.", "##...##", "##...##", "##...##", "##...##", ".#####."),
    "Y": ("##...##", "##...##", ".##.##.", "..###..", "..###..", "..###.."),
    "+": (".##.##.", "#######", "#######", ".#####.", "..###..", "...#...")}  # a heart


def banner(blocks):
    """G12: Endo's vow on the hanging cloth, read downwards: NAOYA and a heart."""
    tiles = blocks(0x161452, 4)
    for rows, top, bottom, rise, start, last in BANNER.values():
        cells = Cells.grid(tiles, rows)
        height = len(rows) * 8
        edge = [next((x for x in range(24) if cells.get(x, y)), 0) for y in range(height)]
        cells.replace((0, 0, 24, height), {0xB, 0xE}, 7)
        for i, letter in enumerate("NAOYA+"):
            for v, line in enumerate(BANNER_LETTERS[letter]):
                for u in range(7):
                    y = start + i * 7 + v - round(u * rise / 10)
                    x = edge[min(max(y, top), bottom)] + 5 + u
                    if line[u] == "#" and y <= last and cells.get(x, y) in (7, 8):
                        cells.put(x, y, 0xB)


def unavailable(blocks):
    """G13: Kocho's speech bubble over his portrait."""
    cells = Cells.grid(blocks(0x143425, 4), [range(0x3A9, 0x3AF), range(0x3AF, 0x3B5), (0x3C2, 0x391, 0x3BF, 0x3C0, 0x3C1, 0x3BE)])
    for box in ((8, 2, 40, 20), (5, 4, 43, 17)):  # inside the bubble's outline
        cells.replace(box, {0xF, 1, 3}, 0xD)
    for text, y in (("CAN'T", 10), ("USE ME!", 19)):
        ink = label(text, "helvB08")[0]
        cells.draw(ink, 24 - (min(x for x, _ in ink) + max(x for x, _ in ink) + 1) // 2, y, 0xF)


CHARGE = ("###.#.#.###.###.###.###", "#...#.#.#.#.#.#.#...#..", "#...###.###.##..#.#.##.", "#...#.#.#.#.#.#.#.#.#..", "#...#.#.#.#.#.#.#.#.#..",
          "###.#.#.#.#.#.#.###.###")  # helvB08 is too wide for the paper
UP = ("##..##.#####.", "##..##.##..##", "##..##.##..##", "##..##.#####.", "##..##.##....", ".####..##....")  # the fingers leave no room for a wider line


def sign(blocks):
    """G14: the sheet the principal holds up on a charging step."""
    cells = Cells.grid(blocks(0x176EF0, 4), [(0x4A, 0x4B, 0x65, 0x66), (0x5A, 0x5B, 0x63, 0x64)])
    cells.replace((5, 1, 27, 15), {6, 8, 0xE}, 0xF)
    for word, x, y in ((CHARGE, 4, 2), (UP, 9, 9)):
        cells.draw([(i, j) for j, line in enumerate(word) for i, c in enumerate(line) if c == "#"], x, y, 0xE)


def notice(blocks):
    """G11: power-on notice, three lines of 8x16 cells on layer 3."""
    tiles, tilemap = blocks(0x1706AA, 2), blocks(0x200071, 2)
    words = tilemap.words()
    old = [i for i, w in enumerate(words) if w & 0x3FF]
    attr = words[old[0]] & 0xFC00
    for i in old:
        words[i] = attr
    lines = [(11, "©HIROHISA TSURUTA/SHUEISHA"), (14, "©ANGEL/SHUEISHA 1995"), (17, "MADE IN JAPAN")]
    pictures, used = [], 1
    for row, text in lines:
        ink, width = label(text, "helvB14")
        cols = -(-width // 16) * 2  # even, so that its middle is the screen's
        first = 16 - cols // 2
        cells = {(c, r): used + r * cols + c for c in range(cols) for r in range(2)}
        used += cols * 2
        for (c, r), t in cells.items():
            words[(row + r) * 32 + first + c] = attr | t
        pictures.append((cells, ink, (cols * 8 - width) // 2))
    tiles.resize(used)
    tiles.data[:] = bytes(len(tiles.data))
    for cells, ink, x in pictures:
        Cells(tiles, cells).draw(ink, x, 13, 1)
    tilemap.set_words(words)


GROUPS = (hud, bubbles, game_over, notice, banner, unavailable, sign)


def opener(rom, out=None):
    """blocks(at, bpp): the Block at that file offset, one object per block; blocks.out = the ROM being built, for tables."""
    opened = {}

    def blocks(at, bpp):
        if at not in opened:
            opened[at] = Block(rom, at, bpp)
        return opened[at]

    blocks.opened, blocks.out = opened, out
    return blocks


def apply(rom, out, store):
    blocks = opener(rom, out)
    for draw in GROUPS:
        draw(blocks)
    for block in blocks.opened.values():
        block.save(rom, out, store)
