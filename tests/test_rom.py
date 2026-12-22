import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "tools")]
import build  # noqa: E402
import check_rom  # noqa: E402

pytestmark = pytest.mark.skipif(not build.ROM.is_file(), reason="ROM absent")


def test_rom_matches_sha1():
    check_rom.check()


def test_header_is_hirom():
    rom = build.ROM.read_bytes()
    assert rom[0xFFC0:0xFFD5] == b"NATSUKI CRISIS BATTLE"
    assert rom[0xFFD5] == 0x31  # HiROM + FastROM
