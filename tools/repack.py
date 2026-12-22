"""Take the ROM's strings and LZSS blocks apart and put them back (tests/test_identity.py: no edits = same bytes).

texts:  {table: [([string ids], raw bytes), ...]} in ROM order; ids that share a pointer share an entry
blocks: {file offset: (packed size in the original, data in VRAM order)}
"""
import lz
import textdump

UNLISTED = [0x17657D]  # a tilemap lz.blocks() does not find: docs/re/compression.md


def unpack_texts(rom):
    texts = {}
    for name, dec, ptrs in textdump.tables(rom):
        texts[name] = [([i for i, q in enumerate(ptrs) if q == p], rom[p:dec(rom, p)[1]]) for p in sorted(set(ptrs))]
    return texts


def unpack_blocks(rom):
    blocks = {}
    for at in [*lz.blocks(rom), *UNLISTED]:
        data, end = lz.decompress(rom, at)
        blocks[at] = end - at, lz.interleave(data)
    return blocks


def text_ranges(rom):
    """{table: (start, end)} of the string bytes."""
    return {name: (min(ptrs), dec(rom, max(ptrs))[1]) for name, dec, ptrs in textdump.tables(rom)}


def repack(rom, texts, ranges, blocks):
    """Copy of rom with the strings laid out from each range's start, their pointers rewritten, and the blocks packed in place."""
    out = bytearray(rom)
    for name, _, table, _, width in textdump.TABLES:
        at, end = ranges[name]
        for ids, raw in texts[name]:
            if at + len(raw) > end:
                raise ValueError(f"{name} {ids}: strings end past {end:06X}")
            out[at:at + len(raw)] = raw
            for i in ids:
                out[table + i * width:table + (i + 1) * width] = (0xC00000 | at).to_bytes(3, "little")[:width]
            at += len(raw)
    for at, (room, data) in blocks.items():
        packed = lz.compress(lz.deinterleave(data))
        if len(packed) > room:
            raise ValueError(f"block {at:06X}: {len(packed)} bytes packed, room for {room}")
        out[at:at + len(packed)] = packed
    return bytes(out)
