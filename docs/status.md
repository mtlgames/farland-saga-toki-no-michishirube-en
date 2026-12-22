# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 1. Research and recon, not started. Setup (phase 0) done 2026-12-22.
- **Done:** repo wired (hooks, `rom.sha1`, `tools/sk.py`), tools fetched, Claude Code guard blocks the canary, emulator
  selfcheck passes on the original disc, smoke passes on the build.
- **Known so far:**
  - `tools/build.py` unpacks and repacks with no edits; the result has the dump's SHA-1. Phase 3 only has to turn that
    comparison into a test.
  - The disc holds three files in `work/tree/`: `SYSTEM.CNF`, `SLPS_019.03` (the EXE, 407,552 bytes) and `FS2_FILE.DAT`
    (244,678,656 bytes, all game data). Phase 1 starts with that archive's format.
  - Title screen (graphics): FARLAND SAGA is already English, 時の道標 (furigana みちしるべ) is not. Its menu:
    はじめから, つづきから. New Game shows an English "Farland Saga Episode II" card, then the first scene on a ship.
  - Load screen: ロードゲーム, データがありません, and a memory card check message.
- **Next:** phase 1.
- **Open bugs:** none.
- **Waiting on the user:**
  - Keyboard input in the emulator's window is not verified (unattended run); scripted input is.
