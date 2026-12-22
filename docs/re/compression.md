# Compression - verified

Codec: `tools/lz.py` (`list`, `unpack DIR`, `test`). All 222 blocks named by a direct load decode with no overrun, and every one
packs back to its original bytes (`tests/test_identity.py`).

- Routine `$C0:0F7C`: source in `$69` (24-bit), output at `$7E:2DD5`, size kept in `$6C`. LZSS: u16 unpacked size, then a flag byte
  (LSB first) per 8 items; 1 = literal, 0 = u16 with length `(w & 15) + 3` and distance `w >> 4`. Bytes before the output start read
  as zero (code at `$C0:0FD0`, count kept in one byte: right only up to 129 bytes before the start). `lz.compress()` never goes further back
  than 18, like the original packer.
- Routine `$C0:1007` then turns each 16-byte tile from 8 plane-0 bytes + 8 plane-1 bytes into SNES order. It runs on **every** block,
  tilemaps included, so a tilemap must be deinterleaved before packing: use `lz.deinterleave()`.
- `$C0:08CA` = unpack to VRAM word `$00`; `$C0:0902` = unpack to the RAM address in `$00`.
- Buffer `$7E:2DD5`: largest block unpacks to 0x4800 or less; a bigger one has not been tried.

**Block list.** Blocks lie at `060000-0863xx`, `140000-17FFFF` and `200000-20415B`, back to back except for raw tiles in between.
The scan only finds `LDX #lo / STX $69 / LDA #bank / STA $6B`. Loads through tables also exist (`$69` is stored at `006A92`, `026854`,
`0300C5`, `03053A`, `0320E5-03212D`, and in the debug bank `$DF`), so the gaps were checked too: following each block's end to the next
start finds one unlisted block, `17657D-17674A` (0x800 bytes, a 32x32 tilemap, no lettering). Every other gap in these ranges starts with raw tiles, palettes or FF
padding, not a valid block.

**Identity - verified** (`tests/test_identity.py`). The original packer is Haruhiko Okumura's LZSS.C (1989): 4096-byte ring, 18-byte
lookahead, so a match is at most 4078 bytes back, zeros before the start. Its binary search tree picks between equal matches, so
`lz.compress()` keeps that tree and gives the original bytes for all 223 blocks. The build only repacks blocks it edits.
