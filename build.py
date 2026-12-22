"""build.py: check the dump, then write build/natsuki_crisis_battle_en.sfc.

Unpacks the string tables and packs them again. No LZSS block is edited yet; a block nobody edits keeps the dump's bytes,
which tools/lz.py would reproduce anyway (tests/test_identity.py packs all of them).
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "tools"))
import check_rom  # noqa: E402
import repack  # noqa: E402

ROM = ROOT / "rom" / "Natsuki Crisis Battle (Japan).sfc"
OUT = ROOT / "build" / "natsuki_crisis_battle_en.sfc"


def build():
    check_rom.check()
    rom = ROM.read_bytes()
    return repack.repack(rom, repack.unpack_texts(rom), repack.text_ranges(rom), blocks={})


if __name__ == "__main__":
    OUT.parent.mkdir(exist_ok=True)
    OUT.unlink(missing_ok=True)  # a failed build must not leave a stale ROM
    OUT.write_bytes(build())
    print(f"wrote {OUT.relative_to(ROOT)}")
