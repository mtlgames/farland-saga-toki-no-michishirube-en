# Farland Saga: Toki no Michishirube (PS1) English translation

Skill: translate-retro-game; `python tools/skill.py` prints its folder. Read its SKILL.md before ROM, text or QA work. `tools/sk.py SCRIPT ARGS` runs any of its scripts from the repo root; never paste a `plugins/cache/<hash>` path.

## Commands (run from repo root)
- Build:    `python -X utf8 tools/build.py`  -> build/farland-saga_en.cue + .bin (checks the dump against `rom.sha1` first)
- Marker:   `python -X utf8 tools/build.py --marker` -> build/marker.cue (every text is its id at full box width); limits: `docs/boxes.tsv`, how English is drawn: `docs/re/boxes.md`
- Check:    `python -X utf8 tools/check.py`  (text lint and every test, side by side; the pre-commit hook runs this)
- Smoke:    `python -X utf8 tools/sk.py emu.py build/farland-saga_en.cue --out work/qa/smoke --route tools/routes/boot.txt --smoke`
- Debug:    `bash tools/debug/try.sh 9000 "SCENE .."` boots cold into any scene; names, viewer and proof command: `docs/debug.md`. Never ask the user for saves.
- Release:  `python -X utf8 tools/release.py --version X.Y` -> release/*.zip (every gate, patch, re-apply; `--force` redoes a version; never publish without the user)
- Clean:    `python -X utf8 tools/clean.py` (published projects: lists rebuildable/downloadable files; `--yes` deletes)
- Clone setup: `git config core.hooksPath tools/hooks`

## Paths
- Original disc: `rom/` (gitignored; one track, SHA-1 in `rom.sha1`, checked by `tools/check_rom.py`). Unpacked: `work/tree/`, `work/layout.xml`.
- Tools, all gitignored, version and URL in each `SOURCE.txt`: `tools/pcsx/` (PCSX-Redux QA fork, qa-2), `tools/bios/scph5500.bin`, `tools/mkpsxiso/` (v2.30), `tools/armips/` (v0.11.0), `tools/xdelta3/` (v3.1.0). Refetch: `tools/sk.py fetch_emu.py pcsx|psx-bios|mkpsxiso|armips|xdelta3`.
- Savestates: `work/states/`. Proof shots: `work/qa/shots/`; `docs/screenshots/` holds only the 4 project-page images.
- Text: `script/`, written by `tools/extract.py` (keeps English already there; `docs/re/text.md`). Glossary: `glossary.md`. RE notes index: `docs/re/README.md`. Fonts and their licences: `docs/fonts.md`.

## Rulings
- Edit source files (.py .lua .asm .tbl .json) only with the file-edit tool; scripts here read and analyse, never `.replace()` and write back.
- Subagents: dispatch the plugin's `translate-retro-game:<type>` agents (translator, reviewer, visual-qa, playtester, graphics), or `.codex/agents/`, `.opencode/agents/`; never general-purpose. Independent reviews: `review_agent.py` with the agent in D8 (`tools/review.py`).
- The user's decisions, with the options and reasons: `docs/decisions.md`. Read it before asking the user anything; add each new ruling there the same session.
- Player bug reports: GitHub issues (`gh issue list --label bug`). Copy the attached save into `work/states/`, reproduce in the emulator, fix, commit with `Fixes #N`, and update `docs/status.md`.
- Input: start opens the title menu, circle confirms. The title menu's cursor starts on Continue: press down for New Game.

## Status
`docs/status.md`: done, next, open bugs. `docs/status.json`: each phase's check and whether it passed (rules inside); flip `passes` only after its check exits 0. Update both at the end of every session.
