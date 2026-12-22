# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 8. QA in the emulator, not started. Phases 0-7 done 2026-12-22.
- **Done:** recon in `docs/re/` with a decoder in `tools/` for each format; debug tool (`docs/debug.md`), 176 scenes; all
  3,424 texts translated, reviewed by batch and by chapter, fixes re-reviewed; 98 pictures redrawn
  (`docs/re/graphics.md`, Redraws). `tools/build.py` puts all of it on the disc.
- **Known so far:**
  - **All text is pictures**; the build draws English into them. No engine change was needed, only five bytes in the
    EXE: the digits of the save title and the day on the load screen.
  - Limits: `docs/boxes.tsv` (pixels per line, lines). `python -X utf8 tools/insert.py check` tests all English; the
    pre-commit check runs it too. A dialogue message holds about 120 letters in 3 lines; lines break by themselves.
  - Change English with `python -X utf8 tools/batches.py fix FILE --since none` (id, tab, English). After any change to a
    `script/ch*.json`, run `tools/batches.py chapters`, `qa_gate.py init` and a new verdict for that chapter, or the phase
    6 check fails (`work/qa/story/`, not in git).
  - `tools/review.py batches|story NAME ..` runs the review agent (D8), about a minute per file, five at a time.
  - The build reports 3379 of 3414 texts in English: the other 35 hold only `#` or nothing. `class.json` is never drawn.
  - Entries with `dup` take the English of the message they name unless they have their own.
  - `tools/seen.py` compares the string viewer's shots with the drawn pictures: all 2,654 messages an event shows matched
    on the marker disc. Use it without `--marker` on the English build in phase 8.
  - `tools/debug/boxshots.sh` retakes the shots `boxes.tsv` names (3 minutes; `work/` is not in git).
  - The build must never edit `work/tree/`: `tests/test_rom.py` repacks it and compares it with the dump.
  - `tests/test_script.py` fails if a `jp`, `speaker`, `box` or `dup` in `script/` is edited by hand: change `tbl/` or
    `tools/extract.py` and run that.
  - 16 scenes of the English build looked right in the emulator (title menu, options, status, equipment, shop, town, level
    up, spell learned, item, goal, day card, staff roll, save, load). No scene for the second game-over screen (308) yet:
    seen as a preview only.
  - `tests/test_build.py` builds the English disc and compares it with the dump sector by sector. It does the job of
    `romdiff.py`, on the finished image: no byte changes that the build did not log, every text picture holds its English
    (the 35 without English hold only `#`), every redrawn picture is there. It caught a stray byte, a skipped text and
    skipped pictures when they were planted.
  - `tools/gfx.py check` (also run by the tests) fails when a stroke of the Japanese is left touching a row's box. It
    covers `gfx/*.tsv` only: the 13 pictures of `art.py` and `gfx_over.py` were compared by eye. The phase 7 review found
    10 such rows, the check one more ("Leave"); all are fixed, `menu_load` and `menu_saved` reshot.
  - The load screen says "Day 13", not "13 days": `DAY` in `tools/gfx.py` moves two columns in the EXE.
  - `tools/check.py` runs the lint and each test file side by side (about 25 s) and prints the output of what failed.
- **Next:** phase 8, the QA tour: contact sheets, `tools/seen.py` on the English build, verdicts by the review agent, and
  its check in `status.json` (still the template's). Left from the phase 7 review, all minor:
  - "Weapon" (`gfx/ui.tsv:198`, scene `menu_equipment`) touches the frame of its slot.
  - The glossary's Avoid spellings are not checked in `gfx/*.tsv`; `batches.py lint` reads only `script/`.
  - `test_events_decode` skips without `work/files/` (`tools/archive.py unpack`).
  - Not seen in game yet: files 11, 1171 and 1190 (experience split, no scene in `scenes.tsv`).
- **Open bugs:** none.
- **Waiting on the user:**
  - Keyboard input in the emulator's window is not verified (unattended run); scripted input is.
  - The title logo keeps 時の道標 (D9, from D5). Say so if you want an English subtitle there.
  - Some staff names in the credits are guessed readings (`docs/re/graphics.md`, Redraws).
