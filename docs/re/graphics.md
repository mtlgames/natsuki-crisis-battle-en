# Graphics text survey

Every tile-drawn Japanese element. Found by a tour (all menus, all 26 cutscenes, a lost fight in each mode, continue, game over, staff roll)
and a static sweep: all 222 unpacked blocks and the raw tile ranges as 4bpp sheets, the text-like blocks also as 2bpp.
Phase 6 redraws these; update State per row. Ruling D5: translate all.

| # | Japanese | Meaning | Where shown | Source | Loader | State |
|---|---|---|---|---|---|---|
| G1 | なつきクライシスバトル logo | Natsuki Crisis Battle | title, zoomed in with mode 7, attract | block `150000` (4bpp, holds the English subtitle too) | `$C2:081B` | kept JP (D5: no official English logo exists; the original subtitle reads NATSUKI CRISIS BATTLE) |
| G2 | the same logo as a slanted watermark | Natsuki Crisis Battle | background of option, password, EDIT, continue, VS card | block `166760` (2bpp, shared with the "Character"/"Stage"/"Hyaku" patterns), map block `203054` | see `lz.py list` | kept JP (the same logo, as wallpaper) |
| G3 | 一二三 本目 延長 はじめ!! | Round 1/2/3, Overtime, Begin!! | round start | raw `0704A8`, 0x900, 16x16 4bpp sprites | `$C0:D5FF` -> VRAM `$7000` | EN: ROUND 1-3, EXTRA ROUND, BEGIN!! |
| G4 | なつき リナ ビガロ 柳澤 本堂 遠藤 次男 神取 + 勝ち 負け 引わけ しかも ぼろ !! | names; win, loss, draw, "and a crushing ..." | end of round ("なつき 負け") | raw `07163E`, 0x1260, 16x16 4bpp sprites | `$C0:D6AD-D725` | EN: NATSUKI WINS / LOSES, DRAW, CRUSHING WIN!! |
| G5 | かまえて はじめ!! | Ready, Begin!! | HYAKU fight start | raw `085DE0`, 0x420, sprites | `$C0:D743` -> `$7000` | EN: READY, BEGIN!! |
| G6 | 一..九 十 百 人 抜き | "n in a row" (number of opponents beaten) | HYAKU, after every win (scenes `hyaku_*`) | raw `07F872` 0x400 + `07FC72` 0x380, sprites | `$C0:D773`, `$C0:D7A3` | EN: 99 BEATEN!! |
| G7 | なつき リナ 柳澤 ビガロー 本堂 遠藤 次男 神取 門下生 | names; 門下生 = disciple (HYAKU opponent) | fight HUD, under the life bars | block `070020` (2bpp); tile list per character `$C0:D2BB`, 8 bytes each | `$C0:D25B` | EN: names, Disciple |
| G8 | START おして, はやくっ, はやく!! | Press START, Hurry!, Hurry!! | continue screen speech bubbles | block `173697` (4bpp sprites) | `$C3:2813` | EN: PRESS START, HURRY, HURRY! |
| G9 | が〜ん | (shock) | game over, over Natsuki | block `173697` | `$C3:2813` | EN: NOOO! |
| G10 | げぇいむ おうばぁ | Game Over (childish spelling) | game over | block `142EDA` (4bpp) | `$C3:2825` | EN: GAAME OVAAR |
| G11 | ©鶴田洋久/集英社, ©ANGEL・集英社1995 | ©Hirohisa Tsuruta/Shueisha, ©Angel/Shueisha 1995 | power-on notice | block `1706AA` (2bpp) | `$C2:0DF4` | EN: ©HIROHISA TSURUTA/SHUEISHA, ©ANGEL/SHUEISHA 1995 |
| G12 | 尚弥命 on a hanging banner | "Naoya forever" (lover's vow) | cutscene 3, behind Endo; several angles | block `161452` (4bpp sprites) | `$C2:6CBA` | EN: NAOYA and a heart, read downwards |
| G13 | 使用不可やねん… | Can't use me! (Kansai speech) | character select with the extra characters unlocked, over Kocho's portrait when he is picked (scene `select_vs_kocho`) | block `143425` (4bpp), near +7400; portrait map `$C2:D33A` (6x6 tiles), entry 11 of the table at `$C2:CFF4` | `$C2:C42A` | EN: CAN'T USE ME! |
| G14 | ため | Charge (hold the attack) | EDIT, sign held by the bald man on a 溜め step (his END sign is already English) | block `176EF0` (4bpp sprites), second tile row | `$C3:2C19` -> VRAM `$7000` | EN: CHARGE UP, in two lines (one line can't be centred between the fingers) |

G3-G6 are drawn by `tools/letters.py` + `asm/letters.asm`, G7-G14 by `tools/gfx.py`; `tools/shots.py SCENE..` shows them.

## Sprite lettering (G3-G6) - verified (decoded layouts redraw the original; the English ones were checked in game)

- A layout is a list of 5-byte records: flag (1 = 16x16 sprite, 0 = 8x8), signed x, signed y, tile word; `FF` ends it. 24-bit pointers, read with
  bank `$C1`: round call `$C1:CEFC` (15), result `$C1:CF29` (17), HYAKU `$C1:CF86` (20). Layout number in `$0F77`, x `$0F7A`, y `$0F7C`.
- Tiles go to VRAM `$7000` in 0x400-byte chunks (two rows of 16). The loaders set source `$00`, size `$03`, VMAIN `$05`, VRAM word `$06`.
- Character -> name number: `$C0:DE5B`. The result call had room for all names at once; the English loads only the one it is about.
- Result calls and the HYAKU count stand 46 and 30 pixels higher than in the original (`RESULT_Y`, `hyaku_count`), above raised fists and heads. At the
  original height the longer English covered them, and with that many sprites on one line the game dropped parts of a fighter (CRUSHING WIN!!: Rina's face).
- Names under the life bars (G7): 1P and 2P shared one set of tiles, so a 2P name shorter than its cells stopped short of the edge. The block now holds a
  second copy that ends at the right (`HUD_RIGHT`); `hud_side` in `asm/letters.asm` picks it for 2P.
- HYAKU count: digits at `$0F7F` (units), `$0F80`, `$0F81`; drawn at `$C0:E060-E122`.

Seen and already English: title menu, option, password, character/stage select, EDIT panel, HYAKU LED board, HUD (1P, COM, PUSH START),
CONTINUE?, BONUS/TIME/LIFE result letters (`07263E`), END sign, staff roll, hidden options.

Not text: crowd and dojo art, fighter sprites (`090000-1308FF`, `230000-2625FF`), sound data (`180000-1F6xxx`, `210000-21FFFF`).

**What the survey can miss:** text that reads as noise in a sheet because its tiles are deduplicated. The marker build (phase 5) tour is the cross-check.
