# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 6. Translate: not started. Last build: marker build, smoke ok (2026-12-22).
- **Done:** Phase 0 (setup). Phase 1 (recon): `docs/re/README.md` indexes the notes. The script is small: 35 cutscene messages,
  22 battle lines, 10 cards, 19 edit labels, all raw (uncompressed); the staff roll is already in Latin letters. LZSS codec for graphics
  in `tools/lz.py`. 14 groups of Japanese drawn as tiles (G1-G14 in `docs/re/graphics.md`). No earlier translation found.
  Phase 2 (debug tool): `tools/debug/warp.lua` reaches 124 scenes from a cold boot (`tools/debug/scenes.tsv`), states and proof shots
  in `work/states/`. Commands are in `AGENTS.md`.
  Phase 3 (identity): `tools/repack.py`, `tests/test_identity.py`; `lz.compress()` is the original packer.
  Phase 4 (extract): `script/*.json` holds the 82 unique strings (`jp`, `en`, scene, speaker); `build("jp")` = the original ROM.
  Phase 5 (engine, marker build): no font in the game any more. `tools/textgfx.py` typesets each string at build time (Helvetica bitmaps,
  `docs/fonts.md`), `tools/insert.py` puts the tiles in free space, `asm/text.asm` copies and reveals them (`docs/re/text.md` §English engine).
  A string with an empty `en` shows `[id] The quick brown fox...`. `tools/viewer.py` compares all 138 string slots with the typeset pixels.
- **Next:** Phase 6: fill `en` in `script/*.json` (`|` breaks the line; keep `<F2>`/`<F3>` and the other codes of the Japanese; write the speaker as
  `Hondo: ...`, the second line then hangs under the text by itself). Limits in pixels: `docs/boxes.tsv`; `tools/textgfx.py` says which line is too
  wide. Characters: Latin-1 only (no curly quotes or long dash). Set up `tools/batches.py` for its check. Then redraw G1-G14 (all of them, D5); sprite layouts G3-G6 must be
  decoded first. About 55 KB of free space is left at `2225A0`, more ranges in `docs/re/text.md`.
- **Timing:** scenes that move on with their animation cut long text off (`docs/re/modes.md`). Two full lines are safe everywhere but in
  `cutscene_28`, `29`, `31`, `32`, `34`: one line, the build refuses two. `tools/viewer.py` can't see this (it shows all strings in one scene); `tools/texttime.py` does.
- **Open bugs:** none.
- **Not verified:** keyboard input in the Mesen window (unattended run on a desktop in use, and the test needs focus;
  scripted input works). Dump hash not compared with a No-Intro listing. Battle conversation ops: lengths known, meanings guessed.
  The two leftover debug menus (modes 0 and 2) have no scene: players can't reach them (`tools/debug/poke.lua` can).
- **Waiting on the user:** nothing.
