"""Text pictures <-> Japanese text. One bitmap font drew the dialogue and the strips; tbl/jp.tsv names one spot on the
disc for each of its glyphs, tbl/by_eye.tsv holds the lines drawn with other letters (docs/re/text.md).

    python -X utf8 tools/glyphs.py read ID ..     -> the text of these pictures (1001, item:12)"""
import sys
from collections import defaultdict
from functools import lru_cache
from pathlib import Path

import numpy as np

import archive
import messages
import strips

TABLE = Path(__file__).resolve().parents[1] / "tbl/jp.tsv"
BY_EYE = TABLE.with_name("by_eye.tsv")
W, H = messages.COLS, 16  # a glyph cell
INK = 2  # value in a dialogue picture; 1 is the shadow
SPACE = "\u3000"
# Where line 0, cell 0 of a strip group starts (x, y); dialogue starts at 0, 0. Day cards use a larger font.
ORIGIN = {"class": (1, 0), "stat": (1, 0), "user": (0, 0), "spell": (-1, 0), "name_wa": (0, 0), "name": (-1, 1),
          "unit": (0, 0), "status": (1, 0), "item": (1, 0), "itemdesc": (4, -1), "spelldesc": (4, -1),
          "unitdesc": (4, -1), "stage": (1, 0)}


@lru_cache(None)
def pictures():
    """{id: ink, a bool array [rows][columns]}: messages by number, strips as group:index."""
    out = {}
    with open(archive.DAT, "rb") as f:
        for i, sector, _ in messages.messages():
            f.seek(sector * 2048)
            out[str(i)] = messages.lines(f.read(messages.TEXT)) == INK
    for group, pics in strips.strips().items():
        if group in ORIGIN:
            out.update((f"{group}:{n}", p > 0) for n, p in enumerate(pics))
    return out


def origin(key):
    return ORIGIN[key.split(":")[0]] if ":" in key else (0, 0)


def window(pic, y):
    """16 rows from y, empty where the picture ends."""
    out = np.zeros((H, pic.shape[1]), bool)
    lo, hi = max(0, y), min(pic.shape[0], y + H)
    out[lo - y:hi - y] = pic[lo:hi]
    return out


def columns(ink, first_row):
    """Each column as one number, without the rows cut off above the picture."""
    return [int(v) for v in (1 << np.arange(first_row, H)) @ ink[first_row:]]


@lru_cache(None)
def font():
    """{character: 16 x 14 bool array}"""
    out = {}
    for row in TABLE.read_text(encoding="utf-8").splitlines()[1:]:
        char, key, line, x, width = row.split("\t")
        ink = np.pad(window(pictures()[key], origin(key)[1] + int(line) * H), ((0, 0), (W, W)))
        if char in out:
            raise ValueError(f"{char} is in {TABLE.name} twice")
        out[char] = np.zeros((H, W), bool)
        out[char][:, :int(width)] = ink[:, W + int(x):W + int(x) + int(width)]
    return out


@lru_cache(None)
def by_eye():
    """{(id, line number): text}"""
    rows = [row.split("\t") for row in BY_EYE.read_text(encoding="utf-8").splitlines()[1:]]
    return {(key, int(line)): text for key, line, text in rows}


@lru_cache(None)
def shapes(first_row):
    """{first inked column: [(character, left margin, columns from the first to the last inked one)]}"""
    out = defaultdict(list)
    for char, cell in font().items():
        cols = columns(cell, first_row)
        used = [i for i, c in enumerate(cols) if c]
        if used:
            out[cols[used[0]]].append((char, used[0], cols[used[0]:used[-1] + 1]))
    return out


def read_line(cols, x0, first_row=0):
    """[(character, x of its cell)] that explains every inked column. Prefers the grid, then few glyphs."""
    known, end, reached = shapes(first_row), len(cols), 0

    @lru_cache(None)
    def best(x):
        nonlocal reached
        while x < end and not cols[x]:
            x += 1
        if x >= end:
            return 0, ()
        reached = max(reached, x)
        found = None
        for char, margin, shape in known.get(cols[x], ()):
            # A strip can cut its last glyph off.
            if cols[x:x + len(shape)] == shape[:end - x]:
                rest = best(x + len(shape))
                at = x - margin
                cost = rest and rest[0] + (100 if (at - x0) % W else 99)
                if rest and (found is None or cost < found[0]):
                    found = cost, ((char, at), *rest[1])
        return found

    got = best(0)
    if got is None:
        raise ValueError(f"no known glyph explains the ink at x = {reached}")
    return got[1]


def decode(key):
    """(text with a newline between lines, {line: [x of each glyph]} for lines off the 14-pixel grid)."""
    pic, (x0, y0) = pictures()[key], origin(key)
    texts, off = [], {}
    for n, y in enumerate(range(y0, pic.shape[0] - H // 2, H)):
        if (key, n) in by_eye():
            texts.append(by_eye()[key, n])
            continue
        try:
            found = read_line(columns(window(pic, y), max(0, -y)), x0, max(0, -y))
        except ValueError as e:
            raise ValueError(f"{key} line {n}: {e}") from None
        if all((x - x0) % W == 0 for _, x in found):
            line = {(x - x0) // W: c for c, x in found}
            texts.append("".join(line.get(i, SPACE) for i in range(max(line, default=-1) + 1)))
        else:
            texts.append("".join(c for c, _ in found))
            off[n] = [x for _, x in found]
    while texts and not texts[-1]:
        texts.pop()
    return "\n".join(texts), off


def encode(key, text, off):
    """The ink of the picture that shows text; the opposite of decode. Lines read by eye are copied from the disc."""
    pic, (x0, y0) = pictures()[key], origin(key)
    out = np.zeros((pic.shape[0] + 2 * H, pic.shape[1] + 2 * W), bool)
    for n, line in enumerate(text.split("\n")):
        y = H + y0 + n * H
        if (key, n) in by_eye():
            out[y:y + H, W:-W] = window(pic, y0 + n * H)
            continue
        for i, char in enumerate(line):
            if char != SPACE:
                x = W + (off[n][i] if n in off else x0 + i * W)
                out[y:y + H, x:x + W] |= font()[char]
    return out[H:-H, W:-W]


if __name__ == "__main__":
    if sys.argv[1:2] != ["read"]:
        sys.exit(__doc__)
    for k in sys.argv[2:]:
        print(k, *decode(k))
