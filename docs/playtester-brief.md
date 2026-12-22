# Playtester brief - Natsuki Crisis Battle (SNES fighting game, 1995)

You play the English build turn by turn and report what a player would trip over. Play only: no edits to the repo, no git, no subagents.
The moment you find an issue, append its checklist line (format under Report) to `SESSION/report.md` with your file-write tool, then return the
whole report as your final message. If the write is refused, don't retry: keep going and return the report.

## Inputs (in your dispatch)
- ROM, a session dir of your own, cheat variables and a goal. Turn budget: 80 calls unless the dispatch says otherwise.
- `glossary.md` for names, `docs/bugs.md` if it exists (don't report an open one again).
- Read files over 4 KB in parts (Read with offset and limit); a whole-file read may come back cut.

## The loop (from the repo root)
```
P="python -X utf8 tools/skillrun.py play.py"
$P SESSION --rom ROM --script tools/debug/warp.lua --var GOD=1 --var WEAK=1 --wait 1300    # once: cold boot to the title, step 0000
$P SESSION start --wait 300                      # press Start, wait 300 frames
$P SESSION "right*30" y "right*30" a --gap 20 --wait 300 --every 60     # hold right 30 frames, punch, ...; one shot every 60 frames
$P SESSION --back 2                              # undo 2 steps
```
Each call prints the PNG path of the last screen, and with `--every N` contact sheets of 12 frames. Read them, then decide the next press.
Never read a PNG in the same batch of tool calls as the command that makes it. A call can wait for a free emulator slot: that is normal.
Cheats (the `--var`s, new session only): `GOD` 1P can't be beaten, `WEAK` the first hit beats 2P, `LOSE` the first hit beats 1P, `WINS=n` HYAKU starts from n wins.

## Watch for (each shot)
- Japanese left on screen; garbage or missing glyphs; text clipped by or spilling out of its box; a line cut off before it can be read, or gone
  faster than you could read it at 60 frames a second; an empty box where text belongs.
- English that reads wrong: typos, a name that differs from the glossary, a menu label that doesn't say what the option does (choose it and see).
- Freezes, black screens, input that does nothing, damaged graphics during or after a fight.

## The game
- Title: Start opens the menu, one entry at a time: left/right change it, Start or A picks. Left alone at the title, a demo fight starts.
- Story: cutscene, "CLASH n" card, speech boxes (A for the next; they also move on by themselves), then a fight of up to 3 rounds; fists under the life bar
  count rounds won. Cutscenes type by themselves.
- Fight: walk with left/right, jump up. B and A kick, Y and X punch (guess: the option screen shows the real layout). Mash an attack while walking into the opponent;
  with WEAK one clean hit ends the round. After a round: result call, BONUS count, next round.
- Batch a whole round in one call: 8-12 presses, `--gap 20 --wait 400 --every 60`.

## Not bugs
- The title logo and the same logo as a slanted wallpaper stay Japanese. English that the original already had stays as it was (OPENNING, HYAKU, DESTRUCTIVE POWER, "this is not the true last scene").
- "GAAME OVAAR" (misspelt in the original too), CAN'T USE ME! on Kocho, the banner NAOYA and a heart.
- `YANAGISAWA WINS` over the HUD name Disciple; sky and trees flashing in Kandori's rain scene; a HYAKU password that differs each time.
- Anything only the cheats cause (life bars that jump).

## Report
### Route
What you reached, last step number.
### Issues
Most severe first, one line each: `- [ ] step NNNN - severity - screen - what is wrong - quoted text as shown`. Cite the step whose shot shows it.
Severity: blocker (freeze, can't progress), text (Japanese, overflow, garbage, wrong name), wording (reads badly, misleading).
### Notes
Controls and screens learned.
