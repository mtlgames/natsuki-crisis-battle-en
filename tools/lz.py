"""Natsuki Crisis Battle LZSS codec (routine $C0:0F7C, tile interleave $C0:1007). See docs/re/compression.md.

Block: u16 unpacked size, then groups of one flag byte (LSB first) + 8 items. Flag 1 = literal byte;
flag 0 = u16 w: length (w & 15) + 3, distance w >> 4; bytes before the start of the output read as zero.
The unpacked data keeps each 16-byte 2bpp tile as 8 plane-0 bytes then 8 plane-1 bytes; interleave() gives VRAM order.

    python -X utf8 tools/lz.py list            every block the code loads: offset, packed size, unpacked size
    python -X utf8 tools/lz.py unpack DIR      write each block, interleaved, to DIR/<offset>.bin
    python -X utf8 tools/lz.py test            decompress/compress roundtrip on every block
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ROM = ROOT / "rom" / "Natsuki Crisis Battle (Japan).sfc"


def decompress(src, pos=0):
    """Return (data, end offset). Raises ValueError on a stream the game's routine would not read cleanly."""
    size = src[pos] | src[pos + 1] << 8
    pos += 2
    out = bytearray()
    while len(out) < size:
        flags = src[pos]
        pos += 1
        for _ in range(8):
            if flags & 1:
                out.append(src[pos])
                pos += 1
            else:
                w = src[pos] | src[pos + 1] << 8
                pos += 2
                n, start = (w & 15) + 3, len(out) - (w >> 4)
                if w >> 4 == 0:
                    raise ValueError("distance 0")
                for i in range(n):
                    out.append(out[start + i] if start + i >= 0 else 0)
            flags >>= 1
            if len(out) >= size:
                break
    if len(out) != size:
        raise ValueError(f"overrun: {len(out)} > {size}")
    return bytes(out), pos


def compress(data):
    """Greedy LZSS: longest match, nearest on ties, window 4095, never reading before the start."""
    out = bytearray(len(data).to_bytes(2, "little"))
    pos, n = 0, len(data)
    while pos < n:
        flags, items = 0, bytearray()
        for bit in range(8):
            if pos >= n:
                break
            best, dist = 0, 0
            lo = max(0, pos - 4095)
            while best < min(18, n - pos):
                want = best + 1 if best >= 2 else 3
                if want > n - pos:
                    break
                at = data.rfind(data[pos:pos + want], lo, pos + want - 1)
                if at < 0:
                    break
                k = want
                while k < min(18, n - pos) and data[at + k] == data[pos + k]:
                    k += 1
                best, dist = k, pos - at
            if best >= 3:
                items += (dist << 4 | (best - 3)).to_bytes(2, "little")
                pos += best
            else:
                flags |= 1 << bit
                items.append(data[pos])
                pos += 1
        out.append(flags)
        out += items
    return bytes(out)


def interleave(data):
    out = bytearray(data)
    for t in range(0, len(data) - 15, 16):
        out[t:t + 16:2], out[t + 1:t + 17:2] = data[t:t + 8], data[t + 8:t + 16]
    return bytes(out)


def deinterleave(data):
    out = bytearray(data)
    for t in range(0, len(data) - 15, 16):
        out[t:t + 8], out[t + 8:t + 16] = data[t:t + 16:2], data[t + 1:t + 17:2]
    return bytes(out)


def blocks(rom):
    """{file offset: [file offset of each LDX #lo/STX $69/LDA #bank/STA $6B loader]}."""
    found = {}
    for m in re.finditer(rb"\xa2(..)\x86\x69\xa9(.)\x85\x6b", rom, re.S):
        at = (m[2][0] & 0x3F) << 16 | m[1][0] | m[1][1] << 8
        found.setdefault(at, []).append(m.start())
    return dict(sorted(found.items()))


def main():
    cmd = sys.argv[1] if len(sys.argv) > 1 else "list"
    rom = ROM.read_bytes()
    bad = 0
    for at, sites in blocks(rom).items():
        try:
            data, end = decompress(rom, at)
        except (ValueError, IndexError) as e:
            print(f"{at:06X} BAD {e} sites {[hex(s) for s in sites]}")
            bad += 1
            continue
        if cmd == "list":
            print(f"{at:06X}-{end:06X} packed {end - at:5d} unpacked {len(data):5d} sites {len(sites)}")
        elif cmd == "unpack":
            out = Path(sys.argv[2])
            out.mkdir(parents=True, exist_ok=True)
            (out / f"{at:06X}.bin").write_bytes(interleave(data))
        elif cmd == "test":
            packed = compress(data)
            assert decompress(packed)[0] == data, f"{at:06X}: roundtrip differs"
            assert deinterleave(interleave(data)) == data
            print(f"{at:06X} {end - at:5d} -> {len(packed):5d} {'identical' if packed == rom[at:end] else 'differs'}")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
