# Natsuki Crisis Battle English translation

Unofficial English fan translation of **Natsuki Crisis Battle** (Super Famicom, Angel, 1995): the source text and tools
that build the patch.

**Just want to play?** Download the patch from [Releases](../../releases) and follow its README. This repository holds
no game data you can play; you need your own dump of the Japanese game.

**Found a bug?** [Report it](../../issues/new/choose): untranslated text, typos, overflow, crashes. Attaching a savestate
helps most.

## Screenshots

<p>
  <img src="docs/screenshots/01-cutscene.png" alt="Cutscene" width="49%">
  <img src="docs/screenshots/02-speech-box.png" alt="Speech box before a fight" width="49%">
  <img src="docs/screenshots/03-fight.png" alt="Result call after a fight" width="49%">
  <img src="docs/screenshots/04-edit.png" alt="EDIT mode" width="49%">
</p>

## Translation status

| Part | Status |
|---|---|
| Story mode: cutscenes, "CLASH" cards, speech boxes, all three endings | Translated |
| HYAKU mode (100 opponents): calls and all eight endings | Translated |
| EDIT mode attack labels | Translated |
| Fight lettering (round and result calls, fighter names), continue and game over screens, power-on notice, signs and banners | Translated |
| Title logo, and the same logo as a faint background pattern | Left in Japanese: there is no official English logo, and the original has NATSUKI CRISIS BATTLE under it |
| Menus, options, passwords, staff roll | Already English in the original, left with its spelling |
| Sound, voice samples included | Untouched |

Known issues: none known, see [Issues](../../issues). Tested in Mesen (MesenCE), not on real hardware. Start from a fresh boot: save states made
with the Japanese game carry the old text and graphics.

## What's here

| Path | What it is |
|---|---|
| `script/` | Every text block: original Japanese and English. Translation fixes go here. |
| `glossary.md` | Binding names, terms and style rules. |
| `tools/` | Python build chain: extract, insert, lint, release. |
| `tests/` | pytest suite (ROM-dependent tests skip when the ROM is absent). |
| `docs/re/` | Reverse-engineering notes. |
| `docs/decisions.md`, `docs/status.md`, `docs/status.json` | Rulings with their reasons; current progress and open bugs; each phase's check and whether it passed. |
| `docs/fonts.md` | Fonts used and their licences. |
| `AGENTS.md` | Instructions for coding agents (`CLAUDE.md` points to it). |
| `.codex/agents/`, `.opencode/agents/` | Subagent types (translator, reviewer, visual QA, playtester, graphics) for Codex and opencode; Claude Code gets them from the plugin. |

## Build your own patched ROM

Needs Python 3.12+, the assembler asar 1.91 (https://github.com/RPGHacker/asar/releases, as `tools/asar/asar.exe`) and your own dump of the
Japanese game.

```sh
git clone https://github.com/mtlgames/natsuki-crisis-battle-en
cd natsuki-crisis-battle-en
# copy your dump to: rom/Natsuki Crisis Battle (Japan).sfc
#   (2,621,440 bytes, no copier header, CRC32 97727818, MD5 a6d7097e5b3720707c9bc2c3ffb846be,
#   SHA-1 ce568cc556bd293866452b338ab746ab517d15df; the build refuses any other dump, see rom.sha1)
python -X utf8 build.py                                # -> build/natsuki_crisis_battle_en.sfc
python -X utf8 tools/check.py                          # tests + text lint
```

## Support

If you enjoy this translation, you can support my work on Ko-fi:

[![Support me on Ko-fi](https://ko-fi.com/img/githubbutton_sm.svg)](https://ko-fi.com/minhnhattonthat)

## Licence

Tools and English translation: MIT. The original Japanese text in `script/` is the rights holders' and is included only so
the translation can be checked against it. Natsuki Crisis Battle is (c) Hirohisa Tsuruta / Shueisha, Angel; this project is not affiliated with them.
Do not share patched ROMs.

Fonts: Helvetica bitmaps from X.org `font-adobe-75dpi`. Copyright 1984-1989, 1994 Adobe Systems Incorporated. Copyright 1988, 1994
Digital Equipment Corporation. Adobe is a trademark of Adobe Systems Incorporated which may be registered in certain jurisdictions.
Permission to use, copy, modify, distribute and sell this software and its documentation for any purpose and without fee is hereby
granted, provided that the above copyright notices appear in all copies and that both those copyright notices and this permission
notice appear in supporting documentation (full text, with the disclaimer: `fonts/COPYING.adobe-75dpi`).
The fight calls and the game over screen are drawn with Knewave by Tyler Finck, SIL Open Font License 1.1 (`fonts/OFL-Knewave.txt`).

The translation was made with extensive AI assistance (Claude by Anthropic). Corrections are very welcome.
