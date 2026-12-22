# Dialogue

**There are no character codes.** Each message is a finished picture with its voice clip behind it. Tool:
`tools/messages.py` (`list`; `sheets OUTDIR` renders all 2,660). Test: `tests/test_formats.py`.

## Lookup (**verified**: `FUN_80187f54`; ids 1001-1014 load in this order in the boot log)
- id = 1001 + 1000 * (chapter - 1) + n, chapter 1-17.
- 17 pointers at 0x80169DB0 lead to u16 tables of sector offsets, relative to the end of the chapter's shared block.
  Message n runs from entry n to entry n+1; a table ends with the chapter's last sector.
- Messages per chapter: 196 292 179 166 209 155 117 148 116 125 133 130 104 26 236 108 220.
- 143 pictures repeat an earlier one, so translate by picture and allow per-id overrides.
- **guess**: event scripts in files 309-545 name the ids. Which speaker says a line is not decoded yet.

## Message block (**verified**: `FUN_8017cc90`, `FUN_8017cd88`; decoded text equals the screen in `work/re/b`)
| Offset | Content |
|---|---|
| 0x000 | picture, 0x930 bytes: 42 cells = 3 lines of 14; a cell is 14 columns of 16 pixels, 2bpp, stored column by column, first pixel in the high bits |
| 0x930 | u32 big-endian: number of cells used, then one start time per cell, rising |
| 0xA00 | voice clip, to the end of the block |

- The box is therefore 196 x 48 pixels, 3 lines of 16.
- Times count voice samples; the game divides them by 0x16F (367) to get frames and spreads each cell over its 14
  columns, so text appears column by column in step with the voice.
- The table area is 0xD0 bytes: the count and up to 42 times, with 9 words spare. The loader itself writes an end time
  after the last one.
- With voice off (flag gp+500) only the first 2 sectors are read and the text appears at once.

## What this means for English
- The build can draw proportional English into the 196 x 48 picture. No font, control code or text routine is involved,
  so no engine change is needed for dialogue unless 3 lines are too few.
- The count and times must be rewritten to match: cells used by the English, times spread over the same voice clip.
- **guess**: value 0 is transparent, 1 to 3 are shadow and ink shades. Read the palette in phase 5.
- Extraction is transcription: 2,660 pictures (2,517 distinct) have to be read. The glyphs come from one bitmap font, so
  distinct cells can be collected, labelled once and turned back into text exactly.
