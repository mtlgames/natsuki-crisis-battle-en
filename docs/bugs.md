# Bugs

Playtest and player reports. `tools/release.py` stops while a line is unticked: tick it with what was done or the ruling.

## Playtest of 2026-12-23, build sha1 `efee45d1`

Four agent playtesters, sessions in `work/playtest/`: story mode won from CLASH 1 to the staff roll (`story`), HYAKU with a password and 100 wins (`hyaku1`,
`hyaku2`), losing, menus, VS, EDIT and the demo loop (`lose`, `menus`, `demo`), the 4EX route and the two other endings (`routeA*`, `routeB*`). No freeze, no text cut off.

- [x] story 0012 - wording - CLASH 3 speech boxes - Endo's "you" spelt two ways in two lines, "youuu" and "yooou" - fixed: `battle_08` now "Found yooou!" as in the glossary.
- [x] lose 0002 - wording - opening cutscene - "Girls chase me, I win them" is stilted and loses "all the same to him" - fixed: `cutscene_00` reworded (`docs/polish.md`).
- [x] story 0024 - wording - CLASH 6 speech box - "what's your pleasure" (story reviewer, not the playtester) - fixed: `battle_13` reworded.
- [x] story 0004 - text - schoolyard - a small red sign on a bin might be lettering - ruled: background art of the original, a few pixels with no readable character.
- [x] story 0018 - graphics - CLASH 4 - the background goes black for a moment in a lightning flash - ruled: the original flashes white, black, white too.
- [x] hyaku2 0013 - timing - Endo's HYAKU ending - Hondo's line stays up for half a minute - ruled: the same in the original, frame for frame.
- [x] hyaku1 - password screen - a wrong password does nothing at END, no message - ruled: the same in the original.
- [x] routeB3 0027 - wording - result call - "PLUS" alone before "CRUSHING WIN!!" reads a bit odd - ruled: しかも ("and what's more") flies in alone in the original too.
- [x] menus 0021 - text - EDIT - "Near Strong Punch" ends 4 pixels from the right edge - ruled: complete and inside its 92 pixels (`docs/boxes.tsv`); a shorter label would need an abbreviation (D4).
