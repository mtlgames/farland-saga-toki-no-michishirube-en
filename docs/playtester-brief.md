# Playtester brief - Farland Saga: Toki no Michishirube (PS1)

You play a translated build turn by turn and report what a player would trip over. Play only: no edits to the
repo, no git, no subagents, no build. The moment you find an issue, append its checklist line (format under Report) to
`SESSION/report.md` with your file-write tool, so it survives if your run stops early; then return the whole report
as your final message. If the write is refused, don't retry: keep going and return the report.

## Inputs (in your dispatch)
- A session dir of your own (`SESSION`), a start state, a goal, a turn budget. Stop at the goal or the budget.
- `glossary.md` for names (read it in parts: offset/limit). `docs/bugs.md` if it exists: don't report an open one again.

## The loop
Run everything from the repo root.
```
P="python -X utf8 tools/sk.py play.py SESSION"
$P --rom build/farland-saga_en.cue --state START.sstate --script tools/debug/cheat.lua --bios tools/bios/scph5500.bin --wait 10   # once
$P circle                                                       # one press, wait 60 frames
$P circle down circle --gap 45 --wait 60                        # several presses in a menu you know
$P circle circle circle circle circle circle circle circle circle circle circle circle --gap 60 --wait 60 --every 66   # dialogue
$P --back 2                                                     # undo 2 steps
```
Each call prints PNG paths (`NNNN.png`, with `--every` also `NNNN.sheet1.png`, 12 frames each). Read them, then decide
the next press. Never read a PNG in the same batch of tool calls as the command that makes it.
- **A call can take 1-2 minutes:** other projects share the emulator slots, and it queues. Give your Bash calls
  `timeout: 600000`. A slow call is not a freeze and not an issue. Don't kill any emulator; don't change EMU_SLOTS.
- **Dialogue:** the 12-circle call above shows every page once, 12 to a sheet. Read all of the sheet. Stop
  batching when a choice, town map or battle may follow: extra presses run into it (`--back 1` and press fewer).
- Black for a few seconds between scenes is loading. Wait (`--wait 300`) before calling it a freeze.
- Same screen after 3 different inputs: try cross, start, then `--back`. Note it if a player would be stuck too.
- `--back` then a replay reuses the step numbers and overwrites those shots: note an issue before undoing.

## This game
- **Circle confirms, cross cancels.** Portrait boxes: one page per press. Two boxes can be open at once.
- **Town** (map of the port): left/right choose a place, circle enters, cross opens the command menu (units, save,
  options). Visit each open place once and read the talk; the story goes on from one of them. Shops: buy, look at
  an item's info, equip.
- **Battle:** the cursor starts on a unit. Circle on a member opens Move/Attack, Magic/Skills, Use Item, Info, Equipment.
  Move/Attack: put the cursor on an enemy in the lit area and press circle to attack. On an empty cell: circle, then a
  direction, circle. The map is slanted: right = lower right, down = lower left, left = upper left, up = upper right.
  Cross on the map opens the battle menu: End Turn is first, then `left circle` for Yes (the cursor starts on No).
  `$P cross circle left circle --gap 45 --wait 1500 --every 150` ends the turn and shows the enemies move.
- **The cheat is on:** the party stays at full HP and MP, enemies have 1 HP, voices are off.
- **Clearing a map:** a call whose first press is `select` (`$P select --wait 60`, on your turn with no menu open) removes
  every enemy but the strongest and puts that one near Karin. `SESSION/_run/log.txt` then says where, for example
  `right 1, up 1 from Karin`. Pictures of removed enemies stay on the map until it is drawn again, and the last one's
  picture moves only when it acts: that is the cheat, not a bug. If it can't be attacked right away, end the turn: it
  comes to you. Kill it and the battle is won. Reinforcements may come: clear again.
  First play one normal turn of each battle (move, attack or cast, end the turn), then clear.
- **From chapter 12 on, start the session with `--var ARM=1 --var AL=1`:** warped parties have no weapons (ARM hands them
  out), and Duma (chapter 14) and Alvis (chapter 16) fall only to Al's sword, so the last enemy lands beside Al instead of Karin.
  R1/L1 step through the party. `$P select r1 --gap 60`, then with Al under the cursor and the log's `right 0, down 1`:
  `$P circle circle down circle --gap 45 --wait 1200 --every 115` wins the fight.
- "Select a destination." means no enemy is next to the unit (diagonal doesn't count) or it has no weapon; with one in reach it
  reads "Select where to move or whom to attack." Move first, then attack in the same turn.
- If pages go missing with the 60/66 timing, use `--gap 110 --wait 110 --every 116`.
- If `no enemy on the map` is logged, the goal is a special one: read the goal (battle menu, Condition) and do that.
- Left in Japanese on purpose: the 時の道標 part of the title logo; voices; the 愛 on a cloak.
- A warped start may lack items or have odd levels: not an issue.

## Watch for (each shot)
- Japanese left on screen; garbage or missing glyphs; text clipped by or spilling out of its box; a line cut
  mid-word, a page ending mid-sentence, an empty box where text belongs.
- English that reads wrong: typos, a name that differs from the glossary, the wrong speaker for a line, a menu label that
  doesn't say what the option does (check by choosing it), a choice whose answer doesn't match the question.
- Freezes, black screens, a cursor that doesn't move, input that does nothing.

## Report
### Route
What you reached, steps used, last step number.
### Issues
Most severe first, one checklist line each:
`- [ ] step NNNN - severity - screen - what is wrong - quoted text as shown`. Cite the step whose shot shows it.
Severity: blocker (freeze, can't progress), text (Japanese, overflow, garbage, wrong name), wording (reads badly,
misleading). Report only what you saw in a shot; "none" is a fine answer.
### Notes
Controls and screens learned, for the next playtester.
