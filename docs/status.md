# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 8. QA in the emulator: not started. Last build: full English build, smoke ok (2026-12-23).
- **Done:** Phase 0 (setup). Phase 1 (recon): `docs/re/README.md` indexes the notes. No earlier translation found.
  Phase 2 (debug tool): `tools/debug/warp.lua` reaches 124 scenes from a cold boot (`tools/debug/scenes.tsv`), states and proof shots
  in `work/states/`. Commands are in `AGENTS.md`.
  Phase 3 (identity): `tools/repack.py`, `tests/test_identity.py`; `lz.compress()` is the original packer.
  Phase 4 (extract): `script/*.json` holds the 82 unique strings (`jp`, `en`, scene, speaker); `build("jp")` = the original ROM.
  Phase 5 (engine): no font in the game any more. `tools/textgfx.py` typesets each string at build time, `tools/insert.py` puts the tiles in
  free space, `asm/text.asm` copies and reveals them (`docs/re/text.md` §English engine).
  Phase 6 (translate): all 82 strings in English, glossary and `docs/synopsis.md` written, story pass ok in all 4 chapters. Lettering drawn as
  tiles is redrawn, G3-G14 (`docs/re/graphics.md` has the wording per row): `tools/letters.py` + `asm/letters.asm` (fight calls),
  `tools/gfx.py` (packed blocks). The logo and its wallpaper (G1, G2) stay Japanese under D5: there is no official English logo.
  Phase 7 (insert, fit, check): `tools/check.py --full` is every check in one command (13-25 min, most of it waiting for shared emulator slots).
  `docs/polish.md` is ruled and the text is final. The build writes a valid header checksum. Tests: no code jumps into a hook, no write outside the allowed ranges.
- **Tools added:** `tools/batches.py` (lint, check, `fix FILE` for corrections), `tools/story_review.py` (re-reviews the chapters whose text changed;
  run it after every script edit), `tools/shots.py SCENE.. [--jp] [--dump]` (proof shots), `tools/debug/ppumap.py` (which tile sits where).
- **Next:** Phase 8: visual-QA manifest and verdicts over the proof shots in `work/states/` (fresh, from this build) and `work/qa/view/`, `textcover.py`,
  stress saves do not apply (no SRAM). The controller has looked at the round, result, HYAKU, notice, continue, game over, Kocho and CHARGE shots: all
  English and in place; the banner (cutscene 3) was last seen in phase 6. `win_11` says "YANAGISAWA WINS" over the HUD name "Disciple": the original's own table
  (`$C0:DE5B`) does that, not a bug.
- **Timing:** scenes that move on with their animation cut long text off (`docs/re/modes.md`). Two full lines are safe everywhere but in
  `cutscene_28`, `29`, `31`, `32`, `34`: one line, the build refuses two. `tools/viewer.py` can't see this (it shows all strings in one scene); `tools/texttime.py` does. A line can also be too short: `cutscene_33` has two lines on purpose.
- **Open bugs:** none.
- **Not verified:** keyboard input in the Mesen window (unattended run on a desktop in use, and the test needs focus;
  scripted input works). Dump hash not compared with a No-Intro listing. Battle conversation ops: lengths known, meanings guessed.
  The two leftover debug menus (modes 0 and 2) have no scene: players can't reach them (`tools/debug/poke.lua` can).
- **Waiting on the user:** the title logo stays Japanese (above). Say so if you want a drawn English logo instead.
