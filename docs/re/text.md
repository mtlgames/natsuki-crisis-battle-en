# Text

All text is raw (uncompressed), in two encodings, each with its own font and draw routine. `python -X utf8 tools/textdump.py`
decodes every table below; `tests/test_recon.py` holds the anchors. Offsets are file offsets (HiROM: `$C2:5DB2` = `025DB2`).

## Tables - verified (decoded, then read back on screen by warping to all 26 scenes and the first battle)

| Table | Pointers | Count | Strings | Encoding | Shown |
|---|---|---|---|---|---|
| cutscene | `025DB2`, 24-bit | 35 (34 unique, 20 = 22) | `02B557-02BB45` | 16x16 | under the story and ending pictures (mode 8) |
| card | `026385`, 24-bit | 10 (7 unique) | `0263A3-02644B` | 16x16 | "なつき VS 本堂" card, index = `$1214` + 1 (`$C2:6230`) |
| edit | `0339B4`, 24-bit | 71 (19 unique) | `033A89-033B6D` | 16x16 | EDIT mode move labels, 6 cells each, 5 on screen (近パンチ弱) |
| battle | `0319D5`, 16-bit in bank `$C3` | 22 | `031C5D-031EE0` | 8x8 | speech boxes before a story fight |
| credits | `031B1F`, 16-bit in bank `$C3` | 74 | `032387-032798` | A = `01`, space `00`, `2A` rule | staff roll: **already in Latin letters**, nothing to translate |

No gaps inside any range. なつき and 本堂 occur nowhere else in the ROM in the 16x16 encoding, なつき nowhere else in the 8x8 one below
`040000`. Menus (title, option, password, VS, HYAKU select) are English in the original.

- `edit` is a two-level table: `$C3:399E` holds 11 16-bit pointers (one per character id `$125D`) into the pointer list at `$C3:39B4`;
  `$C3:31D2` holds each character's entry count. Which entries sit in which list: **guess** (same strings repeat per character).
- Each cutscene loads its own base into the table: `LDX #base / STX $1232 / LDA #$C2 / STA $1234` (20 sites, `026587`..`0295FD`).
  First string of each scene: `SCENE_BASE` in `tools/extract.py` (each site matched to the init routine it sits in; the speakers
  agree with the scene list in `modes.md`). The message index `$122C` counts from that base.
- `battle` lines are called from 10 conversation scripts, 16-bit pointers at `031A01`, data `031A15-031B00`; `$1580 & 15` picks one
  (`$C3:0C0D`). Op lengths - verified (all 10 scripts walk to their exact end and name lines 0-21 once each, in order:
  `extract.conversations`): `00 line`, `02`-`05`, `07`, `08` one argument, `06` three, `FF` none. Meanings are a **guess**: `00` shows a
  line, `FF` waits, `02 n` waits n frames, `03`/`04` set the pose of each speaker.

## Script files

`script/<table>.json`, written by `tools/extract.py` (fields in its docstring), one entry per unique string: 34 + 7 + 19 + 22 = 82.
`credits` is not extracted (already in Latin letters). `build.py` encodes `en`, or `jp` where `en` is empty.

**No other Japanese text** - scanned 2026-12-22: the raw ROM without these ranges and all 223 unpacked blocks (as stored and in VRAM
order), for 40 names and words in both encodings and as BG tilemaps, plus every run of known codes that ends in a terminator. The only
hits were counting tables and tile data. `tests/test_extract.py` keeps the part of the scan that has no false hits. Not covered: text
built by code from immediates; the marker build tour (phase 5) would show it. The hits at `02107B` and `021692` are English
("BATTLE", "COM LEVEL", "TIME"; "AN INTRUDER", "YOUR SELECTION").

## 16x16 engine - verified (disassembly + trace)

- u16 LE codes, `tbl/jp16.tbl`. `FFFF` ends, `FFFE` = next line. Read twice: `$C2:5BF9` copies each character's glyph, then
  `$C2:5D04` writes the tilemap one character per few frames.
- Code -> glyph offset table `$C2:5E1B` (u16, 0x140 entries). Font: 2bpp, 16x16, four tiles (second row at +0x100), unpacked to
  `$7F:4000` from blocks `164EAC` (codes 000-0FF) and `17C84B` (100-13F). `tools/fontsheet.py` renders it.
- Codes D8-DC, DE, E1, E6, E7, EC-EF, F1, F2, F4-F9, FB, FF, 113, 116, 11A, 11D, 125, 130-13F (but 132 = space) are blank cells: free.
- The glyphs a message uses are packed into a line buffer `$7F:A000` (0x800 bytes, two rows of 8 cells per 0x200) and DMAed to VRAM word `$6000`
  (`$124A`). The tilemap numbers them in order (`$1238`/`$123A`), so **every character on screen has its own cells**: that makes a
  VWF drawn into `$7F:A000` possible without touching the tilemap code much.
- Tilemap buffer `$7E:2DD5` + `$1246` (= `$0540`: row 21); a new line adds `$00C0` (24 px). A line is 15-16 cells = 240-256 px.

## 8x8 engine - verified (disassembly `$C3:0F57-1017`, VRAM dump)

- One byte per character = BG3 tile number, `tbl/jp8.tbl`. Font: block `17CE5B`, 2bpp, tiles at VRAM `$A000` (byte).
- Controls: `FF` end, `FE` go to row 7, `F0` start at row 6 (one-line box), `F1` start at row 5 (two-line box; `FE` then gives rows
  5 and 7), `F2` tail under the right speaker, `F3` tail under the left speaker. `01` = blank inside the box (typed without delay).
- Text goes to the BG3 map buffer `$7E:25D5` at `$15B9`, attribute `$20`, one character every 4 frames. Box inside: columns 3-28,
  **26 columns by 3 rows** (row 6 is empty in two-line boxes).
- The font already has A-Z (`9E`-`B7`) and 0-9 (`B8`-`C1`), not a-z. Tiles `CE`-`FF` are blank in the block; whether another
  loader writes there is not checked.

## English engine (`asm/text.asm`, `tools/textgfx.py`, `tools/insert.py`) - verified (`tools/viewer.py` compares every box with the typeset pixels)

82 fixed strings, no variables: `textgfx.py` typesets each one at build time (proportional, `fonts/helvR12.bdf` and `helvR10.bdf`) and
the game only copies tiles. Free space holds the records; the pointer tables point at them; the Japanese is wiped with FF.

| Hook | Was | Now |
|---|---|---|
| `$C2:5C3C` | glyph copy loop | `JML $C2DB00`: copy the record's tiles to `$7F:A000` |
| `$C2:5D38`, `5D48`, `5D52` | one step = 16 pixels | one step = one 8-pixel column |
| `$C2:5B9E` | 8 frames a step | 3 (why: `modes.md`, HYAKU endings) |
| `$C3:2E17`, `2E29` | EDIT label map, 2 rows of 10 columns (entries 7-8 of the map list at `$C3:2DF7`: 9 destinations, 9 sources, 9 sizes) | `$C3:3A89` (where the Japanese labels were), 12 columns |
| `$C3:0F64` | type the next 8x8 character | `JMP $C34B00`: queue the string's tiles for DMA once, then reveal one column every 4 frames |

- **16x16 record:** one word per column (0; `FFFE` = next line), `FFFF`, u16 tile bytes, tiles in VRAM order. The line buffer holds 64
  columns for both lines. Cards (22 columns) and EDIT labels (12) are drawn whole on the game's own map, so they have no column words.
- **8x8 record:** 7-byte header in bank `$C3` where the Japanese was (tail, end of line 1, start and end of line 2, 24-bit tile address)
  and 5 x 26 tiles, sent to BG3 tiles `02`-`83` (the kana; letters, digits and frame from `9E` up stay). Two lines at an 11-pixel pitch share the
  middle box row, so that row exists twice: with line 1 alone, then with both. `15B7` = 0 new, 1 line 1, 2 line 2; `15B9` = column.
- `F0`/`F1` in the script are ignored (the line count places the text); `F2`/`F3` still pick the tail.
- A second line hangs under the first word after `Speaker: `. Box widths: `docs/boxes.tsv`.

## Speaker names

Speakers are written into the string (`本堂「`, `かんどり「`), not added by code. The second line is indented with spaces to line up.

## Free space - runs of FF at bank ends

The ranges the build uses are trap-tested: nothing in the original ROM reads `220D44-22FFFF`, `263AA0-27FFFF`, `02DB00-02DBFF` or
`034B00-034BFF` in any of the 124 scenes (`warp.lua` option `TRAP`; it fires on the English build). The others are candidates only.

`034AB1-040000` 46 KB (bank `$C3`, same bank as battle text), `02DAC5-030000` 9.5 KB (bank `$C2`, same bank as cutscene text),
`01DF61-020000` 8 KB, `0864E1-090000` 39 KB, `0D7B20-0E0000` 34 KB, `130900-140000` 63 KB, `1FABFC-200000` 21 KB, `20415C-210000`
48 KB, `220D44-230000` 62 KB, `263AA0-280000` 116 KB. No expansion needed for a script this small.

Used by the build: text tiles from `263AA0` to the end, then from `220D44` (about 6 KB so far); code at `02DB00`, `034B00-034BDD`. Left for the
phase 6 graphics: about 55 KB at `2225A0` and the other ranges.
