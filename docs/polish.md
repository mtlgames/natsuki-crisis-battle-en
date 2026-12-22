# Polish

The reviewers' optional rewordings (Minors) and the ruling on each. `tools/story_review.py` adds new ones as `- [ ]`; `tools/check.py` fails until they are ticked.
Rulings of 2026-12-23 (phase 7, three rounds). The full suggestions of the first round are in git (commit 9729bc8). Reviewers now contradict each
other on the same lines, so a new Minor on a line ruled here needs a new reason.

## Taken
- [x] `battle_03`, `05`, `06`, `09`, `12`, `14`, `17`, `21`, `cutscene_03`, `12`, `13`, `14`, `28`: reworded in phase 6.
- [x] `battle_13` - どうしてほしい asks what she wants, and "what'll it be" sounded like a bartender, as did "what's your pleasure": now "Now, how would you like to lose,|Natsuki Kisumi?"
- [x] `battle_16` - "Come on" was too casual for Yanagisawa: now "Come, Kisumi!!"
- [x] `battle_18` - "useless until" turned encouragement into a put-down: now "Any technique has value|once you can use it freely!"; `battle_21` still calls back to it.
- [x] `battle_20` - こりもせず had lost its scorn: now "You never learn."
- [x] `cutscene_00` - 言いよる (the girls chase him) must stay, it sets up `cutscene_01`. Reworded after the playtest ("Girls chase me, I win them" was stilted
  and lost "no matter how many"): now "However many girls fall for me,|it's always the same..."; he goes on "I'll make you fall for me".
- [x] `cutscene_05` - ！？ maps to `!?`: now "What is your name!?"
- [x] `cutscene_17` - "yours alone" overstated 自分自身の: now "to call your own!!"
- [x] `cutscene_18` - "Can't we fight anymore?" could mean "are we not allowed to": now "Will we never fight again?"
- [x] `cutscene_19` - answers Kandori's "fight": now "The real fight|starts now!!"
- [x] `cutscene_20` (also scene 14) - "He's really gone" and "left us" could read as a death: now "He up and left..."
- [x] `cutscene_27` - the break stranded "So": now breaks after "It's tough, you know?"
- [x] `cutscene_29` - flat calque: now "Nope, nope, not watching!"; "watching" still echoes `cutscene_28`.
- [x] `cutscene_33` - ホントは...んだ, the girls find out: now "Turns out he's actually|really handsome!" (two lines on purpose, `docs/re/modes.md`)

## Kept as it is
- [x] `battle_13` - "how would you like it?": an earlier reviewer heard innuendo in that wording.
- [x] `battle_18` - "once" for こそ: two reviewers call the change optional; the callback works.
- [x] `battle_21` - "I'm not losing!": optional, the current line has the callback.
- [x] `cutscene_18` - "Can't we fight again?", "Can we not fight anymore?": the ambiguity the current line was written to avoid.
- [x] `cutscene_21` - "I'm still so green": about 37 characters, but the pixel width check passes.
- [x] `cutscene_23`: no issues found.
- [x] `cutscene_27` - "It's such a burden": optional; line 2 passes the pixel width check.
- [x] `cutscene_29` - back to "Not watching, not watching.": an earlier reviewer called that a calque.
- [x] `cutscene_30` - "Now this is karate...": optional, the plain line is weighty enough for him.
- [x] `cutscene_33` - back to one line: too short, it brings a flicker (`docs/re/modes.md`).
- [x] `edit_17` - "End": the original's own sign for this step reads END.
- [x] `edit_11`, `edit_12` - "Near Dash", "Far Dash": as in the glossary, and right for both readings of 近/遠.
- [x] Widths of `battle_00`, `06`, `09`, `13`, `18`, `21`: counted in characters by the reviewer; the build measures pixels and stops on a line that does not fit.
- [x] `cutscene_22` missing from the chapters: it repeats `cutscene_20` in the original and takes its English from there (scenes 13 and 14).
- [x] Round 4 (`cutscene_00`, `cutscene_20`, `battle_13`, `battle_18`, `battle_20`): each suggestion goes back to a wording an earlier round
  rejected ("However many girls", "He's really gone", "how do you want it", "useless until", "Back for more"). All chapters are ok.
- [x] Round 5, after the playtest: `battle_06` - "I'll never forgive you!!": the calque of ゆるさない; the current line is the same threat in natural English.
  `battle_20` - "Back for more?": rejected in round 4.
- [x] Round 6, verdict ok, the text is final: `battle_13` - "what shall I do to you": he asks what she wants (round 1), and "how would you like to lose" is a threat.
  `battle_18` - "No technique has value until": the put-down round 1 took out. `battle_20` - as in round 5. `battle_07` - "Help me": "Please" begs just as well.
  `cutscene_00` - "I win over": drops that the girls come to him; "fall for me" twice in a row is on purpose, Natsuki is the one who has not.
- [x] `cutscene_21` - "I wish he'd taught me more": ほしい is present tense, she still wants to learn from him.
