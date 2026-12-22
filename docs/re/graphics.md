# Graphics text survey

How it was made: every file of the archive was decoded and its sheets read by eye, with `ocr_jp.py` as a backstop.
Sprite sheets sample up to 6 frames per file, effects 3. The emulator tour covers boot, attract mode, title, load screen
and the first scenes; battle, shop and ending screens are known from their files only. Dialogue and 1bpp text are in
`dialogue.md` and `strips.md`.

## Formats
- **Tile screen** (**verified**: renders match the title and attract mode), big-endian: u32 width, height in tiles, tile
  bytes, tile offset; 0x200 bytes of palette unless the UI palette (file 752) is used; u16 map; 8x8 8bpp tiles, 16-byte
  aligned. A map entry is tile number * 2. `tools/screens.py`. Large scenes render scrambled past tile 2048 or so: the
  high map bits are not decoded. No text screen is that large.
- **Row-by-row picture** (**verified**, same way): 8bpp, some with 0x200 bytes of palette in front. `screens.py linear`.
- **Sprite** (**verified** by rendering), little-endian: frame count at +4, frame table at the offset in +0x10, tiles at
  the offset in +0x1C; a frame is height, width in tiles, 4 bytes, then u16 tile numbers. `tools/sprites.py`.

## Japanese to redraw
| Screen | Files | Text |
|---|---|---|
| Ending lines | 0-2 | あなたはどこへ行きたいですか？ / 私たちが生きている時間 私たちが生きていた場所 / 現在（いま）のアトラクタへ… |
| Company line | 11 | 企画・開発・販売　株式会社テイジイエル |
| Credits | 23 | whole staff roll, 320 x 1024, © 1997, 1999 |
| Credits, tile version | 12-22 | same roll, © 1997, 1998; **guess**: Saturn leftover, unused |
| Title | 288, 251 | 時の道標 with furigana みちしるべ; FARLAND SAGA is English already |
| Profile cards (attract mode) | 255 アリス, 257 ラディッシュ, 263 アル, 265 サーラ, 268 ルル, 269 ソフィア, 286 カリン | name, sex, age, class, likes, dislikes, background words (家出娘, お気楽, 不幸, 拳, 良母, 元気) |
| Profile cards, second copy | 306 | ルル and ソフィア in one 1024-wide sheet with their pictures; change it together with 268 and 269 |
| Game over 2 | 308 | 天罰 pattern, ゴメンナサイ bubble (307 is English) |
| Victory conditions | 811-826 | スライムを全滅させろ！ .. ソーン・ヴァイスを倒せ！ |
| Menu sheet | 827 | battle, town, shop and title menus in normal and selected state, 16 place names |
| Battle prompts | 828 | 目標を指定してください and others, ターン, ポイントの経験値を手に入れた |
| Status, equip, shop, sell screens | 1170-1185 | labels inside the window art |
| Messages and yes/no boxes | 1186, 1189, 1191-1200, 1203-1205, 1208-1213 | one or two lines each |
| Options | 1187, 1188 | 環境設定 and its rows, normal and selected |
| Experience split | 1190 | バランス配分, 手動配分, 設定終了 |
| Save and load | 1201, 1202 | every memory card message, ロードゲーム, セーブゲーム, 日目, 時間, 分 |
| Title menu | 1206, 1207 | はじめから, つづきから |
| Speaker nameplates | 4278-4302 | 72 px wide, up to 3 lines: コック, ウェイトレス, 船乗り, ゴロツキＡ, ゴロツキＢ, ゴロツキたち, 全員, エリザベス, カシム, ノーラ, サーラ＆アリス＆ラディッシュ, 司会者, ジュリア, 親方, バイパー, 船員, ゴロツキ, サーラ＆ラディッシュ, チンピラＡ, チンピラＢ, 盗賊, 寝不足のゴロツキ, ギルドマスター, サーラの父親, カリン＆アル |

## Left as they are
- 1214-1217: Sega Saturn backup memory notices. **guess**: unreachable on PS1; look for them in the QA tour.
- 791, 799, 807: 愛 on the back of a cloak, part of the character's costume. Redraw only if the user asks.
- Already English: 300, 690 (Farland Saga Episode II), 304 (PRESS START BUTTON), 307, 4191-4201 (LANDING, HP UP!, MISS!).

## Redraws
- `gfx/*.tsv` (one row per label) and `tools/art.py` (cards, ending lines), `tools/gfx_over.py` (game over 2) hold the English; `tools/gfx.py check`
  tests them, `tools/gfx.py preview OUT [N..]` shows original above English. `tools/build.py` draws them; the marker disc
  does not.
- 1201: `FUN_801b5bc0` draws the day of a save as number (column 0x1a), then 日目 (column 0x1d, tile rect 0x2a). The build
  puts the label first, "Day 13" (`COLUMNS` in `tools/gfx.py`). **Verified** in `menu_load`.
- 1178 (buying goods): `FUN_801b2b10` clears and draws the number you own at column 8; `COLUMNS` moves it to 10, behind
  "You own". **Verified** in `shop_goods_amount`.
- 1196, 1197 (level up, new spell): the game draws the name on the first line, then a number (`FUN_801b3c98`, column 7) or
  a spell (`FUN_801b3afc`, column 1). `COLUMNS` moves both behind "reached level" and "learned" on the second line.
  **Verified** in `fight_level_up`, `fight_learn`.
- 288 and 251 (title) keep 時の道標: D9. 1179, 1180 and 1202 are in the range above but hold no Japanese.
- Staff roll: the voice actors use their known romanised names. These staff readings are **guesses** from the kanji:
  伊槻 康弘 Yasuhiro Itsuki, 花折 聡佳 Satoka Hanaori, 岳本 英誠 Eisei Takemoto, 上妻 英明 Hideaki Kozuma, 濱本 円人 Enjin
  Hamamoto, 寸村 真佐夫 Masao Sunmura, 藤原 聡祥 Toshiyoshi Fujiwara, 笠原 智緒 Tomoo Kasahara, 吉田 光孝 Mitsutaka Yoshida.
