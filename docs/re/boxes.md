# English in the boxes

How the build draws English and how wide each box is. Tool: `tools/insert.py`; font: `tbl/font_en.txt` through
`tools/font.py`. Limits: `docs/boxes.tsv`, the only place that holds them. **Verified** on the marker disc
(`tools/build.py --marker`), where every text is its id and lines that fill the box to its last pixel, ending in `|`.

## Dialogue
- No engine change: the build draws 3 lines of 194 px, about 40 letters each, so about 120 a message. The longest
  Japanese message has 42 characters.
- Lines break by themselves in the build; a newline in `en` is a forced break.
- The count of cells and their start times are rewritten so that the share of the text shown at any moment stays that of
  the Japanese (`insert.timing`). Cells without ink take no time.
- `tools/seen.py --marker` compared the string viewer's shot of every message with the drawn picture: all 2,654 that an
  event shows are equal. The text stands at 28,168 (bottom box), 100,24 (top) or 100,168 (bottom with a nameplate).

## Strips
Strips are laid over the window (ink and shadow only), so the limit is the next thing drawn on the row, not the frame.
- `status`: 32 px, then LV. Whole words that fit in 31 px: Normal 31, Poison 30, Asleep 30, Charm 29, Frozen 31, Silent
  25, Hidden 31, Haste 26, Float 22, Numb 25, Stone 27, Dazed 28. `python -X utf8 tools/insert.py check` tells.
- `stat`: `FUN_801ade54` puts a two-digit number 48 px behind the label and the next label right behind that. It draws
  only the first five strips; the elements are icons.
- `name`: also the green nameplate of speakers without a portrait, cut off after 72 px.
- `unitclass`: the units 0-6, 37 and 62 are classes of party members, shown in the panel beside every menu (80 px).
  `unit`: all others, enemies.
- `class`: no code reads these ten strips (every use of the strip file's pointer adds another offset), so the build
  leaves them alone and `insert.UNDRAWN` keeps them out of the checks.
- Descriptions: 4 lines; the page cursor covers the end of the last one, so all lines stop at 272 px.
- `day`: drawn at double size with rounded corners.

## Save title
`FUN_801ba830` writes the number of the save and the stage into the title at fixed offsets. The build moves those three
offsets, so the English title can put `#` (save) and `@@` (stage) anywhere in 29 characters. **Verified**: the memory card
written by `menu_load` holds `Farland Saga Save 1 Stage 53`.

## Scenes that show each box
| Group | Scene |
|---|---|
| dialogue, name as nameplate | `msg_1001_1006` |
| stat, user, itemdesc, item | `menu_equipment_info`, `item_got` |
| spell, spelldesc, unitclass, status | `menu_skills`, `menu_stats` |
| name_wa, spell | `fight_level_up`, `fight_learn` |
| unit, unitdesc | `enemy_hover`, `enemy_info`, `enemy_text` |
| day, stage | `day_1`-`18`, `menu_load` |
