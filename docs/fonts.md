# Fonts

Every font or glyph sheet the build reads ends up inside the released patch, so its licence must allow that. One row
per file; a font with no known licence doesn't go into a release.

| File | Source (URL, version) | Licence | Redistributable in a patch | Used for | Changes made |
|---|---|---|---|---|---|
| fonts/helvR12.bdf | https://gitlab.freedesktop.org/xorg/font/adobe-75dpi (master, 2026-12-22) | Adobe/DEC permissive (`fonts/COPYING.adobe-75dpi`): use, copy, modify, distribute, sell; keep the copyright and permission notice in the documentation (README, Licence) | yes, as rendered glyphs | cutscenes, "Natsuki VS ..." card | none |
| fonts/helvR10.bdf | same | same | yes, as rendered glyphs | speech boxes before a fight, EDIT labels | none |
| fonts/helvB08.bdf, helvB10.bdf, helvB14.bdf | same | same | yes, as rendered glyphs | Kocho's sign; fight HUD names and Natsuki's speech bubbles; power-on notice (`tools/gfx.py`) | none |
| fonts/Knewave-Regular.ttf | https://github.com/google/fonts (ofl/knewave), Tyler Finck | SIL OFL 1.1 (`fonts/OFL-Knewave.txt`) | yes, as rendered glyphs | fight calls (`tools/letters.py`), game over screen (`tools/gfx.py`) | none; an outline is added when it is drawn |

Picked over drawing a font: proportional, drawn by hand at this size, one-pixel strokes like the Japanese font. Tried on the same
lines: helvR08 (cramped), helvR14 (34 characters a line in a cutscene, 12 gives 38), helvB10 and helvB12 (heavier than the original).
