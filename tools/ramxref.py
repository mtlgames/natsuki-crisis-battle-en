"""List code that touches WRAM addresses in absolute addressing (byte search, so expect a few false hits in data).

    python tools/ramxref.py 08D4 1214 [--ops STA,STX,STZ]     op, CPU address, the 6 bytes before it (immediate loads show there)
"""
import argparse
from pathlib import Path

ROM = Path(__file__).resolve().parent.parent / "rom" / "Natsuki Crisis Battle (Japan).sfc"
OPS = {"STA": 0x8D, "STX": 0x8E, "STY": 0x8C, "STZ": 0x9C, "LDA": 0xAD, "LDX": 0xAE, "LDY": 0xAC, "INC": 0xEE, "DEC": 0xCE,
       "CMP": 0xCD, "BIT": 0x2C, "STA,x": 0x9D, "LDA,x": 0xBD, "STZ,x": 0x9E, "ADC": 0x6D, "CPX": 0xEC, "TSB": 0x0C, "TRB": 0x1C}
CODE = [(0x000000, 0x060000), (0x1F5000, 0x1F6000)]  # banks C0-C5 and the debug menu


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("addr", nargs="+")
    ap.add_argument("--ops", default=",".join(k for k in OPS if ",x" not in k))
    a = ap.parse_args()
    rom = ROM.read_bytes()
    for addr in a.addr:
        for op in a.ops.split(","):
            pat = bytes([OPS[op]]) + int(addr, 16).to_bytes(2, "little")
            for lo, hi in CODE:
                i = rom.find(pat, lo, hi)
                while i >= 0:
                    print(f"{addr} {op:5} ${0xC0 + (i >> 16):02X}:{i & 0xFFFF:04X}  {rom[i - 6:i].hex(' ')}")
                    i = rom.find(pat, i + 1, hi)


if __name__ == "__main__":
    main()
