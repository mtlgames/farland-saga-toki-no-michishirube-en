# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 9. Release, done 2026-12-23. All phases passed. v1.0 published 2026-12-25 (D10), then `tools/clean.py --yes`
  (D11): `build/`, the emulator, armips, xdelta3 and most of `work/` are gone. To work again: refetch the tools
  (AGENTS.md, Paths), then run `tools/build.py`, which unpacks the disc. Phase checks that read deleted `work/` files
  (tour, cover, playtest) need those runs again.
- **Done:** recon in `docs/re/` with a decoder in `tools/` for each format; debug tool (`docs/debug.md`), 319 scenes; all
  3,424 texts translated, reviewed by batch and by chapter, fixes re-reviewed; 98 pictures redrawn
  (`docs/re/graphics.md`, Redraws). `tools/build.py` puts all of it on the disc. Phase 8: every scene toured in the
  emulator, 462 sheets with a verdict, all `ok`.
- **Known so far:**
  - **All text is pictures**; the build draws English into them. No engine change was needed, only nine bytes in the
    EXE: the digits of the save title, and `COLUMNS` in `tools/gfx.py` (day, items owned, new spell, new level).
  - Limits: `docs/boxes.tsv` (pixels per line, lines). `python -X utf8 tools/insert.py check` tests all English; the
    pre-commit check runs it too. A dialogue message holds about 120 letters in 3 lines; lines break by themselves.
  - Change English with `python -X utf8 tools/batches.py fix FILE --since none` (id, tab, English). After any change to a
    `script/ch*.json`, run `tools/batches.py chapters`, `qa_gate.py init` and a new verdict for that chapter, or the phase
    6 check fails (`work/qa/story/`, not in git).
  - `tools/review.py batches|story NAME ..` runs the review agent (D8), about a minute per file, five at a time.
  - The build reports 3379 of 3414 texts in English: the other 35 hold only `#` or nothing. `class.json` is never drawn.
  - Entries with `dup` take the English of the message they name unless they have their own.
  - **QA tour** (`docs/debug.md`, Tour): `tools/tour.py run` re-runs only the scenes whose inputs changed (all of them after
    a change to the EXE: about 12 minutes), `check` finds all 2,654 messages and 696 strips whole on the screen, `sheets`
    makes the contact sheets. Then `qa_gate.py init .. --glob "*.png" --build build/farland-saga_en.bin`, `todo`, `vqa.py`
    with `--jp work/qa/tour_jp --passes 2`. `scenes.lua` is not an input: name a scene to run it again after editing it.
  - `work/qa/verdicts/ruled.tsv` overrules 12 flags of the reviewer, each with its evidence (mostly the original doing the
    same). `docs/text_unshown.tsv` lists the 25 texts nothing in the game shows, with the reason.
  - `tools/debug/boxshots.sh` retakes the shots `boxes.tsv` names (3 minutes; `work/` is not in git).
  - The build must never edit `work/tree/`: `tests/test_rom.py` repacks it and compares it with the dump.
  - `tests/test_script.py` fails if a `jp`, `speaker`, `box` or `dup` in `script/` is edited by hand: change `tbl/` or
    `tools/extract.py` and run that.
  - `tests/test_build.py` builds the English disc and compares it with the dump sector by sector. It does the job of
    `romdiff.py`, on the finished image: no byte changes that the build did not log, every text picture holds its English
    (the 35 without English hold only `#`), every redrawn picture is there. It caught a stray byte, a skipped text and
    skipped pictures when they were planted.
  - `tools/gfx.py check` (also run by the tests) fails when a stroke of the Japanese is left touching a row's box. It
    covers `gfx/*.tsv` only: the 13 pictures of `art.py` and `gfx_over.py` were compared by eye. The phase 7 review found
    10 such rows, the check one more ("Leave"); all are fixed, `menu_load` and `menu_saved` reshot.
  - Status words must fit 30 px with one free on the left: 正常 is "Fine", 凍結 "Iced", 透明 "Veiled".
  - `tools/check.py` runs the lint and each test file side by side (about 25 s) and prints the output of what failed.
  - **Playtest** (`docs/bugs.md`): agents played every chapter with the cheat on, from chapter starts or carried over. 15 lines
    and the gap in "Al!" were fixed and toured again. The last rebuild came after the playtest; it changed text only.
  - `tools/release.py --version 1.0 --force` runs every gate, then patch, re-apply, audit, zip (2 to 4 minutes). The zip's
    README is `docs/zip/README.md`. A new version: change the number in `docs/status.json` only if the harness should check it.
  - A savestate from an older build shows Japanese that is long gone (はい/いいえ, ターン). Make new ones before judging a shot.
- **Next:** player bug reports (GitHub issues). A new release is the user's call. Minor, left over:
  - The glossary's Avoid spellings are not checked in `gfx/*.tsv`; `batches.py lint` reads only `script/`.
  - `test_events_decode` skips without `work/files/` (`tools/archive.py unpack`).
  - The story reviewer's minor wording ideas are in `work/qa/story/reports/` (not in git); none is an error.
- **Open bugs:** none.
- **Waiting on the user:**
  - Keyboard input in the emulator's window is not verified (unattended run); scripted input is.
  - The title logo keeps 時の道標 (D9, from D5). Say so if you want an English subtitle there.
  - Some staff names in the credits are guessed readings (`docs/re/graphics.md`, Redraws).
