# Gotchas for the skill

One line each: the reference file it belongs in, then the fact.

- `references/pipeline.md` §Extract: text stored as finished pictures can be read exactly without OCR. Collect the distinct
  grid cells, let MS Gothic's embedded 13/14 px bitmaps propose a label for each (blurred cosine match, small shifts:
  about 99% right), check the labels on one sheet, then redraw every picture from its text as the roundtrip test.
- `references/pipeline.md` §Extract: when a glyph table is the source of truth, store where each glyph is on the disc
  instead of its bitmap; the repo then holds no game data.
- `references/pipeline.md` §Marker: where text is pictures, compare the viewer's shots with the drawn pictures pixel by
  pixel (`tools/seen.py`): 2,654 boxes checked in 30 s, and it found a box layout nobody had listed.
- `references/pipeline.md` §Width gate: end every marker line with `|` on the last allowed pixel; a cut or covered bar
  shows at once.
- `references/pipeline.md` §Checks: on a disc, compare the finished raw image with the dump by sector in numpy (280 MB in
  about a second) against the build's write log; `romdiff.py` takes raw offsets, so the log would need splitting at every
  sector and the checksum bytes allowed by hand.
- `references/pipeline.md` §Extract: a redraw test can't see a label that is wrong everywhere. Have a reviewer read each
  character in two of its lines.
- `references/graphics.md` §Edit and re-import: comparing the build with its own redraw passes a clear box that is 1 px too
  small. The build should fail on old ink that still touches a box; `rectcover.py` by hand was skipped, and 11 labels kept strokes.
- `references/pipeline.md` §Release / `assets/release.py`: the deep xdelta search (`-C 8,1,4,65536,8192,1024,1024`) took 43
  minutes on a 280 MB PS1 image and saved 1%; plain `-9` took 34 s and passed `patchaudit.py`. Try plain first, deep only
  when the audit fails.
- `references/emulator-qa.md` §Agent playtest: a playtest needs a way to win fights fast. A cheat that reacts to the first
  press of a call (`ROUTE_STEPS[1]`) gives playtesters a button of their own (`tools/debug/cheat.lua`).
- `assets/release.py` / `.gitignore` template: `release/` also ignores `docs/release/`, so a zip README there is never committed. Use `docs/zip/`.
