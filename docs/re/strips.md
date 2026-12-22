# 1bpp text pictures

Names, labels and descriptions, also stored as pictures: 1 bit per pixel, 0 = ink, row by row. Tool: `tools/strips.py
sheets OUTDIR`. Layouts are **verified** by reading: every sheet shows clean Japanese.

## File 829: strips of 16 rows
| Group | Offsets | Width | Count | Content |
|---|---|---|---|---|
| class | 0x0-0x6E0 | 88 | 10 | 魔法使い, 剣士, ヒーラー ..; never drawn |
| stat | 0x6E0-0xCE0 | 64 | 12 | 攻撃力, 防御力, elements, 移動力 |
| user | 0xCE0-0x13A0 | 72 | 12 | who can equip: names, 全員, 女性のみ, 魔術師以外 |
| spell | 0x13A0-0x4FA0 | 120 | 64 | spells and skills |
| name_wa | 0x4FA0-0x55D0 | 88 | 9 | name + は, subject of "reached level N" and "learned SPELL" (**verified**: `fight_learn`) |
| name | 0x55D0-0x6890 | 80 | 30 | units with names |
| digit | 0x6890-0x6950 | 8 | 12 | digits |
| unit | 0x6950-0xAAF0 | 112 | 75 | enemy units |
| status | 0xAAF0-0xADF0 | 32 | 12 | 正常, 気絶, 毒化 .. |
| item | 0xADF0-0x14C60 | 120 | 169 | items; 0x3A0 zero bytes follow |

## Whole files
| Group | Files | Size | Content |
|---|---|---|---|
| itemdesc | 830-1007 | 288 x 64 | item descriptions |
| spelldesc | 1008-1073 | 288 x 64 | spell descriptions |
| unitdesc | 1074-1147 | 288 x 64 | unit descriptions |
| day | 1151-1168 | 256 x 64 | day cards: １日目「仕事をください」 .. １７日目「時を視る者」 |
| stage | 1169 | 152 x 16, 75 strips | stage titles on the save and load screens (**verified**: `menu_load`) |

Drawing: `FUN_801ad230` calls `FUN_8017b13c` (**verified** in the decompilation). Strip width is a parameter of the
call sites, so wider English names mean changing callers and screens; status (32 px) is the tightest. Limits and the
screens that show each group: `boxes.md`.

## Encoded text
The only character-coded Japanese on the disc (**verified** by a Shift-JIS scan of the EXE): the memory card title at
0x801CBA8C, ファーランドサーガ　時の道標　セーブデータ１　ステージ００. The game writes the two numbers into it
(**verified**: `FUN_801ba830`; the build moves their offsets, `boxes.md`). The card's file name is `BISLPS-01903FLSAGA20`; keep it.
