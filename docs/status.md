# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 1. Research and recon: not started. Last build: phase-0 unmodified copy of the dump (2026-12-22).
- **Done:** Phase 0 (setup): emulator, assembler, check + pre-commit hook, `rom.sha1`, rulings D1-D8. The guard hook
  blocked the in-session canary; `emu.py --selfcheck --frames 1300` passes (boot, input, Lua).
- **Next:** Phase 1 recon: earlier patches, text encoding, pointers, compression, graphics-text survey.
  Seen so far (attract loop, original ROM): copyright screen (f180, kanji names), Japanese logo with English subtitle
  "NATSUKI CRISIS BATTLE" and "PUSH START" (f1080-2000), Start opens an English mode menu ("STORY >"), demo fight with Japanese fighter names in the HUD (f2340+).
- **Open bugs:** none.
- **Not verified:** keyboard input in the Mesen window (unattended run on a desktop in use, and the test needs focus;
  scripted input works). Dump hash not compared with a No-Intro listing.
- **Waiting on the user:** nothing.
