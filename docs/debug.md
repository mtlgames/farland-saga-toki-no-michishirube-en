# Debug tool

Boots cold, starts a new game and runs a short event script of our own, so every scene is entered the way the game does.
`tools/debug/warp.lua` is the engine, `tools/debug/scenes.lua` the scenes, `tools/debug/scenes.tsv` the list to prove.

```
bash tools/debug/try.sh 9000 "battle_1_6 menu_items"      # some scenes in parallel; shots and logs in work/qa/warp/<scene>/
bash tools/debug/sheet.sh "battle_1_6 menu_items" 4       # their last frames on work/qa/warp/sheet.png
python -X utf8 tools/sk.py scene_states.py regen tools/debug/scenes.tsv --rom build/farland-saga_en.cue --warp tools/debug/warp.lua --out work/states --jobs 8 --frames 9000
```

The last one proves all scenes (about 4 minutes) and writes a state and a shot of each to `work/states/`. A run stops as
soon as its scene is proven. `ROM=build/farland-saga_en.cue` makes `try.sh` use the build; its default is the dump.

## Scenes

- `ch0`-`ch17` (first line, or the town where the chapter opens there), `battle_<chapter>_<event>` (player's first turn).
- `menu_*`, `fight_*` (skill, level up, enemy's attack), `town_*`, `shop_*`, `title*`.
- `goal_1`-`16`, `day_1`-`18`, `picture_0`-`22`, `screen_*`, `ending`, `poem`, `credits`.

Names that need no entry in the list:

- `ev_<chapter>_<event>`: any event. With `--var AUTO=1` it goes on by itself.
- `msg_<first>_<last>`: **string viewer**. Every message in that range in the game's box with its real speaker, one shot
  each (`m<id>.png`). Blocks of 60 work.
- `keys_<route>`: any menu of the map, from a late battle with full bags. `keys_cross-down2-circle-wait3`: button, times;
  `wait` in seconds. Also `town_<3-6>_<route>`, `shopkeys_<ids>_<route>`, `fight_<route>`, `title_<route>`.
- `shop_<id>_<id>..`: a shop with any items; moving down the list shows each description.
- `raw_<op>_<arg>..`: any script ops, decimal (`docs/re/events.md`).
- `view_<group>_<first>_<last>`: **strip viewer**, needs `--debugger`. The game's own list or page shows the strips or
  descriptions first..last of a group (`docs/re/strips.md`) instead of its own, one more at each button press.

Options, each `--var NAME=1`: `GOD` (party stays at full HP and MP), `AUTO`, `VOICE` (voices stay on), `TRACE` (logs mode,
state and every file read: the way to find a proof for a new scene).

## Tour

The QA of a build: every scene of the list, every message and every strip, on the English disc and the scenes on the
original. Cold boots only.

```
python -X utf8 tools/tour.py run          # English disc -> work/qa/cover/en/<scene>/; what already ran on this disc is skipped
python -X utf8 tools/tour.py run --jp     # the original, for the reviewers' pairs; once is enough
python -X utf8 tools/tour.py run NAME ..  # some scenes again, after a change in scenes.lua
python -X utf8 tools/tour.py check        # all ran on this disc; every message, name and description whole on the screen
python -X utf8 tools/tour.py sheets       # work/qa/tour/*.png for the reviewers, work/qa/tour_jp/ beside it
```

- With `--debugger`, `tools/debug/drawn.lua` logs each strip and menu label where the game draws it (three functions draw
  them all) and `tools/cover.py` looks for exactly those pixels in the shots. It found a label under an icon.
- Coverage: `tools/cover.py strings build/strings.tsv`, then `textcover.py` (`docs/status.json`, phase 8). Names,
  descriptions, menu labels (`menu:n` in files 827 and 828, `card:n` in 1201) and redrawn files (`file:n`) count.
- The machine's emulator slots are shared with other projects: a full run takes 10 to 30 minutes. Start it detached.
- `stress_*` scenes: the longest names and the largest numbers in every menu.

## Playtest

`docs/playtester-brief.md` is the brief. `play.py` sessions start from `ch<n>` or `battle_*` states **made on the build under
test** (`scene_states.py regen` with only those rows, into `work/playtest/states/`): a state from an older build shows the
Japanese that build still had. `tools/debug/cheat.lua` makes fights short; a call that starts with `select` leaves one enemy.

## Know this

- Load is greyed out until the card holds a save; `menu_load` saves first.
- The proof byte 0x8000FFF0 is written by `warp.lua` after the scene's own check of game RAM (`want`) has held.
- Not reached: battle quotes on special pairs of units (use `ev_*` or `msg_*`) and a win by play.
- Names of enemies and skills have no viewer yet; `docs/re/strips.md` has their pictures. `enemy_hover`, `enemy_info`,
  `enemy_text`, `fight_learn` and `item_got` show their boxes with one example each.
- Button names are `triangle`, `square`, `circle`, `cross`; an unknown one (`l1`) ends the run without a shot.
