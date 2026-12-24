# Decisions

The user's rulings on scope, style and trade-offs, newest last. Read before asking the user anything; if a later
decision replaces one, mark the old one "replaced by D<n>" instead of deleting it. Binding term spellings live in
`glossary.md`; this file holds the why.

D1-D8 are the owner's standing answers for one-shot runs (harness prompt), unless marked as a default.

| # | Date | Question | Options offered | Decision and reason |
|---|---|---|---|---|
| D1 | 2026-12-22 | Honorifics and name order | keep (-san), drop; JP or Western order | Keep honorifics; Western order (given name first). |
| D2 | 2026-12-22 | Romanization source for names | official art, earlier patch, Hepburn | Official English names where they exist, else an earlier fan patch, else Hepburn without macrons. |
| D3 | 2026-12-22 | Credits | stay Japanese, translate | English. |
| D4 | 2026-12-22 | Abbreviations | engine work first (default), abbreviate | Engine work first (skill default). |
| D5 | 2026-12-22 | Graphics text left in Japanese | none (default), list | Translate all (titles, menus, banners, cards); keep the original Japanese logo only if it has no official English version. |
| D6 | 2026-12-22 | Specs and plans | need approval, pre-approved | Pre-approved: keep going through every checkpoint. |
| D7 | 2026-12-22 | Existing saves / savestates | user provides, none | None; build the debug tool as usual. |
| D8 | 2026-12-22 | Review agent | this agent, other | `claude:claude-opus-5-6:high` (harness setting), via `review_agent.py`. |
| D9 | 2026-12-23 | Height of the calls at the end of a round (default, not asked) | original height, smaller lettering, higher up | Higher up, above the fighters: at the original height NAME WINS, n BEATEN!! and CRUSHING WIN!! covered fists and faces; smaller lettering would lose the punch. |
| D10 | 2026-12-24 | Publishing v1.0 | publish, hold | Publish: the user asked for it after their own QA session. Title logo stays Japanese (D5). |
