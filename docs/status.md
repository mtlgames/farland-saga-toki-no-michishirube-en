# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 5. Engine spike and marker build, not started. Setup, recon, the debug tool, the identity build and the
  extraction (phases 0-4) done 2026-12-22.
- **Done:** recon in `docs/re/` (archive, dialogue, event scripts, 1bpp text, graphics survey) with a decoder in `tools/`
  for each format; repo wired (hooks, `rom.sha1`, `tools/sk.py`), tools fetched; debug tool (`docs/debug.md`): 171
  scenes, each proven by game RAM and a shot in `work/states/`: every chapter opening, all 32 battles, menus, towns,
  shops, ending, staff roll, game over. All text read into `script/` (3,424 entries, about 56,000 characters without
  repeats): `docs/re/text.md`.
- **Known so far:**
  - Identity: `tests/test_rom.py` repacks `work/tree/` and compares it with the dump byte for byte (2 s, in the
    pre-commit check). So the build must insert into a copy and never edit `work/tree/`. The test covers the disc
    image only: no tool rewrites the archive's directory, because every text picture fits its old place.
  - The disc holds three files in `work/tree/`: `SYSTEM.CNF`, `SLPS_019.03` (the EXE, 407,552 bytes) and `FS2_FILE.DAT`
    (244,678,656 bytes, all game data; its directory is in the EXE).
  - **All text is pictures**, dialogue included; the only encoded string is the memory card title. 2,660 messages
    (2,517 distinct pictures), each 196 x 48 pixels with a reveal time per cell and a voice clip. English can be drawn
    into the pictures by the build, so dialogue needs no text engine.
  - `tests/test_script.py` redraws every picture from its Japanese and compares it with the disc. It also fails if a
    `jp`, `speaker` or `dup` in `script/` is edited by hand: change `tbl/` and run `tools/extract.py`.
  - `script/` has no `max` widths yet; phase 5 measures the boxes and adds them.
  - The debug tool's string viewer (`msg_<first>_<last>`) shows any message in the game's box. Skill and enemy names
    have no viewer yet; build one before phase 8.
  - 1bpp strips hold names and descriptions; their widths are fixed by the calling code (status names: 32 px).
  - No earlier translation patch or character guide turned up in two web searches.
  - 38 MB at the end of the archive is probably free (`docs/re/archive.md`); not proven.
  - Title screen (graphics): FARLAND SAGA is already English, 時の道標 (furigana みちしるべ) is not. Its menu:
    はじめから, つづきから. The poem before the staff roll and the staff roll itself are Japanese pictures too.
- **Next:** phase 5: choose a proportional English font, draw it into the dialogue pictures (cell count and reveal times
  too) and the strips, build a marker ROM with every id, measure each text group's box in the game (`boxes.py`), and
  decide where strips need wider windows.
- **Open bugs:** none.
- **Waiting on the user:**
  - Keyboard input in the emulator's window is not verified (unattended run); scripted input is.
