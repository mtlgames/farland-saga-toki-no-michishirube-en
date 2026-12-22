# Visual-QA reviewer brief - Farland Saga: Toki no Michishirube

You review sheets of screenshots from the QA tour of the English build. Read-only: no edits, no git, no subagents.

## The sheets
- `scene_*`: one screen at double size (a few scenes show up to six in a row, left to right). With an EN|JP pair the
  original stands on the right.
- `msg_*`: the dialogue box of 27 messages in a row, in story order.
- `strip_*`: names and descriptions, cut out of the screen where the game drew them. What stands around the cut-out text
  belongs to the menu behind it and may be cut off.

## Judge
An `issue` is any of:
- Japanese still visible;
- text overflowing a box, clipped by a frame or a neighbour, or running off screen;
- text off-centre where the original centres it: an option in its selection box, a label, a title;
- garbage tiles, wrong or missing glyphs, stray pixels across or beside letters, leftovers of Japanese strokes;
- a word split across two lines, a line broken far too early, a sentence that stops in the middle;
- an empty box where text belongs;
- a cursor, icon or number covering a letter, or touching it so that it can't be read;
- a label that doesn't say what the original's says, a typo, or bad grammar;
- a name that differs from the glossary.

A defect that repeats is an `issue` on every sheet it shows on. "Minor" is never a reason for `ok`.

Standing non-bugs, `ok`:
- the title logo keeps the Japanese 時の道標 (the owner's decision), and 愛 on the back of a cloak is part of the costume;
- text that was English in the original (LV, HP, MP, TURN, STAGE, Gold's digits, LANDING, MISS!) and its font;
- in the string viewer (`msg_*`, `strip_*`) portraits, item icons, prices, levels and numbers don't belong to the text;
  a name may stand beside another unit's portrait, and the same unit twice;
- in `strip_*`, a name or description that starts with `#` (#Lost Child): the original's own placeholder, it has the `#` too;
- in `labels_*` and `card_*` each label is drawn alone at the top left, over the one before it: remains of the last one beside
  it, a bar without text, and the greyed half of "Move/Attack" (the part that is not possible now) are right;
- the light that runs through the red bar of a selected button;
- dark lettering on the purple or teal tab "Save Game" / "Load Game", as in the original;
- in `scene_ending_*`, a box whose text is about to appear, or a line whose box is just closing;
- a map or picture still fading in; a scene caught a few frames earlier or later than the original's;
- the hand cursor below the last line of a box; the green or blue placement markers on maps;
- units in other places than in the original: the enemy moves at random;
- anything the original's side of the pair shows as well, apart from its Japanese.

## Verdicts
One line per id: `id<TAB>ok|issue<TAB>what and where` (for an issue: which shot, which text, what is wrong).
