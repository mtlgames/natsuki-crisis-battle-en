# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 9. Release: passed 2026-12-23. v1.0 published 2026-12-24 (GitHub release `v1.0`, build `8be4d46e`).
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
  Phase 8 (QA): `tools/tour.py` shoots every scene, line, label and long sequence on both ROMs, `tools/qa.py` is the gate (smoke, 82/82 strings shown in their
  scenes, centring, 246 sheets reviewed EN beside JP in two passes). Fixed from the review: result calls and HYAKU count moved above the fighters (D9), CHARGE UP sign,
  2P names flush right, GAAME OVAAR, HURRY bubble, DRAW / BEGIN / READY and the notice centred. Looked into and not bugs: scene 2 lightning, the HYAKU password
  (random salt), cutscene 3 ending sooner (`work/qa/verdicts/recheck_1.tsv`, reasons in `docs/visual-qa-brief.md`).
- **Tools added:** `tools/batches.py` (lint, check, `fix FILE` for corrections), `tools/story_review.py` (re-reviews the chapters whose text changed;
  run it after every script edit), `tools/shots.py SCENE.. [--jp] [--dump]` (proof shots), `tools/debug/ppumap.py` (which tile sits where).
  Phase 9 (release): `tools/release.py` runs every gate, makes the BPS, re-applies it and zips it with `docs/README.release.txt`. Agents played every story clash
  incl. 4EX, all three story endings, HYAKU to 100 wins, passwords, losing, VS, EDIT and the demo loop on `efee45d1` (`docs/bugs.md`, every line fixed or ruled).
  After it only three lines changed (`cutscene_00`, `battle_08`, `battle_13`): re-toured, reviewed, timed, not played through again. Story branches: `docs/re/modes.md`.
- **Next:** bug reports (GitHub issues). The user's own QA session (2026-12-24, `humanqa.py serve`; about 90 s of play logged) filed no reports. After a change run the QA round in
  `AGENTS.md` (unchanged pixels keep their verdicts), then `tools/release.py`; a new release only when the user asks. Not played by an agent: a 2P match, a close fight without cheats, the HYAKU endings other than
  Endo's (all toured as scenes). `win_11` says "YANAGISAWA WINS" over the HUD name "Disciple": the original's own table (`$C0:DE5B`) does that, not a bug.
- **Timing:** scenes that move on with their animation cut long text off (`docs/re/modes.md`). Two full lines are safe everywhere but in
  `cutscene_28`, `29`, `31`, `32`, `34`: one line, the build refuses two. `tools/viewer.py` can't see this (it shows all strings in one scene); `tools/texttime.py` does. A line can also be too short: `cutscene_33` has two lines on purpose.
- **Open bugs:** none.
- **Not verified:** keyboard input in the Mesen window (unattended run on a desktop in use, and the test needs focus;
  scripted input works). Dump hash not compared with a No-Intro listing. Battle conversation ops: lengths known, meanings guessed.
  The two leftover debug menus (modes 0 and 2) have no scene: players can't reach them (`tools/debug/poke.lua` can).
- **Waiting on the user:** the title logo stays Japanese (above). Say so if you want a drawn English logo instead.
