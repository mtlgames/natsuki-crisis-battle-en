"""Fight calls as sprites (G3-G6 in docs/re/graphics.md): round call, result, HYAKU call and count, drawn in fonts/Knewave-Regular.ttf.

    python -X utf8 tools/letters.py     draws every call to work/gfx/letters.png

A word is a strip of 8x16-pixel slots in VRAM (16 slots in a 0x400-byte chunk); a layout is a list of 5-byte sprite records.
Formats, loaders and the RAM behind them: docs/re/graphics.md, "Sprite lettering". Code: asm/letters.asm.
"""
from functools import lru_cache

from PIL import Image, ImageDraw, ImageFont

import textdump

FONT = textdump.ROOT / "fonts" / "Knewave-Regular.ttf"
RED, SHADE, WHITE = 9, 10, 11  # colours of the original lettering: fill, rounded corners, outline
SLOTS = 16  # 8x16 slots in a chunk

NAMES = ["NATSUKI", "RINA", "BIGARO", "YANAGISAWA", "HONDO", "ENDO", "TSUGUO", "KANDORI"]  # the game's order, table $C0:DE5B
DIGIT = 11  # pixels from one digit of the HYAKU count to the next
# Result calls stand above the fighters, 46 pixels higher than the original's: the English is longer and ran into raised fists and heads,
# and that many sprites on one line made the game drop parts of a fighter. asm/letters.asm puts the HYAKU count on the same height
RESULT_Y = -62


@lru_cache(None)
def word(text, size=16):
    """(width, {(x, y): colour}) in a 16-pixel line, outline included."""
    font = ImageFont.truetype(str(FONT), size)
    pen, ink = 1, set()
    for c in text:
        im = Image.new("1", (48, 32))
        draw = ImageDraw.Draw(im)
        draw.fontmode = "1"
        draw.text((8, 15), c, font=font, fill=1, anchor="ls")
        glyph = {(x, y) for x in range(48) for y in range(32) if im.getpixel((x, y))}
        if not glyph:  # a space
            pen += 6
            continue
        left, right = min(x for x, _ in glyph), max(x for x, _ in glyph)
        ink |= {(pen + x - left, min(max(y, 1), 14)) for x, y in glyph}
        pen += right - left + 2  # one pixel of outline between two letters
    out = {(x + i, y + j): WHITE for x, y in ink for i in (-1, 0, 1) for j in (-1, 0, 1) if not i or not j}
    for x, y in ink:
        edge = [(x + i, y + j) not in ink for i, j in ((-1, 0), (1, 0), (0, -1), (0, 1))]
        out[x, y] = SHADE if (edge[0] or edge[1]) and (edge[2] or edge[3]) and sum(edge) == 2 else RED
    return pen, out


class Chunks:
    """Slots of consecutive VRAM chunks; add() places a strip and returns its slot numbers."""

    def __init__(self, slots):
        self.size, self.used, self.pixels = slots, 0, {}

    def add(self, text, width=None, size=16):
        """width: pixels to centre the word in (default: its own)."""
        w, ink = word(text, size)
        shift = 0 if width is None else (width - w) // 2
        if shift < 0:
            raise ValueError(f"{text}: {w} px, room for {width}")
        first, n = self.used, -(-(width or w) // 8)
        self.used += n
        if self.used > self.size:
            raise ValueError(f"{text}: slot {self.used} of {self.size}")
        for (x, y), c in ink.items():
            self.pixels[first * 8 + x + shift, y] = c
        return list(range(first, first + n))

    def add_centred(self, text):
        """add() with the word in the middle of its slots, for a call that is centred by slots."""
        return self.add(text, -(-word(text)[0] // 8) * 8)

    def data(self):
        """4bpp tiles, chunk by chunk: 16 top halves, 16 bottom halves."""
        out = bytearray(self.size * 64)
        for (x, y), c in self.pixels.items():
            slot = x // 8
            tile = slot // SLOTS * 32 + slot % SLOTS + y // 8 * 16
            for bit, at in enumerate((0, 1, 16, 17)):
                if c >> bit & 1:
                    out[tile * 32 + y % 8 * 2 + at] |= 0x80 >> x % 8
        return bytes(out)


def layout(parts):
    """Sprite records for [(x of the first slot, y, slots)]: flag (1 = 16x16), x, y, tile word (priority 3, palette 0); FF ends."""
    out = b""
    for x, y, slots in parts:
        i = 0
        while i < len(slots):
            s = slots[i]
            big = i + 1 < len(slots) and slots[i + 1] == s + 1 and s % SLOTS != SLOTS - 1
            tile = s // SLOTS * 32 + s % SLOTS
            for flag, dy, t in ((1, 0, tile),) if big else ((0, 0, tile), (0, 8, tile + 16)):
                at = x + i * 8
                assert -128 <= at < 128
                out += bytes([flag, at & 255, y + dy & 255, t, 0x30])
            i += 1 + big
    return out + b"\xff"


def clip(slots, keep):
    """The middle `keep` slots, centred on x 0: the original opens and closes its calls this way."""
    cut = (len(slots) - keep) // 2
    return [(cut * 8 - len(slots) * 4, -16, slots[cut:cut + keep])]


def calls():
    """({chunk name: tiles}, {layout id: records}, {asm define: value}). Layout ids: ("round" | "result" | "hyaku", number)."""
    chunks, lay, define = {}, {}, {}

    # G3 round call: frames 0-2 "ROUND 1" closing, 3-4 nothing, 5-8 "BEGIN!!" opening; 9-12 rounds 2 and 3; 13-14 "EXTRA ROUND"
    c = Chunks(32)
    lead = c.add("ROUND")
    rounds = [lead + c.add(d, 16) for d in "123"]
    extra = c.add("EXTRA")
    begin = c.add_centred("BEGIN!!")
    for first, slots in zip((0, 9, 11), rounds):
        lay["round", first] = layout([(-39, -16, slots)])
        lay["round", first + 1] = layout([(-23, -16, slots[2:8])])
    lay["round", 2] = layout([(-7, -16, slots[4:6])])
    lay["round", 13] = layout([(-64, -16, extra), (4, -16, lead)])
    lay["round", 14] = layout([(-24, -16, extra[5:]), (4, -16, lead[:2])])
    lay["round", 3] = lay["round", 4] = b"\xff"
    for frame, keep in zip((5, 6, 7, 8), (2, 4, 6, len(begin))):
        lay["round", frame] = layout(clip(begin, keep))
    chunks["round"] = c.data()

    # G5 HYAKU call: 12-15 "READY" opening and closing, 16-19 "BEGIN!!" opening
    c = Chunks(32)
    ready, begin = c.add_centred("READY"), c.add_centred("BEGIN!!")
    for first, slots in ((12, ready), (16, begin)):
        for i, keep in enumerate((2, 4, 6, len(slots))):
            lay["hyaku", first + i] = layout(clip(slots, min(keep, len(slots))))
    chunks["ready"] = c.data()

    # G6 HYAKU count: 0-8 the digits 1-9, 9 the digit 0, 11 "BEATEN!!"
    c = Chunks(32)
    for i, d in enumerate("1234567890"):
        lay["hyaku", i] = layout([(0, 0, c.add(d, 16))])
    beaten = c.add("BEATEN!!")
    lay["hyaku", 11] = layout([(0, 0, beaten)])
    chunks["count"] = c.data()
    for n in (1, 2, 3):
        define[f"count_x{n}"] = 128 - (n * DIGIT + 8 + word("BEATEN!!")[0]) // 2
    define["digit"] = DIGIT

    # G4 result. Chunk 0: the name, loaded for the fighter it is about; 1: WINS, LOSES; 2: DRAW, PLUS; 3: CRUSHING WIN!!, its end in 1
    c = Chunks(64)
    c.used = 16
    wins, loses = c.add("WINS"), c.add("LOSES")
    width, ink = word("CRUSHING WIN!!")
    crush = [*range(48, 64), *range(c.used, c.used + -(-width // 8) - 16)]
    assert crush[-1] < 32
    for (x, y), colour in ink.items():
        c.pixels[crush[x // 8] * 8 + x % 8, y] = colour
    c.used = 32
    draw = c.add_centred("DRAW")
    plus = [c.add(x, 16) for x in "PLUS"]
    assert c.used <= 48
    chunks["result"] = c.data()[0x400:]
    names = b""
    verdict_x = []
    verdict = (word("WINS")[0] + word("LOSES")[0]) // 2
    for i, name in enumerate(NAMES):
        n = Chunks(16)
        slots = n.add(name)
        names += n.data()
        left = 128 - (word(name)[0] + 7 + verdict) // 2  # the whole line is centred; the name is drawn at x 0x68
        lay["result", i] = layout([(left - 0x68, RESULT_Y, slots)])
        verdict_x.append(left + word(name)[0] + 7)
    chunks["names"] = names
    lay["result", 8], lay["result", 9] = layout([(0, RESULT_Y, wins)]), layout([(0, RESULT_Y, loses)])
    lay["result", 10] = layout([(-len(draw) * 4, RESULT_Y, draw)])
    lay["result", 15] = b"\xff"  # five letters fly off one by one: しかも with its two marks; the fifth stays empty
    for i, slots in enumerate(plus):
        lay["result", 11 + i] = layout([(0, RESULT_Y, slots)])  # 8 right of the original's cells, so that four letters are centred
    lay["result", 16] = layout([(-width // 2, RESULT_Y, crush)])
    for i, x in enumerate(verdict_x):
        define[f"verdict_x{i}"] = x
    return chunks, lay, define


TABLES = {"round": 0x01CEFC, "result": 0x01CF29, "hyaku": 0x01CF86}  # 24-bit pointers to the layouts, read with bank $C1
# Loader = PHX, LDX #source, STX $00, LDA #bank, STA $02, LDX #size, STX $03: (address of its LDX, chunk, offset in the chunk, bytes)
LOADERS = [(0x00D5FF, "round", 0, 0x800), (0x00D6AD, "names", 0, 0x400), (0x00D6CB, "result", 0, 0x400), (0x00D6E9, "result", 0x400, 0x400),
           (0x00D707, "result", 0x800, 0x400), (0x00D743, "ready", 0, 0x800), (0x00D773, "count", 0, 0x400), (0x00D7A3, "count", 0x400, 0x400)]
LAYOUTS = (0x01DF61, 0x01FE00)  # free space in bank $C1


def apply(rom, out, store):
    """Write tiles, layouts and pointers into out; store(data) puts data in free space. Returns the asm defines."""
    chunks, lay, define = calls()
    at = {name: store(data) for name, data in chunks.items()}
    for site, name, offset, size in LOADERS:
        assert out[site] == 0xA2 and out[site + 5] == 0xA9 and out[site + 9] == 0xA2, f"{site:06X} is no loader"
        source = at[name] + offset
        out[site + 1:site + 3] = (source & 0xFFFF).to_bytes(2, "little")
        out[site + 6] = source >> 16
        out[site + 10:site + 12] = size.to_bytes(2, "little")
    pos, end = LAYOUTS
    for (table, number), records in lay.items():
        assert pos + len(records) <= end and rom[pos:pos + len(records)] == b"\xff" * len(records), f"{pos:06X} is not free"
        out[pos:pos + len(records)] = records
        out[TABLES[table] + number * 3:TABLES[table] + number * 3 + 3] = (0xC00000 | pos).to_bytes(3, "little")
        pos += len(records)
    define["names"] = at["names"]
    return define


def main():
    chunks, lay, define = calls()
    words = [f"{n} {v}" for n in NAMES for v in ("WINS", "LOSES")] + ["ROUND 1", "ROUND 2", "ROUND 3", "EXTRA ROUND", "BEGIN!!", "READY",
                                                                        "DRAW", "PLUS", "CRUSHING WIN!!", "1234567890 BEATEN!!"]
    im = Image.new("RGB", (450, 18 * ((len(words) + 1) // 2)), (60, 70, 70))
    for i, text in enumerate(words):
        for (x, y), c in word(text)[1].items():
            im.putpixel((i % 2 * 220 + x, i // 2 * 18 + y), {RED: (255, 0, 0), SHADE: (255, 80, 80), WHITE: (255, 255, 255)}[c])
    path = textdump.ROOT / "work" / "gfx" / "letters.png"
    path.parent.mkdir(parents=True, exist_ok=True)
    im.resize((im.width * 3, im.height * 3), 0).save(path)
    print({n: len(d) for n, d in chunks.items()}, sum(map(len, lay.values())), "bytes of layouts", define, f"\nwrote {path}")


if __name__ == "__main__":
    main()
