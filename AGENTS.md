# Natsuki Crisis Battle (SNES) English translation

Skill: translate-retro-game; `python tools/skill.py` prints its folder. Read its SKILL.md before ROM, text or QA work. Run its scripts with `python -X utf8 tools/skillrun.py SCRIPT.py ARGS` (works in cmd, bash and PowerShell); never paste a `plugins/cache/<hash>` path.
Hooks: `git config core.hooksPath tools/hooks` (pre-commit runs the check).

## Commands (run from repo root)
- Build:    `python -X utf8 build.py`        -> build/natsuki_crisis_battle_en.sfc (checks the dump against `rom.sha1` first)
- Check:    `python -X utf8 tools/check.py`  (tests, lint, `docs/polish.md` ticked; the pre-commit hook runs this); `--full` also builds and runs every emulator check side by side, logs in `work/qa/check/`
- Smoke:    `python -X utf8 tools/skillrun.py emu.py build/natsuki_crisis_battle_en.sfc --out work/qa/smoke --route tools/routes/boot.txt --smoke`
- Warp:     `python -X utf8 tools/skillrun.py emu.py build/natsuki_crisis_battle_en.sfc --out work/qa/warp --script tools/debug/warp.lua --var "SCENE='<name>'" --frames 2400` (scenes: `tools/debug/scenes.tsv`; ends on the proof shot, `--var STAY=1` runs on; never ask the user to play to a scene)
- States:   `python -X utf8 tools/skillrun.py scene_states.py regen tools/debug/scenes.tsv --rom build/natsuki_crisis_battle_en.sfc --warp tools/debug/warp.lua --out work/states --jobs 8` (after code, font or graphics changes)
- Strings:  `python -X utf8 tools/viewer.py [--only battle] [--torture]` -> work/qa/view/ (every string id in its own box, one shot each, pixels compared with the typeset text)
- Timing:   `python -X utf8 tools/texttime.py [--rom ROM] [--only cut_16]` (each cutscene and conversation played with the longest text: fails on a line cut off)
- QA round: `python -X utf8 tools/tour.py` (every scene, line, label and long sequence on both ROMs; only what changed), `python -X utf8 tools/qa.py --init`, `tools/skillrun.py qa_gate.py todo work/qa/manifest.tsv work/qa/verdicts --out-dir work/qa/chunks`, `tools/skillrun.py vqa.py <review agent> work/qa/chunks/*.txt --verdicts work/qa/verdicts --brief docs/visual-qa-brief.md --glossary glossary.md --jp work/qa/tour_jp --passes 2`, then the gate `python -X utf8 tools/qa.py`
- Shots:    `python -X utf8 tools/shots.py SCENE.. [--jp --out work/qa/jp] [--dump]` -> work/qa/shots/ (one shot per scene; do this after changing `tools/letters.py` or `tools/gfx.py`)
- Script:   `python -X utf8 tools/batches.py lint`, corrections with `fix FILE` (id<TAB>English), then `python -X utf8 tools/story_review.py` (reviews the chapters that changed)
- Test line: `python -X utf8 build.py --out work/qa/t.sfc --qa "battle_00=<F2>Hondo: ...|..."`
- Fit:      `python -X utf8 tools/textgfx.py` then `python -X utf8 tools/skillrun.py boxes.py work/boxes_text.tsv docs/boxes.tsv` (widths in `docs/boxes.tsv`; the build stops on a line that does not fit)
- Release:  `python -X utf8 tools/release.py --version X.Y` -> release/ (every gate, patch, re-apply, zip; `--force` overwrites; never publish without the user)
- Playtest: `tools/skillrun.py play.py work/playtest/NAME --rom ROM --script tools/debug/warp.lua --var GOD=1 --var WEAK=1`, brief `docs/playtester-brief.md`, reports in `docs/bugs.md`
- Clean:    `python -X utf8 "$(python tools/skill.py)/scripts/clean.py"` (published projects: lists rebuildable/downloadable files; `--yes` deletes)

## Paths
- Original ROM: `rom/Natsuki Crisis Battle (Japan).sfc` (gitignored; 2,621,440 bytes, HiROM + FastROM, no SRAM, no copier header; SHA-1 in `rom.sha1`, checked by `tools/check_rom.py`).
- Emulator: this repo's own copy in `tools/mesen/` (MesenCE QA fork qa-3, https://github.com/mtlgames/MesenCE/releases/download/qa-3/Mesen_qa-3_Windows.zip, via `fetch_emu.py mesen --version qa-3`; gitignored). Assembler `tools/asar/` (v1.91, `fetch_emu.py asar`). Savestates: `work/states/`. Proof shots: `work/qa/shots/`; `docs/screenshots/` holds only the 4 project-page images.
- Text: `script/`. Tables (Japanese only): `tbl/`. English is typeset at build time (`tools/textgfx.py`, `fonts/`), engine `asm/text.asm`. Lettering drawn as tiles: `tools/letters.py`, `tools/gfx.py`, `docs/re/graphics.md`. Glossary: `glossary.md`. RE notes index: `docs/re/README.md`. Fonts and their licences: `docs/fonts.md`.

## Rulings
- Edit source files (.py .lua .asm .tbl .json) only with the file-edit tool; scripts here read and analyse, never `.replace()` and write back.
- Subagents: dispatch the agent types (translator, reviewer, visual-qa, playtester, graphics) shipped by the plugin as `translate-retro-game:<type>` (Claude Code), `.codex/agents/` (Codex) or `.opencode/agents/` (opencode), never general-purpose.
- The user's decisions, with the options and reasons: `docs/decisions.md`. Read it before asking the user anything; add each new ruling there the same session.
- Player bug reports: GitHub issues (`gh issue list --label bug`). Copy the attached save into `work/states/`, reproduce in the emulator, fix, commit with `Fixes #N`, and update `docs/status.md`.
- The title takes Start from about frame 1200 (`tools/routes/boot.txt`); idle, it goes to a demo fight at about frame 2200.
- Emulator slots are shared machine-wide with other repos: runs may queue, so start long ones in the background; don't raise `EMU_SLOTS`.

## Status
`docs/status.md`: done, next, open bugs. `docs/status.json`: each phase's check and whether it passed (rules inside); flip `passes` only after its check exits 0. Update both at the end of every session.
