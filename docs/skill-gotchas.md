# Skill gotchas

One line each: the reference file it belongs in, then the fact.

- `references/emulator-qa.md`: `emu.py --selfcheck` at the default frame 900 fails on a game with a long intro; find the title with an idle `--shot-every 180 --sheet` run first, then pass `--frames`.
- `references/emulator-qa.md` §Debug tool: a warp scene that ends itself (`L.stop()` a few frames after its goal event) gives an exact proof shot and saves most of the frame budget; `scene_states.py` accepts it.
- `references/emulator-qa.md` §Debug tool: "next mode = FFFF" can mean the mode was picked up, not that its init is done; hook the main loop's idle spin for "ready", or presses and pokes land inside the init and are lost.
- `references/emulator-qa.md` §Debug tool: build the string viewer on a scene that waits for its text. A scene with a fixed length cut a longer forced string off, which also shows what a longer translation will hit.
- `references/pipeline.md` §Identity build: when greedy LZ comes out near-identical, compare each original token with the best match. No match further back than 4078 (4096 - 18) and a first token of distance 18 mean Okumura's LZSS.C with its binary search tree; a port (`tools/lz.py` here) matched 223 of 223 blocks.
- `references/platform-snes.md` §Engine patching: a small script with no variables needs no VWF renderer. Typeset each string at build time and let the game copy tiles and reveal columns; the viewer can then compare shots with the typeset pixels, exactly.
- `references/pipeline.md` §Width gate: a string viewer that shows every string in one scene hides per-scene timing. Scenes that feed the text engine only while an animation runs cut long text off for good; play each scene with two full lines per string and fail on a start with no end.
- `references/platform-snes.md` §Assemblers: asar 1.91 evaluates `$2002+3*26` as `($2002+3)*26` also in `adc.w #` operands; parenthesise.
- `references/emulator-qa.md` §Debug tool: a Lua exec hook on the main loop's idle spin fires thousands of times a frame; hook the instruction that leaves the spin.
- `references/emulator-qa.md` §Hooks: read callbacks on `snesPrgRom` see DMA reads and every bank mirror, so one hook traps "free" ROM ranges.
- `references/pipeline.md` §Checks: play the timed scenes with the real script too, not only with the longest text. A line much shorter than the Japanese can finish so early that the engine's own auto-advance beats the scene's, and the next line starts twice.
- `scripts/bps.py snes-checksum`: the plain sum is wrong for a 20 Mbit ROM (2.5 MB: the last 4 Mbit count four times); `build.py checksum()` here has the rule, and the test is that it gives the original its own checksum back.
- `references/translation.md` §Review: Minors never run dry. By round 4 the reviewers proposed wordings that round 1 had rejected; fix Critical/Important, take a Minor only for a new reason, then freeze the text.
- `references/emulator-qa.md` §Text coverage: a 16-bit read of a record's last byte also touches the first byte of the next record, so `textcover.py` counts a string nobody showed. List a byte in `strings.tsv` that only its own string reads.
- `references/emulator-qa.md` §Visual QA: 2x2 pages of 256-pixel frames came back "unreadable" once paired with the original (the pair passes 2000 px and is scaled down). One SNES frame per sheet reads well.
- `references/graphics.md` §Edit: English lettering is wider than the Japanese; on SNES, sprites on the lines of a fighter also hit the 34-tiles-a-line limit and parts of him vanish. Move the call off his lines.
- `references/graphics.md` §Edit: fixed-cell labels used on both sides of the screen (1P and 2P names) need a left-aligned and a right-aligned copy.
- `references/emulator-qa.md` §Agent playtest: read the story's branch code before dispatch. A playtester who always wins never sees the routes behind a loss or a continue (here 2 of 3 endings).
- `references/emulator-qa.md` §Agent playtest: a "one hit wins" cheat must hold life at 1; at 8 a normal hit (5) never knocked out.
- `references/pipeline.md` §Release: the phase-9 check in `status.json` needs `--force`, else its re-run stops at the existing zip.
- `references/graphics.md` §Survey: forcing every list entry (EDIT steps, the locked character) found a drawn sign and a stamped portrait that the tour missed.
