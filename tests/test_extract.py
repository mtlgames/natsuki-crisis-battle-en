"""Phase 4: script/ holds every string of the original ROM, encodes back to its bytes, and no Japanese text sits outside it."""
import json
import re
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "tools")]
import extract  # noqa: E402
import lz  # noqa: E402
import repack  # noqa: E402
import textdump  # noqa: E402

pytestmark = pytest.mark.skipif(not lz.ROM.is_file(), reason="ROM absent")
NAMES = "なつき「 リナ「 ほんどう かんどり えんどう やなぎさわ つぐお ビガロー せんぱい 貴澄なつき なつき　VS 美我郎 パンチ キック".split(" ")  # not split(): it cuts at the full-width space


@pytest.fixture(scope="module")
def rom():
    return lz.ROM.read_bytes()


def rows(name):
    return json.loads((extract.SCRIPT / f"{name}.json").read_text(encoding="utf-8"))


def test_encode_decode_every_string(rom):
    for name, dec, ptrs in textdump.tables(rom):
        for p in ptrs:
            text, end = dec(rom, p)
            assert textdump.encode(text, textdump.ENC[dec]) == rom[p:end], f"{name} {p:06X}"


def test_codes_without_a_character_roundtrip():
    for dec, raw in (textdump.dec8, b"\x02\xd5\xf0\xfe\x01\xff"), (textdump.dec16, b"\x00\x00\xd8\x00\xfe\xff\x32\x01\xff\xff"):
        text, end = dec(raw, 0)
        assert re.search(r"<(D5|00D8)>", text) and end == len(raw)
        assert textdump.encode(text, textdump.ENC[dec]) == raw
    with pytest.raises(ValueError):
        textdump.encode("é", textdump.E8)


def test_script_matches_the_rom(rom):
    """Every field but the English is what a fresh extract gives, so every table slot is in script/ exactly once."""
    for name, dec, ptrs in textdump.tables(rom):
        got = [e | {"en": ""} for e in rows(name)]
        fresh = extract.entries(rom, name, dec, ptrs)
        assert [{k: e[k] for k in f} for e, f in zip(got, fresh)] == fresh and len(got) == len(fresh), name
        assert sorted(i for e in got for i in e["slots"]) == list(range(len(ptrs)))


def test_script_covers_the_text_ranges(rom):
    for name, (start, end) in repack.text_ranges(rom).items():
        assert b"".join(raw for _, raw in extract.load("jp")[name]) == rom[start:end], name


def test_no_text_outside_the_script(rom):
    """Names and common words, in both encodings, in the ROM without the script's ranges and in every unpacked block."""
    rest = bytearray(rom)
    for start, end in repack.text_ranges(rom).values():
        rest[start:end] = bytes(end - start)
    blocks = [lz.decompress(rom, at)[0] for at in [*lz.blocks(rom), *repack.UNLISTED]]
    places = [bytes(rest), *map(bytes, blocks), *(bytes(lz.interleave(b)) for b in blocks)]
    searched = found = 0
    for word in NAMES:
        for enc in textdump.E8, textdump.E16:
            if all(c in enc for c in word) and len(word) * enc["width"] >= 4:
                raw = b"".join(enc[c] for c in word)
                searched += 1
                found += raw in rom
                hits = [i for i, d in enumerate(places) if raw in d]
                assert not hits, f"{word}: place {hits} (0 = raw ROM, then the blocks)"
    assert searched >= len(NAMES) and found >= len(NAMES), "a word that is nowhere in the ROM tests nothing"
