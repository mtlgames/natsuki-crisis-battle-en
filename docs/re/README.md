# Reverse-engineering notes

One file per subsystem (text engine, pointers, compression, font, graphics). Mark every finding with how far it is
proven, so a later session doesn't build on a guess:

- **verified** - and how: a decoded known string, a corrupt-and-boot test, a breakpoint hit on the drawing path, a
  passing roundtrip test. Name the test or savestate.
- **guess** - and why it seems likely (byte pattern, another game, an earlier patch's notes). Promote it to verified
  before code depends on it.

Addresses are for the dump in `rom.sha1` unless a note says otherwise.

| File | Covers | State |
|---|---|---|
| [text.md](text.md) | both text engines, encodings, control codes, pointer tables, ranges, free space | verified; battle script op lengths known, meanings guessed; the free space in use is trap-tested |
| [compression.md](compression.md) | LZSS codec, block list | verified |
| [modes.md](modes.md) | game modes, cutscene ids, leftover debug menus | verified; a few ids guessed (marked) |
| [graphics.md](graphics.md) | every Japanese element drawn as tiles, with its source | sources verified; sprite layouts G3-G6 not decoded |

**Header:** HiROM + FastROM (`$FFD5` = `31`), title `NATSUKI CRISIS BATTLE`, 2,621,440 bytes, no SRAM.

**Prior work (searched 2026-12-22):** no fan translation or ROM patch found in any language. Useful for names and moves:
https://rq87.flyingomelette.com/RQ/NCB/info.html (English fan page: characters, moves; not a patch).
