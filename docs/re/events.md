# Event scripts

Decoder: `tools/events.py` (op names, argument counts). Test: `tests/test_formats.py` walks every event of every chapter
and checks the messages found against the message table. **Verified** also by `tools/debug/warp.lua`, which runs scripts
of our own through the game's interpreter.

## Format

- Files 309-326 = chapter 0-17. Words are 16-bit **big-endian**. The first 0xC0 words are byte offsets of events
  0-0xBF, 0 = no event. Chapter 0 holds the opening and the events all chapters share.
- An event is a list of ops: one word op, then its arguments. Op 0 is followed by a sub-op word. `FFFF` ends the event.
- `FUN_8017bfe8(chapter, event)` starts one, `FUN_8017e4b8` runs one op through the table at 0x801C4D4C.

| Op | Meaning |
|---|---|
| 04, 05 `character [expression]` | portrait of the top or bottom box; character 0 closes that box |
| 3D `n` | nameplate picture 4277 + n for characters without a portrait (character 14) |
| 06 `id` | message, in the box opened last. No script uses 2177, 3021, 3138, 3139, 5171 and 15097, so their speakers are unknown |
| 0A, 0B `n` | map, placement of units |
| 27, 28, 2C / 29, 2A | compare / set, add story variables. Variable 0 is the day; events 2:0 to 17:0 add 1 to it |
| 31 `ids.. 0` | shop with these items |
| 32 `n fade`, 34 `n` | still picture; animated picture (32 = the poem after the last battle and the staff roll) |
| 36 | town map; sub-op 04 `place 1` opens a place |
| 3B `stage n` | stage title for saves; n not 0 also shows a day card. The card follows the stage number (file 1150 + n) |
| 3C `chapter event` | go to an event |
| 3E `n` | goal of the battle, n = 1-16 |

`tools/events.py messages` lists every message with its event, speaker, expression and nameplate: use it as context when
translating.

## RAM

GP = 0x801CBAC8. All **verified** by the scenes in `tools/debug/scenes.tsv`; `warp.lua` has the names.

| Address | What |
|---|---|
| GP+0x0E | mode: 1 map or battle, 2 attack, 3 spell or item effect, 4 event, 8 full-screen picture, 9 town |
| GP+0x190, +0x1DE | chapter, word index of the interpreter |
| GP+0x1C0 | text: 3 = waits for a button |
| GP+0x1BC, +0x1F8 | 1 = a goal card waits, its number |
| GP+0x3FE | in mode 1: 0 player's turn, 1 choose a cell, 2 direction, 3 skill target, 4 item target, 5 level up |
| GP+0x44A, +0x44C | cell of the window opened last |
| 0x801CBEE4 | money |
| 0x801CF168 | story variables |
| 0x801E7F18 | bag: 20 slots of item id, count |
| 0x801E9288 | item table, 0x24 bytes each (file 753 at 0x1314); type at +0x1A: 3 = goes in the bag, below 3 = equipment |
| 0x801EB310 | units, 0x7C bytes each, 10 for the party, then enemies |

Unit: +0 id, +2 class, +4 level, +6 facing, +8 x, +0xC y, +0x14 four equipped items (**guess**; the first is the weapon),
+0x1C four carried items, +0x24 max HP, +0x26 HP, +0x28 max MP, +0x2A MP, +0x2C experience (100 per level), +0x38 skills.
