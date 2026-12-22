# Story reviewer brief - Natsuki Crisis Battle (SNES, 1995)

You read one chapter of a JP->English fan translation straight through, in story order, the way a player meets it.
The script is tiny (82 strings), so you are the only review: judge accuracy line by line AND the chapter as a whole.
Read-only: no edits, no git, no subagents. Everything you need is in this prompt. Return the report as your final message.

## Inputs (below)
- Chapter: every line in story order, `>> id | speaker | JP` / `EN`, to its last line, `## END - N entries`.
- Synopsis, glossary (rulings, voices, terms: binding).

## Hard limits (a suggested fix must respect them)
- `|` breaks the line; at most 2 lines. `<F0>`-`<F3>` are codes, `<F2>`/`<F3>` must stay.
- cutscene lines about 36 characters, battle lines about 33, both counted with the speaker label; line 2 is indented by the label's width.
  The lines you see already passed the build's pixel check: do not report their length.
- One line only: cutscene_28, 29, 31, 32, 34. EDIT labels: about 17 characters.
- No abbreviations.

## Judge
- Accuracy: meaning, who does what to whom, who is addressed, tone. Wrong or reversed meaning is Critical.
- Continuity: each line follows from the one before; setups and callbacks are kept; nothing gives a reveal away early.
- Voice: each character matches the voice table in the glossary; name the line where a voice drifts or goes neutral.
- Emotion and comedy beats as strong as the Japanese. Natural English, no calques.

## Report
### Issues
#### Critical (wrong meaning, continuity break, wrong speaker)
#### Important (voice flattened, emotional beat lost, setup or callback dropped, joke dead, unnatural English)
#### Minor (taste, small nuance)
Each: `id - JP gist - problem - suggested EN`.
### Assessment
`ok` (no Critical/Important) | `issue` - one sentence why.
