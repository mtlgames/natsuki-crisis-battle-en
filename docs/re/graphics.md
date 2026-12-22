# Graphics text survey

Every tile-drawn Japanese element. Found by a tour (all menus, all 26 cutscenes, a lost fight in each mode, continue, game over, staff roll)
and a static sweep: all 222 unpacked blocks and the raw tile ranges as 4bpp sheets, the text-like blocks also as 2bpp.
Phase 6 redraws these; update State per row. Ruling D5: translate all.

| # | Japanese | Meaning | Where shown | Source | Loader | State |
|---|---|---|---|---|---|---|
| G1 | なつきクライシスバトル logo | Natsuki Crisis Battle | title, zoomed in with mode 7, attract | block `150000` (4bpp, holds the English subtitle too) | `$C2:081B` | JP |
| G2 | the same logo as a slanted watermark | Natsuki Crisis Battle | background of option, password, EDIT, continue, VS card | block `166760` (2bpp, shared with the "Character"/"Stage"/"Hyaku" patterns), map block `203054` | see `lz.py list` | JP |
| G3 | 一二三 本目 延長 はじめ!! | Round 1/2/3, Overtime, Begin!! | round start | raw `0704A8`, 0x900, 16x16 4bpp sprites | `$C0:D5FF` -> VRAM `$7000` | JP |
| G4 | なつき リナ ビガロ 柳澤 本堂 遠藤 次男 神取 + 勝ち 負け 引わけ しかも ぼろ !! | names; win, loss, draw, "and a crushing ..." | end of round ("なつき 負け") | raw `07163E`, 0x1260, 16x16 4bpp sprites | `$C0:D6AD-D725` | JP |
| G5 | かまえて はじめ!! | Ready, Begin!! | HYAKU fight start | raw `085DE0`, 0x420, sprites | `$C0:D743` -> `$7000` | JP |
| G6 | 一..九 十 百 人 抜き | "n in a row" (number of opponents beaten) | HYAKU, after every win (scenes `hyaku_*`) | raw `07F872` 0x400 + `07FC72` 0x380, sprites | `$C0:D773`, `$C0:D7A3` | JP |
| G7 | なつき リナ 柳澤 ビガロー 本堂 遠藤 次男 神取 門下生 | names; 門下生 = disciple (HYAKU opponent) | fight HUD, under the life bars | block `070020` (2bpp); tile list per character `$C0:D2BB`, 8 bytes each | `$C0:D25B` | JP |
| G8 | START おして, はやくっ, はやく!! | Press START, Hurry!, Hurry!! | continue screen speech bubbles | block `173697` (4bpp sprites) | `$C3:2813` | JP |
| G9 | が〜ん | (shock) | game over, over Natsuki | block `173697` | `$C3:2813` | JP |
| G10 | げぇいむ おうばぁ | Game Over (childish spelling) | game over | block `142EDA` (4bpp) | `$C3:2825` | JP |
| G11 | ©鶴田洋久/集英社, ©ANGEL・集英社1995 | ©Hirohisa Tsuruta/Shueisha, ©Angel/Shueisha 1995 | power-on notice | block `1706AA` (2bpp) | `$C2:0DF4` | JP |
| G12 | 尚弥命 on a hanging banner | "Naoya forever" (lover's vow) | cutscene 3, behind Endo; several angles | block `161452` (4bpp sprites) | `$C2:6CBA` | JP |
| G13 | 使用不可 | Not available | character select with the extra characters unlocked, over Kocho's portrait when he is picked (scene `select_vs_kocho`) | block `143425` (4bpp), near +7400; portrait map `$C2:D33A` (6x6 tiles), entry 11 of the table at `$C2:CFF4` | `$C2:C42A` | JP |
| G14 | ため | Charge (hold the attack) | EDIT, sign held by the bald man on a 溜め step (his END sign is already English) | block `176EF0` (4bpp sprites), second tile row | `$C3:2C19` -> VRAM `$7000` | JP |

Sprite rows G3-G6: the layout that places the glyphs (which 16x16 cells, where) is **not decoded yet**; G3, G4 and G5 were seen on
screen, and the DMA of G5 was logged. English words need new layouts, not only new glyphs. 0x900 bytes = 18 cells, so watch the VRAM budget.

Seen and already English: title menu, option, password, character/stage select, EDIT panel, HYAKU LED board, HUD (1P, COM, PUSH START),
CONTINUE?, BONUS/TIME/LIFE result letters (`07263E`), END sign, staff roll, hidden options.

Not text: crowd and dojo art, fighter sprites (`090000-1308FF`, `230000-2625FF`), sound data (`180000-1F6xxx`, `210000-21FFFF`).

**What the survey can miss:** text that reads as noise in a sheet because its tiles are deduplicated. The marker build (phase 5) tour is the cross-check.
