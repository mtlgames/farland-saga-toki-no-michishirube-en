"""English text -> ink, with the proportional font in tbl/font_en.txt.

    python -X utf8 tools/font.py sample OUT.png [TEXT]   -> the text on a dark ground, 4x (default: every glyph)"""
import re
import sys
from functools import lru_cache
from pathlib import Path

import numpy as np

SHEET = Path(__file__).resolve().parents[1] / "tbl/font_en.txt"
ROWS, LINE = 13, 16  # rows of a glyph; distance between lines
NAMES = {"_": " ", "US": "_"}
SAME = str.maketrans({"’": "'", "‘": "'", "“": '"', "”": '"', "–": "-", "\u00a0": " "})


@lru_cache(None)
def glyphs():
    """{character: 13 x width bool array}"""
    out = {}
    rows = [r for r in SHEET.read_text(encoding="utf-8").splitlines() if r and not r.startswith("; ") and r != ";"]
    for n in range(0, len(rows), ROWS + 1):
        head, *names = rows[n].split(" ")
        cells = [r.split(" ") for r in rows[n + 1:n + 1 + ROWS]]
        assert head == "=" and len(cells) == ROWS, f"{SHEET.name}: block {rows[n]!r}"
        for i, name in enumerate(names):
            shape = [row[i] for row in cells]
            assert len({len(s) for s in shape}) == 1 and set("".join(shape)) <= {"#", "."}, f"{SHEET.name}: {name!r}"
            char = NAMES.get(name, name)
            assert char not in out, f"{SHEET.name}: {char!r} twice"
            out[char] = np.array([[c == "#" for c in s] for s in shape])
        assert all(len(row) == len(names) for row in cells), f"{SHEET.name}: block {rows[n]!r}"
    return out


def normal(text):
    return text.translate(SAME)


def gap(line, i):
    """Empty columns behind glyph i: one, but two between l and !, or "Al!" reads as "All"."""
    return 2 if line[i:i + 2] == "l!" else 1


@lru_cache(None)
def width(line):
    """Pixels from the first column to the last inked one."""
    line = normal(line)
    missing = sorted(set(line) - set(glyphs()))
    if missing:
        raise ValueError(f"no glyph for {''.join(missing)!r} in {line!r}")
    return sum(glyphs()[c].shape[1] + gap(line, i) for i, c in enumerate(line)) - 1 if line else 0


def wrap(text, limit):
    """Lines of at most limit pixels, broken at spaces and after a dash; a newline always breaks."""
    out = []
    for part in text.split("\n"):
        line = ""
        for word in re.findall(r"\s*(?:[^\s—]*—+(?=\w)|\S+)|\s+$", part):
            if line and width(line + word) > limit:
                out.append(line)
                word = word.lstrip()
                line = ""
            line += word
        out.append(line)
    return out


def draw(lines, shape, x=1, y=2):
    """Bool array of shape (rows, columns) with the ink of the lines. Refuses text that runs out of it."""
    ink = np.zeros(shape, bool)
    for n, line in enumerate(lines):
        at, top = x, y + n * LINE
        if at + width(line) > shape[1] or top + ROWS > shape[0] and line:
            raise ValueError(f"does not fit {shape[1]} x {shape[0]}: {line!r}")
        line = normal(line)
        for i, c in enumerate(line):
            g = glyphs()[c]
            ink[top:top + ROWS, at:at + g.shape[1]] |= g
            at += g.shape[1] + gap(line, i)
    return ink


if __name__ == "__main__":
    if sys.argv[1:2] != ["sample"]:
        sys.exit(__doc__)
    from PIL import Image
    chars = "".join(glyphs())
    body = sys.argv[3].replace("\\n", "\n") if len(sys.argv) > 3 else "\n".join(
        [chars[i:i + 30] for i in range(0, len(chars), 30)]
        + ["The quick brown fox jumps over the lazy dog.", "If we're not careful, Karin-san, the guild",
           "will take ALL of our money again! \"Okay?\"", "Waltz, nymph, for quick jigs vex Bud... Wha—?!"])
    got = wrap(body, 260)
    ink = draw(got, (len(got) * LINE + 4, 270))
    im = np.zeros((*ink.shape, 3), np.uint8) + np.array([20, 30, 90], np.uint8)
    im[1:, 1:][ink[:-1, :-1]] = 0
    im[ink] = 255
    Image.fromarray(im).resize((ink.shape[1] * 4, ink.shape[0] * 4), 0).save(sys.argv[2])
    print(*(f"{width(g)} px, {len(g)} characters: {g}" for g in got), sep="\n")
