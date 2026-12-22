# Game modes, scenes and the leftover debug menus

Verified by warping to each one from the title with `tools/debug/poke.lua` (shots looked at 2026-12-22).

Main loop `$C0:0102`: the next mode goes in `$08D4` (u16, `FFFF` = stay). Table `$C0:037C`, 9 bytes per mode: init, main, exit (24-bit each).

| `$08D4` | Init | Screen |
|---|---|---|
| 0 | `$DF:561F` | **"DEBUGGING SYSTEM Ver1.0"** (leftover): Data, Battle (stage, characters, game mode, story name), sound, CHR/VRAM checkers |
| 1 | `$C0:2278` | battle setup, not warped to |
| 2 | `$C2:0000` | **leftover screen select**: TITLE, 100SELECT, OPENNING DEMO, OPTION, SELECT, CONTINUE, clashDEMO, PassWord, EDIT, ENDING |
| 3 | `$C2:0DF3` | copyright notice, then opening movie |
| 4 | `$C2:080E` | title and main menu |
| 5 | `$C2:0EFB` | option |
| 6 | `$C3:0000` | story: speech boxes, then the fight |
| 7 | `$C2:C41D` | character and stage select |
| 8 | `$C2:59B6` | cutscene, scene id in `$1214` |
| 9 | `$C3:27DE` | continue countdown, then game over |
| 10 | `$C3:426F` | password |
| 11 | `$C3:2BF7` | EDIT |
| 12 | `$C2:18FF` | hidden options: gauges, attacks, "ADDITIONAL CHARACTER" (all English) |
| 13 | `$C2:BB45` | opening movie |
| 14 | `$C2:614A` | "CLASH n / なつき VS ..." card; reads `$1214`; garbled if no cutscene loaded the font first |

Modes 0 and 2 run, so phase 2 can lean on them.

**Cutscenes (`$1214`)**, jump tables `$C2:5A6F` (init) and `$C2:5B0E` (main):

| Id | Scene | Id | Scene |
|---|---|---|---|
| 0 | Hondo, before clash 1 | 13 | ending: Rina and Natsuki at sunset, then staff roll |
| 1 | Rina | 14 | ending: the karate club, then staff roll |
| 2 | Kandori in the rain | 15 | HYAKU ending: Natsuki |
| 3 | Endo (尚弥命 banner) | 16 | Rina |
| 4 | Aki and Bigaro | 17 | Yanagisawa |
| 5 | Tsuguo | 18 | Kandori |
| 6 | Kandori returns | 19 | Endo |
| 7 | Natsuki and Yanagisawa at graduation | 20 | Hondo |
| 8 | Yanagisawa, clash 4EX | 21 | Bigaro and Aki |
| 9, 10 | empty (init does nothing) | 22 | Tsuguo |
| 11 | candle, Natsuki, then staff roll (HYAKU cleared: guess) | 23, 24, 25 | Natsuki, Rina, Kandori in uniform |
| 12 | Kandori beaten, sunset | 26+ | not scenes |

RAM seen in traces: `$1214` scene, `$122C` message index, `$1232` string table pointer, `$0912`/`$0A12` character ids (1P/2P: guess),
`$1580` battle conversation.
