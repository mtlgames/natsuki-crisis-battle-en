"""build.py: check the dump, then write build/natsuki_crisis_battle_en.sfc.

Phase 0: an unmodified copy. Phase 3 puts the unpack/repack step here.
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "tools"))
import check_rom  # noqa: E402

ROM = ROOT / "rom" / "Natsuki Crisis Battle (Japan).sfc"
OUT = ROOT / "build" / "natsuki_crisis_battle_en.sfc"


def build():
    check_rom.check()
    return ROM.read_bytes()


if __name__ == "__main__":
    OUT.parent.mkdir(exist_ok=True)
    OUT.unlink(missing_ok=True)  # a failed build must not leave a stale ROM
    OUT.write_bytes(build())
    print(f"wrote {OUT.relative_to(ROOT)}")
