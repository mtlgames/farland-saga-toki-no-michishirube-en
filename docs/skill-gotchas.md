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
