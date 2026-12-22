"""build.py: check the dump, then write build/natsuki_crisis_battle_en.sfc.

    python -X utf8 build.py [--out ROM] [--qa ID=TEXT]...     --qa: put a test line in one string (| breaks the line)

Text comes from script/ (tools/extract.py); a string without English shows its id and filler (tools/textgfx.py).
Lettering drawn as tiles comes from tools/letters.py and tools/gfx.py; an LZSS block nobody edits keeps the dump's bytes, which tools/lz.py would reproduce anyway (tests/test_identity.py packs all).
"""
import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "tools"))
import check_rom  # noqa: E402
import extract  # noqa: E402
import gfx  # noqa: E402
import insert  # noqa: E402
import letters  # noqa: E402
import repack  # noqa: E402
import textgfx  # noqa: E402

ROM = ROOT / "rom" / "Natsuki Crisis Battle (Japan).sfc"
OUT = ROOT / "build" / "natsuki_crisis_battle_en.sfc"


def build(field="en", override=None):
    """The English ROM; "jp" encodes the Japanese of script/*.json for the original engine and gives the original ROM back."""
    check_rom.check()
    rom = ROM.read_bytes()
    if field == "jp":
        return repack.repack(rom, extract.load(field), repack.text_ranges(rom), blocks={})
    out = bytearray(rom)
    store = insert.storage(rom, out)
    insert.text(rom, out, store, override)
    gfx.apply(rom, out, store)
    defines = letters.apply(rom, out, store) | {"hud_right": gfx.HUD_RIGHT}
    return checksum(insert.assemble(insert.assemble(out, "text.asm", {}), "letters.asm", defines))


def checksum(rom):
    """rom with a valid header checksum. 20 Mbit = 16 + 4: the last 4 Mbit count four times (mirrored)."""
    rom = bytearray(rom)
    assert len(rom) == 0x280000
    rom[0xFFDC:0xFFE0] = b"\xff\xff\0\0"
    total = sum(rom[:0x200000]) + 4 * sum(rom[0x200000:]) & 0xFFFF
    rom[0xFFDC:0xFFE0] = (total ^ 0xFFFF).to_bytes(2, "little") + total.to_bytes(2, "little")
    return bytes(rom)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", type=Path, default=OUT)
    ap.add_argument("--qa", action="append", default=[], metavar="ID=TEXT")
    a = ap.parse_args()
    a.out.parent.mkdir(parents=True, exist_ok=True)
    a.out.unlink(missing_ok=True)  # a failed build must not leave a stale ROM
    rom = build(override=dict(q.split("=", 1) for q in a.qa))
    if a.out == OUT:  # what the QA gates read: textcover.py and qa_gate.py scope
        (OUT.parent / "strings.tsv").write_text("".join(f"{i}\t{at:X}\n" for i, at in insert.addresses(rom).items()), encoding="utf-8", newline="\n")
        rows = [("id", "group", "jp", "en"), *((i, name, jp, text) for i, name, _, jp, text in textgfx.texts())]
        (OUT.parent / "text.tsv").write_text("".join("\t".join(r) + "\n" for r in rows), encoding="utf-8", newline="\n")
    a.out.write_bytes(rom)
    print(f"wrote {a.out}")


if __name__ == "__main__":
    main()
