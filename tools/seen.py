"""Compare shots of the string viewer with the pictures the build drew: every ink pixel must be on the screen.

    python -X utf8 tools/seen.py [--marker]     -> reads work/qa/warp/msg_*/m<id>.png; exit 1 if one differs or is missing

Take the shots first, on the disc to check (blocks of 60, docs/debug.md):
    ROM=build/marker.cue bash tools/debug/try.sh 9000 "$(python -X utf8 tools/seen.py blocks)" """
import json
import sys

import numpy as np
from PIL import Image

import archive
import insert
import messages

SHOTS = archive.ROOT / "work/qa/warp"
ORIGINS = (28, 168), (100, 24), (100, 168)  # of the picture on the screen: bottom box, top box, bottom with a nameplate
SHAPE = (48, 14 * messages.COLS)
WHITE = 240
NO_EVENT = {"3138", "3139", "15097"}  # no event shows them, so the viewer has no speaker for them


def blocks():
    """Viewer scenes of 60 messages that cover all texts."""
    ids = [int(i) for i, e in insert.script().items() if e["box"] == "dialogue" and i not in NO_EVENT]
    out = []
    for chapter in sorted({i // 1000 for i in ids}):
        own = [i for i in ids if i // 1000 == chapter]
        out += [f"msg_{own[n]:d}_{own[min(n + 59, len(own) - 1)]:d}" for n in range(0, len(own), 60)]
    return out


def shown(shot, ink, origins=ORIGINS):
    """Is all of the ink on the screen, in the ink's colour, in one of the boxes?"""
    rows, cols = np.nonzero(ink)
    return any((shot[rows + y, cols + x] >= WHITE).all() for x, y in origins)


def compare(shots, texts):
    """(messages compared, problems) of the viewer's shots in the folder shots."""
    bad, seen = [], 0
    for block in blocks():
        first, last = map(int, block.split("_")[1:])
        for i in map(str, range(first, last + 1)):
            if i not in texts or i in NO_EVENT:
                continue
            path = shots / block / f"m{int(i):05d}.png"
            if not path.is_file():
                bad.append(f"{i}: no shot {path.relative_to(archive.ROOT)}")
                continue
            seen += 1
            if not shown(np.asarray(Image.open(path).convert("RGB")).min(2), insert.picture("dialogue", texts[i], SHAPE)):
                bad.append(f"{i}: the screen lacks part of {texts[i]!r}")
    return seen, bad


if __name__ == "__main__":
    if sys.argv[1:] == ["blocks"]:
        print(*blocks())
        sys.exit()
    if sys.argv[1:] not in ([], ["--marker"]):
        sys.exit(__doc__)
    entries = insert.script()
    texts = insert.marker(entries) if sys.argv[1:] else insert.english(entries)
    count, bad = compare(SHOTS, texts)
    print(*bad[:40], f"seen: {count} messages compared, {len(bad)} problems", sep="\n")
    sys.exit(bool(bad))
