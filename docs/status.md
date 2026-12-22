# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 2. Debug tool: not started. Last build: phase-0 unmodified copy of the dump (2026-12-22).
- **Done:** Phase 0 (setup). Phase 1 (recon): `docs/re/README.md` indexes the notes. The script is small: 35 cutscene messages,
  22 battle lines, 10 cards, 19 edit labels, all raw (uncompressed); the staff roll is already in Latin letters. Two text engines
  (16x16 and 8x8). LZSS codec for graphics in `tools/lz.py`. 13 groups of Japanese drawn as tiles (G1-G13 in `docs/re/graphics.md`).
  No earlier translation found.
- **Next:** Phase 2: write `tools/debug/warp.lua` and `tools/debug/scenes.tsv`. Start from `tools/debug/poke.lua`, which already warps
  from the title by writing the mode to `$08D4` (cutscene id in `$1214`): `docs/re/modes.md` lists all 15 modes and 26 cutscene ids.
  Modes 0 and 2 are the game's own debug menus and still run.
- **Open bugs:** none.
- **Not verified:** keyboard input in the Mesen window (unattended run on a desktop in use, and the test needs focus;
  scripted input works). Dump hash not compared with a No-Intro listing. Free space not trap-tested. Battle conversation script
  ops and sprite lettering layouts (G3-G6) not decoded; phases 4-7 need them. G6 (HYAKU win count) and G13 not seen on screen.
- **Waiting on the user:** nothing.
