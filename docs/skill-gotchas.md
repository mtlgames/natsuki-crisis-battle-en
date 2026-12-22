# Skill gotchas

One line each: the reference file it belongs in, then the fact.

- `references/emulator-qa.md`: `emu.py --selfcheck` at the default frame 900 fails on a game with a long intro; find the title with an idle `--shot-every 180 --sheet` run first, then pass `--frames`.
