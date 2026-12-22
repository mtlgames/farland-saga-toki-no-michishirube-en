# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 3. Identity build, not started. Setup, recon and the debug tool (phases 0-2) done 2026-12-22.
- **Done:** recon in `docs/re/` (archive, dialogue, event scripts, 1bpp text, graphics survey) with a decoder in `tools/`
  for each format; repo wired (hooks, `rom.sha1`, `tools/sk.py`), tools fetched; debug tool (`docs/debug.md`): 171
  scenes, each proven by game RAM and a shot in `work/states/`: every chapter opening, all 32 battles, menus, towns,
  shops, ending, staff roll, game over.
- **Known so far:**
  - `tools/build.py` unpacks and repacks with no edits; the result has the dump's SHA-1. Phase 3 only has to turn that
    comparison into a test.
  - The disc holds three files in `work/tree/`: `SYSTEM.CNF`, `SLPS_019.03` (the EXE, 407,552 bytes) and `FS2_FILE.DAT`
    (244,678,656 bytes, all game data; its directory is in the EXE).
  - **All text is pictures**, dialogue included; the only encoded string is the memory card title. 2,660 messages
    (2,517 distinct pictures), each 196 x 48 pixels with a reveal time per cell and a voice clip. English can be drawn
    into the pictures by the build, so dialogue needs no text engine. Phase 4 has to transcribe the pictures: collect
    the distinct glyph cells, label them once, decode every message from them.
  - `tools/events.py messages` gives chapter, event, speaker and expression for all but 6 messages: context for phase 6.
  - The debug tool's string viewer (`msg_<first>_<last>`) shows any message in the game's box. Skill and enemy names
    have no viewer yet; build one before phase 8.
  - 1bpp strips hold names and descriptions; their widths are fixed by the calling code (status names: 32 px).
  - No earlier translation patch or character guide turned up in two web searches.
  - 38 MB at the end of the archive is probably free (`docs/re/archive.md`); not proven.
  - Title screen (graphics): FARLAND SAGA is already English, 時の道標 (furigana みちしるべ) is not. Its menu:
    はじめから, つづきから. The poem before the staff roll and the staff roll itself are Japanese pictures too.
- **Next:** phase 3.
- **Open bugs:** none.
- **Waiting on the user:**
  - Keyboard input in the emulator's window is not verified (unattended run); scripted input is.
