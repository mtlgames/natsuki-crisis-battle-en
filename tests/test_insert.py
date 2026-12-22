"""Phase 5: the English build. Records hold the typeset pixels, pointers land on them, nothing else in the ROM changes."""
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "tools")]
import bdf  # noqa: E402
import build  # noqa: E402
import gfx  # noqa: E402
import insert  # noqa: E402
import letters  # noqa: E402
import lz  # noqa: E402
import repack  # noqa: E402
import textdump  # noqa: E402
import textgfx  # noqa: E402

pytestmark = pytest.mark.skipif(not build.ROM.is_file(), reason="ROM absent")
CODE = [(0x25B9E, 0x25B9F), (0x25C3C, 0x25C40), (0x25D38, 0x25D3A), (0x25D48, 0x25D4B), (0x25D52, 0x25D55), (0x2DB00, 0x2DC00),
        (0x30F64, 0x30F67), (0x34B00, 0x34C00), (0x32E17, 0x32E1B), (0x32E29, 0x32E2D)]  # asm/text.asm
CALLS = [(0xD285, 0xD28C), (0xDDE4, 0xDDF5), (0xDFE3, 0xDFEB), (0xE060, 0xE123), (0xE151, 0xE155), (0xE185, 0xE18E), (0x1FE00, 0x1FF00),  # asm/letters.asm
         letters.LAYOUTS, (0x1CEFC, 0x1CFC2), *((site, site + 12) for site, *_ in letters.LOADERS), (gfx.HUD_TABLE, gfx.HUD_TABLE + 96)]


@pytest.fixture(scope="module")
def rom():
    return build.ROM.read_bytes()


@pytest.fixture(scope="module")
def en():
    return build.build()


def ink(data, cols):
    """{(x, y)} of colour 1 in 2bpp tiles laid out row by row."""
    return {(i % cols * 8 + x, i // cols * 8 + y) for i in range(len(data) // 16) for y in range(8) for x in range(8)
            if data[i * 16 + y * 2] >> 7 - x & 1 and not data[i * 16 + y * 2 + 1] >> 7 - x & 1}


@pytest.fixture(scope="module")
def drawn(rom):
    """{offset: Block} of the packed blocks with English lettering."""
    blocks = gfx.opener(rom, bytearray(rom))
    for draw in gfx.GROUPS:
        draw(blocks)
    return blocks.opened


def test_loaders_reach_the_drawn_blocks(rom, en, drawn):
    sites = lz.blocks(rom)
    for at, block in drawn.items():
        assert sites[at]
        for site in sites[at]:
            source = int.from_bytes(en[site + 1:site + 3] + en[site + 6:site + 7], "little") & 0x3FFFFF
            assert lz.interleave(lz.decompress(en, source)[0]) == block.data, f"{at:06X}"


def test_only_text_lettering_and_free_space_change(rom, en, drawn):
    packed = [(at, block.end) for at, block in drawn.items()] + [(site, site + 7) for at in drawn for site in lz.blocks(rom)[at]]
    allowed = [(0xFFDC, 0xFFE0), *insert.FREE, *CODE, *CALLS, *packed, *repack.text_ranges(rom).values(), *((at, at + n * w) for _, _, at, n, w in textdump.TABLES)]
    diff = [i for i in range(len(rom)) if rom[i] != en[i]]
    assert len(en) == len(rom)
    assert not [f"{i:06X}" for i in diff if not any(a <= i < b for a, b in allowed)]
    for a, b in CODE[5], CODE[7]:
        assert rom[a:b] == b"\xff" * (b - a)


def test_checksum(rom):
    assert build.checksum(rom) == rom  # the rule gives the original's own checksum


# Bytes that look like a jump into the middle of replaced code. Read one by one in the original: operands of SEP #$20, STX, BPL and LDA, or data.
NO_JUMPS = {0x40F6, 0x6E7B, 0x71D0, 0x7252, 0x9285, 0xDDDC, 0xDE24, 0xDE68, 0xE05E, 0xE12B,
            0x91D09, 0x9EDE0, 0xA466A, 0xCBB1E, 0xCC12E, 0xF0BE4, 0x12F048, 0x1A697A, 0x1CAF06, 0x1EC99F}


def test_no_code_jumps_into_a_hook(rom):
    found = set()
    for a, b in CODE[1:5] + CODE[6:7] + CALLS[:6]:  # the rest is data or was free
        bank = a & ~0xFFFF
        for i in range(bank, bank + 0xFFFC):
            rel, word = int.from_bytes(rom[i + 1:i + 2], "little", signed=True), int.from_bytes(rom[i + 1:i + 3], "little")
            target = (i + 2 + rel if rom[i] & 0x1F == 0x10 or rom[i] == 0x80 else bank | (i + 3 + word & 0xFFFF) if rom[i] == 0x82
                      else bank | word if rom[i] in (0x20, 0x4C) else 0)
            if a < target < b and not a <= i < b:
                found.add(i)
        for low in range(a + 1, b):
            for op in b"\x22\x5c":
                for top in 0xC00000, 0x800000, 0:  # HiROM: the same byte in banks C0+, 80+ and 00+
                    call = bytes([op]) + (top | low).to_bytes(3, "little")
                    at = rom.find(call)
                    while at >= 0:
                        found.add(at)
                        at = rom.find(call, at + 1)
    assert not [f"{i:06X}" for i in sorted(found - NO_JUMPS)]


def test_pointers_reach_the_typeset_records(en):
    limit = textgfx.limits()
    seen = {name: set() for name, *_ in textdump.TABLES}
    for id_, name, slots, _, text in textgfx.texts():
        table, count, width = insert.TABLES[name]
        ptrs = textdump.pointers(en, table, count, width)
        for i in slots:
            at = ptrs[i]
            if name == "battle":
                header, data = textgfx.record8(text, limit[name])
                assert en[at:at + 4] == header, id_
                at = int.from_bytes(en[at + 4:at + 7], "little") & 0x3FFFFF
            else:
                data = textgfx.record16(name, text, limit[name])
            assert en[at:at + len(data)] == data and at >> 16 == at + len(data) - 1 >> 16, id_
            seen[name].add(i)
    assert all(seen[name] == set(range(count)) for name, (_, count, _) in insert.TABLES.items())


def test_no_japanese_string_is_left(rom, en):
    raws = [raw for rows in repack.unpack_texts(rom).values() for _, raw in rows]
    assert len(raws) == 82 and all(raw in rom for raw in raws)
    assert not [raw.hex() for raw in raws if raw in en]


def test_16x16_record_draws_the_lines():
    text = "Rina: Shut up!!|Don't order me around!!"
    rec = textgfx.record16("cutscene", text, 232)
    words = [rec[i:i + 2] for i in range(0, len(rec), 2)]
    end = words.index(b"\xff\xff")
    cols = words.index(b"\xfe\xff")
    size = int.from_bytes(words[end + 1], "little")
    data = rec[2 * end + 4:]
    assert size == len(data) and size % 0x200 == 0
    got = {(x + y // 16 * 128, y % 16) for x, y in ink(data, 16)}  # 16 columns per block: back to one long line
    hang = bdf.advance("Rina: ", "helvR12")
    line1, line2 = text.split("|")
    want = {(16 + x, 12 + y) for x, y in bdf.pixels(line1, "helvR12")}
    want |= {(cols * 8 + 16 + hang + x, 12 + y) for x, y in bdf.pixels(line2, "helvR12")}
    assert got == want
    assert max(x for x, _ in got) < 8 * (end - 1)  # every column with ink is typed out


def test_8x8_record_draws_the_lines():
    head, data = textgfx.record8("<F3><F1>Rina: If you want a fight|you've got one!", 200)
    assert len(data) == 5 * 26 * 16 and head[0] == 1
    one, both = ink(data[:3 * 416], 26), ink(data[3 * 416:], 26)
    first = {(4 + x, 9 + y) for x, y in bdf.pixels("Rina: If you want a fight", "helvR10")}
    assert one == first
    second = {(x, y + 8) for x, y in both} - first
    assert second == {(4 + bdf.advance("Rina: ", "helvR10") + x, 20 + y) for x, y in bdf.pixels("you've got one!", "helvR10")}
    assert head[2] * 8 <= min(x for x, _ in second) and max(x for x, _ in second) < head[3] * 8
    assert max(x for x, _ in first) < head[1] * 8 <= 208
    assert textgfx.record8("<F2><F0>Hondo: Really.", 200)[0][2:] == b"\0\0"


def test_text_that_does_not_fit_stops_the_build():
    for name, text in [("cutscene", "W" * 40), ("cutscene", "a|b|c"), ("battle", "Yanagisawa: a|" + "m" * 25), ("edit", "Near Strong Punches"),
                       ("card", "Natsuki VS Yanagisawa-senpai"), ("cutscene", "なつき")]:
        with pytest.raises(ValueError):
            textgfx.record8(text, 200) if name == "battle" else textgfx.record16(name, text, textgfx.limits()[name])
    with pytest.raises(ValueError):
        textgfx.texts({"cutscene_29": "Hondo: Not looking.|Not looking."})
