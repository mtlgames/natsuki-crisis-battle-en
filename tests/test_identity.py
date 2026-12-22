"""Phase 3: unpack and repack with no edits gives the original ROM, byte for byte."""
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "tools")]
import build  # noqa: E402
import repack  # noqa: E402
import textdump  # noqa: E402

pytestmark = pytest.mark.skipif(not build.ROM.is_file(), reason="ROM absent")


def test_identity():
    rom = build.ROM.read_bytes()
    texts, ranges, blocks = repack.unpack_texts(rom), repack.text_ranges(rom), repack.unpack_blocks(rom)
    assert len(blocks) == 223
    # Wipe everything the repack owns first, so a byte it fails to write cannot pass as the original's.
    blank = bytearray(rom)
    owned = [*ranges.values(), *((at, at + size) for at, (size, _) in blocks.items())]
    owned += [(at, at + n * width) for _, _, at, n, width in textdump.TABLES]
    for start, end in owned:
        blank[start:end] = bytes(b ^ 0xFF for b in rom[start:end])
    out = repack.repack(blank, texts, ranges, blocks)
    diff = [i for i in range(len(rom)) if out[i] != rom[i]] if out != rom else []
    assert len(out) == len(rom) and not diff, f"{len(diff)} bytes differ, first at {diff[0]:06X}"


def test_build_is_identical():
    assert build.build("jp") == build.ROM.read_bytes()


def test_repack_refuses_overflow():
    rom = build.ROM.read_bytes()
    texts, ranges = repack.unpack_texts(rom), repack.text_ranges(rom)
    ids, raw = texts["battle"][-1]
    texts["battle"][-1] = ids, b"\x00" + raw
    with pytest.raises(ValueError):
        repack.repack(rom, texts, ranges, {})
    at = 0x150000
    with pytest.raises(ValueError):
        repack.repack(rom, repack.unpack_texts(rom), ranges, {at: (10, repack.unpack_blocks(rom)[at][1])})
