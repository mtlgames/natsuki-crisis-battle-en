"""Proportional bitmap fonts (BDF, fonts/): text width and pixels. Sources and licences: docs/fonts.md."""
from functools import cache
from pathlib import Path

FONTS = Path(__file__).resolve().parent.parent / "fonts"


@cache
def load(name):
    """{character: (advance, [(x, y)])}, y counted down from the top of the baseline row (negative = above it)."""
    font = {}
    for part in (FONTS / f"{name}.bdf").read_text(encoding="latin-1").split("STARTCHAR ")[1:]:
        head, bits = part.split("BITMAP\n")
        f = {k: [int(n) for n in v] for k, *v in map(str.split, head.splitlines()[1:]) if k in ("ENCODING", "DWIDTH", "BBX")}
        w, h, left, low = f["BBX"]
        rows = bits.split()[:h]
        if f["ENCODING"][0] >= 32:
            font[chr(f["ENCODING"][0])] = f["DWIDTH"][0], [
                (left + x, y - h - low + 1) for y, row in enumerate(rows) for x in range(w)
                if int(row, 16) >> len(row) * 4 - 1 - x & 1]
    return font


def width(text, name):
    """Pixels up to the last column with ink; raises ValueError on a character the font lacks."""
    return max([x + 1 for x, _ in pixels(text, name)] + [0])


def pixels(text, name):
    """[(x, y)] of the ink, pen starting at x = 0."""
    font, pen, out = load(name), 0, []
    for c in text:
        if c not in font:
            raise ValueError(f"no glyph for {c!r} in {name}: {text!r}")
        out += [(pen + x, y) for x, y in font[c][1]]
        pen += font[c][0]
    return out


def advance(text, name):
    """Where the pen stands after text."""
    return sum(load(name)[c][0] for c in text)
