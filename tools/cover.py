"""Which texts, labels and pictures the tour showed, and is each text whole on the screen? (docs/debug.md, Tour)

    python -X utf8 tools/cover.py strings OUT   -> id, address of everything the build puts in English, for textcover.py
    python -X utf8 tools/cover.py check [DIR]   -> every strip and description a run of DIR drew was once whole in a shot,
                                                   pixel by pixel; exit 1 if not. DIR: work/qa/cover/en

The addresses are made up in tools/debug/drawn.lua: the game has pictures, no strings."""
import re
import struct
import sys
from functools import lru_cache
from pathlib import Path

import numpy as np
from PIL import Image

import archive
import art
import gfx
import insert
import strips

RUNS = archive.ROOT / "work/qa/cover/en"
# name: (table of labels in the EXE, words a row, labels, address of the first, files). Of the menu labels the fifth word
# picks the file; the card labels up to OPTIONS are drawn while the options' sheet is loaded in the place of the card's.
SHEETS = {"menu": (0x801CB198, 5, 148, 0x400000, (827, 828)), "card": (0x801CB76C, 4, 60, 0x500000, (1188, 1201))}
OPTIONS = 0x21
SHAPE = {**{g: (16, s * 8) for g, (_, _, s) in strips.GROUPS.items()},
         **{g: (rows, s * 8) for g, (_, _, s, rows) in strips.FILES.items()}, "stage": (16, 152)}


@lru_cache(None)
def labels(sheet):
    """{number: (file, (x, y, w, h) in pixels)}: where the game takes label n from."""
    table, words, count, _, files = SHEETS[sheet]
    exe, out = archive.EXE.read_bytes(), {}
    for n in range(count):
        row = struct.unpack_from(f"<{words}H", exe, table - archive.LOAD + n * words * 2)
        out[n] = (files[row[0] if words == 5 else n > OPTIONS], tuple(v * 8 for v in row[-4:]))
    return out


def addresses():
    """{id: address}"""
    texts, out = insert.english(insert.script()), {}
    for i, e in insert.script().items():
        if i not in texts or e["box"] == "save":
            continue
        if e["box"] == "dialogue":
            out[i] = int(i)
            continue
        group, n = i.split(":")
        if group in strips.FILES:
            out[i] = 0x200000 + strips.FILES[group][0] + int(n)
        elif group == "stage":
            out[i] = 0x300000 + int(n)
        else:
            lo, _, stride = strips.GROUPS[group]
            out[i] = 0x100000 + lo + int(n) * stride * 16
    drawn = {}  # file: boxes with English
    for _, file, box, _, text, _ in gfx.rows():
        if text:
            drawn.setdefault(file, []).append(box)
    for file in [*drawn, *art.PICTURES, 308]:
        sheet = next((s for s, v in SHEETS.items() if file in v[4]), None)
        if not sheet:
            out[f"file:{file}"] = 0x200000 + file
            continue
        for x, y, w, h in drawn[file]:
            hits = [n for n, (f, (a, b, c, d)) in labels(sheet).items()
                    if f == file and a < x + w and x < a + c and b < y + h and y < b + d]
            if not hits:
                print(f"no label of file {file} covers {x},{y},{w},{h}", file=sys.stderr)
            for n in hits:
                out[f"{sheet}:{n}"] = SHEETS[sheet][3] + n
    return out


def events(run):
    """(frame, id, x, y, shots taken before something else is drawn at that place) of every draw a run logged."""
    draws, shots = [], []
    for line in (run / "log.txt").read_text(encoding="utf-8", errors="replace").splitlines():
        if m := re.match(r"DRAW (\d+) (\S+) (\d+) (\d+)$", line):
            draws.append((int(m[1]), m[2], int(m[3]), int(m[4])))
        elif m := re.match(r"SHOT (\d+) (\S+)$", line):
            shots.append((int(m[1]), m[2]))
    for k, (frame, i, x, y) in enumerate(draws):
        until = next((f for f, _, a, b in draws[k + 1:] if (a, b) == (x, y) and f > frame), 1 << 30)
        yield frame, i, x, y, [run / name for f, name in shots if frame < f <= until]


@lru_cache(64)
def screen(path):
    return np.asarray(Image.open(path).convert("RGB")).astype(int)


@lru_cache(None)
def ink(i, text):
    group = i.split(":")[0]
    return insert.picture(group, text, SHAPE[group])


def whole(shot, mask, x, y):
    """All ink in one colour, and its shadow in others?"""
    area = shot[y:y + mask.shape[0], x:x + mask.shape[1]]
    mask = mask[:area.shape[0], :area.shape[1]]
    shade = np.zeros_like(mask)
    shade[1:, 1:] = mask[:-1, :-1]
    on, off = area[mask], area[shade & ~mask]
    return bool(len(on) and (on == on[0]).all() and (off != on[0]).any(1).all())


def seen(runs):
    """({id: (shot, x, y)} of texts once whole on the screen, {id: [run]} of draws that never were)"""
    texts, good, bad = insert.english(insert.script()), {}, {}
    for run in sorted(p.parent for p in runs.glob("*/log.txt")):
        for _, i, x, y, shots in events(run):
            if i in good or i.split(":")[0] not in SHAPE or i not in texts:
                continue
            hit = next((s for s in shots if s.is_file() and whole(screen(s), ink(i, texts[i]), x, y)), None)
            if hit:
                good[i] = (hit, x, y)
            else:
                bad.setdefault(i, []).append(run.name)
    return good, {i: r for i, r in bad.items() if i not in good}


if __name__ == "__main__":
    if sys.argv[1:2] == ["strings"] and len(sys.argv) == 3:
        Path(sys.argv[2]).write_text("".join(f"{i}\t{a:x}\n" for i, a in addresses().items()), encoding="utf-8")
    elif sys.argv[1:2] == ["check"]:
        good, bad = seen(Path(sys.argv[2]) if len(sys.argv) > 2 else RUNS)
        for i, where in bad.items():
            print(f"{i}: drawn in {', '.join(sorted(set(where))[:4])}, never whole in a shot")
        print(f"cover: {len(good)} strips and descriptions whole on the screen, {len(bad)} not")
        sys.exit(bool(bad))
    else:
        sys.exit(__doc__)
