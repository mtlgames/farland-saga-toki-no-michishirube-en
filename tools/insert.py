"""Draw the English of script/ into the text pictures of the disc (docs/re/dialogue.md, strips.md, text.md).

    python -X utf8 tools/insert.py check      -> every English text fits its box (docs/boxes.tsv); exit 1 if not
    python -X utf8 tools/insert.py export OUT -> id, box, jp, en for boxes.py

build.py calls patch(). An entry without English keeps its Japanese picture. English breaks into lines by itself; a
newline in it is a forced break."""
import json
import struct
import sys
from functools import lru_cache

import numpy as np

import archive
import extract
import font
import messages
import strips

BOXES = archive.ROOT / "docs/boxes.tsv"
# Where the first glyph starts: x, y, scale. Digits the game draws beside a strip stand on row 13, ours on 12.
START = {"dialogue": (1, 2, 1), "itemdesc": (4, 2, 1), "spelldesc": (4, 2, 1), "unitdesc": (4, 2, 1), "day": (2, 2, 2),
         "stat": (3, 3, 1)}
STRIP = (1, 3, 1)
UNDRAWN = {"class"}  # no code reads these strips (docs/re/strips.md); the build leaves them alone
INK, SHADOW = 2, 1
# The save title has 29 characters, and FUN_801ba830 writes three digits into it: (address of its sb, character).
# The English digits stand elsewhere, so those offsets change; 0x48004 is where the title starts.
SAVE_SPACE = 58
SAVE_DIGITS = [(0x801BA88C, 0x2F, "#", 0), (0x801BA8A4, 0x3B, "@", 0), (0x801BA8C0, 0x3D, "@", 1)]


@lru_cache(None)
def boxes():
    """{group: (pixels per line, lines)}"""
    rows = [r.split("\t") for r in BOXES.read_text(encoding="utf-8").splitlines() if r and not r.startswith("#")]
    return {r[0]: (int(r[2]), int(r[4])) for r in rows}


def script():
    """{id: entry} of every text the game shows, in file order."""
    entries = [e for p in sorted(extract.SCRIPT.glob("*.json")) for e in json.loads(p.read_text(encoding="utf-8"))]
    return {e["id"]: e for e in entries if e["box"] not in UNDRAWN}


def english(entries):
    """{id: text}. A picture shown twice takes the English of its first message unless it has its own."""
    out = {i: e["en"] or entries.get(e.get("dup"), {}).get("en", "") for i, e in entries.items()}
    return {i: t for i, t in out.items() if t}


def ruler(name, pixels):
    """name and filler of exactly this many pixels with a bar at the end, to see where a box cuts off."""
    line = name
    for c in " Pack my box with five dozen jugs of rum and quite large vexing wizards":
        if font.width(line + c) > pixels - 7:
            break
        line += c
    while pixels - font.width(line) not in (2, 4):  # what "|" or ".|" adds
        line += "." if (pixels - font.width(line)) % 2 == 0 else ","
        if font.width(line) > pixels:
            raise ValueError(f"{name!r} is wider than {pixels}")
    return line + ("|" if pixels - font.width(line) == 2 else ".|")


def marker(entries):
    """{id: every line full, the id in the first}. Message 1001 shows every glyph of the font instead."""
    chars = "".join(font.glyphs())
    out = {}
    for i, e in entries.items():
        if e["box"] == "save":
            out[i] = "Farland Saga Save # Stage @@"
            continue
        pixels, lines = boxes()[e["box"]]
        name = i.split(":")[-1] if pixels < 60 else i
        out[i] = "\n".join([ruler(name, pixels)] + [ruler(f"line {n}", pixels) for n in range(2, lines + 1)])
    out["1001"] = "\n".join(chars[n::3] for n in range(3))
    return out


def fit(box, text):
    """Its lines; ValueError if they don't fit the box."""
    pixels, most = boxes()[box]
    lines = font.wrap(text, pixels)
    wide = [line for line in lines if font.width(line) > pixels]
    if wide:
        raise ValueError(f"{font.width(wide[0])} px, the box has {pixels}: {wide[0]!r}")
    if len(lines) > most:
        raise ValueError(f"{len(lines)} lines, the box has {most}: {lines}")
    return lines


def double(ink):
    """Twice the size with rounded corners (Scale2x)."""
    p = np.pad(ink, 1)
    c, up, down, left, right = p[1:-1, 1:-1], p[:-2, 1:-1], p[2:, 1:-1], p[1:-1, :-2], p[1:-1, 2:]
    out = np.repeat(np.repeat(c, 2, 0), 2, 1)
    for row, col, a, b, a2, b2 in ((0, 0, up, left, down, right), (0, 1, up, right, down, left),
                                   (1, 0, down, left, up, right), (1, 1, down, right, up, left)):
        out[row::2, col::2] = np.where((a == b) & (a != b2) & (b != a2), a, c)
    return out


def picture(box, text, shape):
    x, y, scale = START.get(box, STRIP)
    if scale == 1:
        return font.draw(fit(box, text), shape, x, y)
    rows, columns = shape[0] // scale, shape[1] // scale
    day, *title = fit(box, text)
    small = font.draw([day], (rows, columns), x // scale, y // scale)
    for n, line in enumerate(title, 1):  # the title of a day card stands in the middle of the screen
        small |= font.draw([""] * n + [line], (rows, columns), (columns - font.width(line)) // 2, y // scale)
    return double(small)


def dialogue(ink):
    """The 0x930 bytes of a message picture: ink with its shadow one pixel right and down."""
    shade = np.zeros_like(ink)
    shade[1:, 1:] = ink[:-1, :-1]
    pic = np.where(ink, INK, np.where(shade, SHADOW, 0)).astype(np.uint8)
    cells = pic.reshape(3, 16, 14, messages.COLS).transpose(0, 2, 3, 1).reshape(-1, 4)  # column by column
    return (cells[:, 0] << 6 | cells[:, 1] << 4 | cells[:, 2] << 2 | cells[:, 3]).astype(np.uint8).tobytes()


def used_cells(ink):
    """42 bools: which cells hold ink."""
    return ink.reshape(3, 16, 14, messages.COLS).any((1, 3)).ravel()


def timing(old_times, old_ink, ink):
    """Start times of the English cells: the share of the text shown at any moment stays that of the Japanese."""
    was, now = np.flatnonzero(used_cells(old_ink)[:len(old_times)]), used_cells(ink)
    count = int(np.flatnonzero(now)[-1]) + 1
    if not len(was):
        return [0] * count
    marks = [old_times[i] for i in was]
    before = np.concatenate([[0], np.cumsum(now)[:-1]])[:count]  # cells with ink already shown
    return [int(t) for t in np.interp(before / now.sum(), np.arange(len(was)) / len(was), marks)]


def save_title(text):
    """(58 bytes of Shift-JIS, [(offset in the EXE, old immediate, new immediate)]); # is the slot, @@ the stage."""
    if text.count("#") != 1 or text.count("@@") != 1 or text.count("@") != 2:
        raise ValueError("the save title needs one # (number of the save) and one @@ (stage)")
    if len(text) * 2 > SAVE_SPACE:
        raise ValueError(f"{len(text)} characters, the save title has {SAVE_SPACE // 2}")
    moves = [(at - archive.LOAD, old, 5 + 2 * (text.index(char) + nth)) for at, old, char, nth in SAVE_DIGITS]
    wide = "".join("\u3000" if c == " " else chr(ord(c) + 0xFEE0) for c in text.replace("#", "0").replace("@", "0"))
    return wide.encode("shift_jis").ljust(SAVE_SPACE, b"\0"), moves


def patch(dat, exe, texts):
    """Write {id: English} into the open copy dat and the bytearray exe. Returns [(file, offset, length)] written."""
    entries, done = script(), []

    def put(offset, data):
        dat.seek(offset)
        dat.write(data)
        done.append(("dat", offset, len(data)))

    sectors = {str(i): sector for i, sector, _ in messages.messages()}
    files = archive.directory()[0]
    for i, text in texts.items():
        box = entries[i]["box"]
        try:
            if box == "save":
                title, moves = save_title(text)
                exe[extract.SAVE_TITLE:extract.SAVE_TITLE + SAVE_SPACE] = title
                done.append(("exe", extract.SAVE_TITLE, SAVE_SPACE))
                for at, old, new in moves:
                    assert exe[at] == old, hex(at)
                    exe[at] = new
                    done.append(("exe", at, 1))
            elif box == "dialogue":
                at = sectors[i] * 2048
                dat.seek(at)
                block = dat.read(2 * 2048)
                n = struct.unpack_from(">I", block, messages.TEXT)[0]
                times = struct.unpack_from(f">{n}I", block, messages.TEXT + 4)
                ink = picture(box, text, (48, 14 * messages.COLS))
                new = timing(times, messages.lines(block) == INK, ink)
                assert new == sorted(new) and len(new) <= messages.CELLS, i
                put(at, dialogue(ink) + struct.pack(f">{len(new) + 1}I", len(new), *new).ljust(4 + 4 * messages.CELLS, b"\0"))
            else:
                group, n = i.split(":")
                if group in strips.FILES:
                    first, _, stride, rows = strips.FILES[group]
                    at = files[first + int(n)][0] * 2048
                elif group == "stage":
                    stride, rows = 19, 16
                    at = files[strips.STAGES][0] * 2048 + int(n) * stride * rows
                else:
                    lo, _, stride = strips.GROUPS[group]
                    rows = 16
                    at = files[strips.STRIPS][0] * 2048 + lo + int(n) * stride * rows
                put(at, np.packbits(~picture(box, text, (rows, stride * 8))).tobytes())
        except ValueError as e:
            raise ValueError(f"{i}: {e}") from None
    return done


def problems():
    out, entries = [], script()
    for i, text in english(entries).items():
        try:
            save_title(text) if entries[i]["box"] == "save" else fit(entries[i]["box"], text)
        except ValueError as e:
            out.append(f"{i}: {e}")
    return out


if __name__ == "__main__":
    if sys.argv[1:] == ["check"]:
        bad = problems()
        print(*bad, f"insert: {len(bad)} texts do not fit", sep="\n")
        sys.exit(bool(bad))
    elif sys.argv[1:2] == ["export"] and len(sys.argv) == 3:
        known, drawn = script(), english(script())
        with open(sys.argv[2], "w", encoding="utf-8", newline="\n") as f:
            for key, e in known.items():
                f.write("\t".join([key, e["box"], e["jp"], drawn.get(key, "")]).replace("\n", "\\n") + "\n")
    else:
        sys.exit(__doc__)
