"""build.py: check the dump, then write build/natsuki_crisis_battle_en.sfc.

Text comes from script/ (tools/extract.py); a string without English keeps its Japanese. No LZSS block is edited yet; a block nobody edits keeps the dump's bytes,
which tools/lz.py would reproduce anyway (tests/test_identity.py packs all of them).
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "tools"))
import check_rom  # noqa: E402
import extract  # noqa: E402
import repack  # noqa: E402

ROM = ROOT / "rom" / "Natsuki Crisis Battle (Japan).sfc"
OUT = ROOT / "build" / "natsuki_crisis_battle_en.sfc"


def build(field="en"):
    """The ROM with the text of `field` in script/*.json; "jp" gives the original ROM back."""
    check_rom.check()
    rom = ROM.read_bytes()
    return repack.repack(rom, extract.load(field), repack.text_ranges(rom), blocks={})


if __name__ == "__main__":
    OUT.parent.mkdir(exist_ok=True)
    OUT.unlink(missing_ok=True)  # a failed build must not leave a stale ROM
    OUT.write_bytes(build())
    print(f"wrote {OUT.relative_to(ROOT)}")
