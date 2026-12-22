# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 6. Translate, not started. Setup, recon, the debug tool, the identity build, the extraction and the marker
  build (phases 0-5) done 2026-12-22.
- **Done:** recon in `docs/re/` with a decoder in `tools/` for each format; debug tool (`docs/debug.md`), 176 scenes; all
  text read into `script/` (3,424 entries, about 56,000 characters without repeats, `docs/re/text.md`); English font and
  insertion (`docs/re/boxes.md`): `tools/build.py` draws whatever `en` holds and leaves the rest Japanese.
- **Known so far:**
  - **All text is pictures**; the build draws English into them. No engine change was needed, only three offsets in the
    EXE for the digits of the save title.
  - Limits: `docs/boxes.tsv` (pixels per line, lines). `python -X utf8 tools/insert.py check` tests all English; the
    pre-commit check runs it too. A dialogue message holds about 120 letters in 3 lines; lines break by themselves.
  - Tight boxes: `status` 31 px and `stat` 44 px. Whole words that fit are listed in `docs/re/boxes.md`.
  - `name` is also the green nameplate, hence 70 px.
  - `save:0` needs `#` (save number) and `@@` (stage): `Farland Saga Save # Stage @@` works.
  - Entries with `dup` take the English of the message they name; translate only that one unless the scene differs.
  - `class.json` is never drawn: skip it or fill it for completeness; no check reads it.
  - `tools/seen.py` compares the string viewer's shots with the drawn pictures: all 2,654 messages an event shows matched
    on the marker disc. Use it without `--marker` on the English build in phase 8.
  - `tools/debug/boxshots.sh` retakes the shots `boxes.tsv` names (3 minutes; `work/` is not in git).
  - The build must never edit `work/tree/`: `tests/test_rom.py` repacks it and compares it with the dump.
  - `tests/test_script.py` fails if a `jp`, `speaker`, `box` or `dup` in `script/` is edited by hand: change `tbl/` or
    `tools/extract.py` and run that.
  - No earlier translation patch or character guide turned up in two web searches.
  - Title screen (graphics): FARLAND SAGA is already English, 時の道標 (furigana みちしるべ) is not. Its menu:
    はじめから, つづきから. The poem before the staff roll and the staff roll itself are Japanese pictures too.
- **Next:** phase 6: glossary, `tools/batches.py`, parallel translators, reviewers and the story pass; beside them the
  redraws of every row in `docs/re/graphics.md`. The boxes "reached level N", "learned SPELL" and "got ITEM" are half
  strip, half graphics (files 1192, 1196, 1197): word both halves together, since the name comes first.
- **Open bugs:** none.
- **Waiting on the user:**
  - Keyboard input in the emulator's window is not verified (unattended run); scripted input is.
