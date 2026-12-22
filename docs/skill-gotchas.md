# Skill gotchas

One line each: the reference file it belongs in, then the fact.

- `references/emulator-qa.md`: `emu.py --selfcheck` at the default frame 900 fails on a game with a long intro; find the title with an idle `--shot-every 180 --sheet` run first, then pass `--frames`.
- `references/emulator-qa.md` §Debug tool: a warp scene that ends itself (`L.stop()` a few frames after its goal event) gives an exact proof shot and saves most of the frame budget; `scene_states.py` accepts it.
- `references/emulator-qa.md` §Debug tool: "next mode = FFFF" can mean the mode was picked up, not that its init is done; hook the main loop's idle spin for "ready", or presses and pokes land inside the init and are lost.
- `references/emulator-qa.md` §Debug tool: build the string viewer on a scene that waits for its text. A scene with a fixed length cut a longer forced string off, which also shows what a longer translation will hit.
- `references/pipeline.md` §Identity build: when greedy LZ comes out near-identical, compare each original token with the best match. No match further back than 4078 (4096 - 18) and a first token of distance 18 mean Okumura's LZSS.C with its binary search tree; a port (`tools/lz.py` here) matched 223 of 223 blocks.
- `references/graphics.md` §Survey: forcing every list entry (EDIT steps, the locked character) found a drawn sign and a stamped portrait that the tour missed.
