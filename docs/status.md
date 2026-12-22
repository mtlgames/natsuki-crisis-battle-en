# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 4. Extract: not started. Last build: identity build, same SHA-1 as the dump, smoke ok (2026-12-22).
- **Done:** Phase 0 (setup). Phase 1 (recon): `docs/re/README.md` indexes the notes. The script is small: 35 cutscene messages,
  22 battle lines, 10 cards, 19 edit labels, all raw (uncompressed); the staff roll is already in Latin letters. Two text engines
  (16x16 and 8x8). LZSS codec for graphics in `tools/lz.py`. 14 groups of Japanese drawn as tiles (G1-G14 in `docs/re/graphics.md`).
  No earlier translation found.
  Phase 2 (debug tool): `tools/debug/warp.lua` reaches 124 scenes from a cold boot (`tools/debug/scenes.tsv`), states and proof shots
  in `work/states/`. `tools/viewer.py` shows all 138 string ids in the game's own boxes. Commands are in `AGENTS.md`.
  Phase 3 (identity): `tools/repack.py` unpacks and repacks the 4 string tables (with pointers) and all 223 LZSS blocks;
  `tests/test_identity.py` wipes those bytes first and gets the original ROM back. `lz.compress()` is now the original packer.
- **Next:** Phase 4: extract to `script/` (JSON, `jp` + `en` per id) with `encode(decode())` and coverage tests. `tools/textdump.py`
  already decodes all 138 strings; the encoder is missing. `repack.repack()` takes raw bytes per string and refuses text that
  outgrows the original range; relocation to free space comes with phase 5.
- **For phase 5:** the HYAKU endings (cutscenes 15-22) run for a fixed time and cut off a line that types too long
  (`docs/re/modes.md`); English needs a faster typewriter (`$1242`) or a longer scene there.
- **Open bugs:** none.
- **Not verified:** keyboard input in the Mesen window (unattended run on a desktop in use, and the test needs focus;
  scripted input works). Dump hash not compared with a No-Intro listing. Free space not trap-tested. Battle conversation script
  ops and sprite lettering layouts (G3-G6) not decoded; phases 4-7 need them. The two leftover debug menus (modes 0 and 2) have no
  scene: players can't reach them (`tools/debug/poke.lua` can).
- **Waiting on the user:** nothing.
