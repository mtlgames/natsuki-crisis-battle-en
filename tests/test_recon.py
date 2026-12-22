"""Recon facts (docs/re/): text tables decode to lines seen on screen, ranges have no gaps, every LZ block roundtrips."""
import re
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "tools")]
import lz  # noqa: E402
import textdump  # noqa: E402

pytestmark = pytest.mark.skipif(not lz.ROM.is_file(), reason="ROM absent")
RANGES = {"cutscene": (0x2B557, 0x2BB45), "card": (0x263A3, 0x2644B), "edit": (0x33A89, 0x33B6D), "battle": (0x31C5D, 0x31EE0)}


@pytest.fixture(scope="module")
def rom():
    return lz.ROM.read_bytes()


def test_tables_decode_without_gaps(rom):
    for name, dec, ptrs in textdump.tables(rom):
        at, end = RANGES[name]
        for p in sorted(set(ptrs)):
            assert p == at, f"{name}: gap before {p:06X}"
            text, at = dec(rom, p)
            assert not re.search(r"<(?!F[0-3]>)[0-9A-F]+>", text), f"{name} {p:06X}: unknown code in {text}"
        assert at == end


def test_lines_seen_on_screen(rom):
    lines = {n: [d(rom, p)[0] for p in ptrs] for n, d, ptrs in textdump.tables(rom)}
    assert lines["cutscene"][1] == "　本堂「貴澄なつき…必ず|　　　　　　落としてやる！」"
    assert lines["cutscene"][30] == "　柳澤「これが空手だぞ…貴澄」"
    assert lines["battle"][2] == "<F2><F0>ほんどう「ほんきさ」"
    assert lines["card"][0].startswith("なつき　VS　本堂")


def test_lz_roundtrip(rom):
    found = lz.blocks(rom)
    assert len(found) == 222
    for at in found:
        data, _ = lz.decompress(rom, at)
        assert lz.decompress(lz.compress(data))[0] == data, f"{at:06X}"
        assert lz.deinterleave(lz.interleave(data)) == data


def test_graphics_survey_complete():
    rows = re.findall(r"^\| G\d+ \|.*$", (ROOT / "docs/re/graphics.md").read_text(encoding="utf-8"), re.M)
    assert len(rows) >= 13
    assert all(len(r.split("|")) == 9 and re.search(r"`[0-9A-F]{6}`", r) for r in rows)
