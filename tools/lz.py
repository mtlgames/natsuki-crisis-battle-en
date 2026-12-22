"""Natsuki Crisis Battle LZSS codec (routine $C0:0F7C, tile interleave $C0:1007). See docs/re/compression.md.

Block: u16 unpacked size, then groups of one flag byte (LSB first) + 8 items. Flag 1 = literal byte;
flag 0 = u16 w: length (w & 15) + 3, distance w >> 4; bytes before the start of the output read as zero.
The unpacked data keeps each 16-byte 2bpp tile as 8 plane-0 bytes then 8 plane-1 bytes; interleave() gives VRAM order.

    python -X utf8 tools/lz.py list            every block the code loads: offset, packed size, unpacked size
    python -X utf8 tools/lz.py unpack DIR      write each block, interleaved, to DIR/<offset>.bin
    python -X utf8 tools/lz.py test            recompress every block; fails unless the bytes are identical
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
    """The original packer, byte for byte: Haruhiko Okumura's LZSS.C (1989, free to use and modify).

    Its binary search tree decides which of several equal matches wins, so keep the insert/delete order as it is.
    """
    N, F = 4096, 18
    buf = bytearray(N - F) + data
    end = len(buf)
    for i in range(F):  # the ring buffer still holds the bytes from N earlier past the end of the data
        buf.append(buf[end + i - N] if end + i >= N else 0)
    NIL = len(buf)
    left, right, up = [NIL] * (NIL + 1), [NIL] * (NIL + 257), [NIL] * (NIL + 1)  # right[NIL + 1 + c] = root for byte c

    def replace(old, new):
        up[new] = up[old]
        if right[up[old]] == old:
            right[up[old]] = new
        else:
            left[up[old]] = new
        up[old] = NIL

    def insert(r):
        """Add position r; return (match length, match position)."""
        key = buf[r:r + F]
        p, side = NIL + 1 + key[0], right
        best = at = 0
        while side[p] != NIL:
            p = side[p]
            other = buf[p:p + F]
            if other == key:  # full match: the newer position takes the old one's place
                left[r], right[r] = left[p], right[p]
                up[left[p]] = up[right[p]] = r
                replace(p, r)
                return F, p
            i = 1
            while key[i] == other[i]:
                i += 1
            side = right if key[i] > other[i] else left
            if i > best:
                best, at = i, p
        side[p], up[r] = r, p
        return best, at

    def delete(p):
        if up[p] == NIL:
            return
        if right[p] == NIL:
            q = left[p]
        elif left[p] == NIL:
            q = right[p]
        else:
            q = left[p]
            if right[q] != NIL:
                while right[q] != NIL:
                    q = right[q]
                right[up[q]] = left[q]
                up[left[q]] = up[q]
                left[q] = left[p]
                up[left[p]] = q
            right[q] = right[p]
            up[right[p]] = q
        replace(p, q)

    out = bytearray(len(data).to_bytes(2, "little"))
    r = N - F
    for i in range(1, F + 1):
        insert(r - i)
    size, at = insert(r)
    while r < end:
        flags, items = 0, bytearray()
        for bit in range(8):
            if r >= end:
                break
            size = min(size, end - r)
            if size >= 3:
                items += (r - at << 4 | (size - 3)).to_bytes(2, "little")
            else:
                size = 1
                flags |= 1 << bit
                items.append(buf[r])
            for _ in range(size):
                delete(r - (N - F))
                r += 1
                if r < end:
                    size, at = insert(r)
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
            same = compress(deinterleave(interleave(data))) == rom[at:end]
            bad += not same
            print(f"{at:06X} {end - at:5d} {'identical' if same else 'DIFFERS'}")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
