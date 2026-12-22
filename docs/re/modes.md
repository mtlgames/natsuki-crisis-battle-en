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
| 11 | HYAKU cleared: candle and the master, no text, then 15 | 23, 24, 25 | Natsuki, Rina, Kandori in uniform |
| 12 | Kandori beaten, sunset | 26+ | not scenes |

Scene 11 follows the 100th HYAKU win (`$C0:269C`) and goes on to 15. The HYAKU endings (15-22) run for a fixed time: a line longer than
the original at 8 frames a character is cut off (seen: scene 15 stopped before the end of string 0). Cause: many scenes call the
text engine (`$C2:5B5E`) only in the states where an animation runs; when it ends (`$1217` + 1) the text stops half-typed and stays so.
The English engine types 8 pixels in 3 frames (the Japanese: 4), enough for two lines as wide as the box in every scene, also
Rina's wink (16, 24), which cut them off at 4. Exceptions: the strings of scenes 19 and 21 and the second one of 22 get one line (`ONE_LINE` in `tools/textgfx.py`).
`tools/texttime.py` plays all 23 scenes and 10 conversations with the longest text and fails on a cut or on a line gone within 80 frames.
Too short is a fault too: 256 frames after a line is complete the text engine starts the next one by itself. Scene 22 starts its second line at
frame 566 of the warp run, so a first line complete before 310 makes the second appear early and start again (a flicker). `check.py --full` plays the real script for this.

**Story branches** (`$C0:299B`, by `$0F5A`; next cutscene from `$C0:2A1A`): losing clash 3 (Kandori, card "CLASH 4") gives no continue but clash 4
(Yanagisawa, "4EX", scene 8), then clash 5 (Kandori again, conversation 9), then clash 6. Losing any other fight: continue screen, and `$0F5D` bit 0 is set.
After clash 8 (Kandori's rematch): bit 0 set = ending scene 12, clear = clash 9 (Yanagisawa, scene 7). Clash 9 won = ending 14, lost = ending 13.

## RAM - verified by the warps in `tools/debug/warp.lua`

`$08D4`/`$08D6` change before a mode's init runs; the idle spin at `$C0:01AD` runs only after it.

| Address | What |
|---|---|
| `$1214` | cutscene id; also the "CLASH n" card (0-8; card string index = `$1214` + 1, so string 0 is never shown) |
| `$122B`, `$122C`, `$1232` | message state (16x16 engine), message index, 24-bit string table pointer |
| `$1242` | frames to the next character (8; 1 while A is held) |
| `$1259` | bit 0: the extra characters are unlocked; bit 1: character select for HYAKU |
| `$125D` | EDIT character (0-10); Right adds one |
| `$124C` | continue: 9 minus the digit; 10 = game over; `$1217` 8 = game over sign on screen |
| `$1580` | conversation 0-9 (mode 6); bit 7: staff roll (`80`), "this is not the true last scene" (`81`) |
| `$15B6`-`$15B9` | speech box: state, position, line number, map offset |
| `$0F5B` | fight type: 0 VS, 1 story, 2 HYAKU, 3 demo |
| `$0F5A` | clash number 0-9: fighters and stage from `$C0:2AE3`, 3 bytes each |
| `$0912`, `$0A12` | character, 1P and 2P; `$090F`, `$0A0F` bit 0: played by the computer |
| `$095F`, `$0A5F` | life, `0100` = full, negative = out; the KO counts only with bit 1 of `$0911`/`$0A11` (just hit) set |
| `$0F59`, `$0F60`, `$0F65` | stage, HYAKU wins, round (0-2, 3 = overtime) |
| `$0F63`, `$0F64` | time left (frames, seconds: guess) |
| `$0F69` | fight state: 0 fighting, 1-2 knocked out, 6 round call, 7 result call, 8 bonus count, 12 HYAKU call, 13 HYAKU count, 17 HYAKU password |
| `$15C5`-`$15C8` | HYAKU password before it is turned into letters (`$C3:1EDF`): character, wins / 10, life, and the random counter `$08E5` as a salt, so the same run gives different letters each time |
| `$0F7E` | lettering step inside states 7, 8 and 13 |

Character ids: 0 Natsuki, 1 Rina, 2-7 the other fighters, 8-10 the extra ones, 11 the disciple of HYAKU
(門下生) in a fight and Kocho (the principal, can't be picked: "使用不可") on the select screen.
`win_00`-`win_11` show each name.
