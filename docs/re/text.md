# Text pictures to text

`script/` is the text of every picture in `dialogue.md` and `strips.md`. **Verified** by `tests/test_script.py`: each
picture is redrawn from its Japanese text and compared with the disc pixel by pixel.

## Font
- One bitmap font drew the dialogue and all strips except the day cards: 1,327 characters used, cell 14 x 16, ink in
  columns 1-13 and rows 1-13. No Windows font has the same shapes.
- `tbl/jp.tsv` names one place on the disc for each character (picture, line, x, width), so the repo holds no glyphs.
- Text sits on a 14-pixel grid. Where it starts per group: `ORIGIN` in `tools/glyphs.py`. In the three description
  groups line 1 starts one row above the picture, so its top row is cut off.
- 153 pictures have a line squeezed off the grid. `glyphs.read_line` finds glyphs at any x and needs every inked column
  explained.
- `tbl/by_eye.tsv`: lines typed by hand, because they use condensed or half-width letters or overlapping glyphs, and
  the 18 day cards (larger font). The redraw test can't check these. Half-width letters are typed full-width.
- The redraw test can't see a character that is labelled wrong everywhere. Two checks covered that: every label compared
  with its picture by eye, and a reviewer read each character in two lines; no label was wrong.
- The game has typos of its own, kept in `jp`: `itemdesc:97` says ロープ (rope) for ローブ (robe).
- `⁉` and `‼` are single glyphs. `・・` is sometimes drawn tighter than the grid.

## Dialogue pixels
Values: 0 empty, 2 ink, 1 shadow; 3 is never used. The shadow is the ink moved one pixel right and down, clipped to
each cell; in squeezed lines it crosses cells.

## script/
- `tools/extract.py` writes it. It can run again at any time: English already there is kept.
- `ch01.json` to `ch17.json`: dialogue in id order. `speaker` and `event` come from the event scripts. `dup` names an
  earlier message with the same picture (141 of them): translate that one, override only where the scene differs.
- One file per strip group, `day.json`, and `save.json` (the memory card title, Shift-JIS in the EXE).
- 41 pictures are blank and have no entry; 2177, 3021 and 5171 are the messages among them, and no event shows them.
- Descriptions that start with `#` are the makers' notes for things without a description (`#敵剣Ａ`, `#`). **guess**:
  the game never shows them.
- Not here: text drawn into screens and sprites (`graphics.md`).
