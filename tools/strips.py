"""1bpp text pictures (0 = ink): the strips in file 829 and the full-file pictures (docs/re/strips.md).

    python -X utf8 tools/strips.py sheets OUTDIR"""
import sys
from pathlib import Path

import numpy as np

import archive

STRIPS = 829
STAGES = 1169  # stage titles, 19 bytes per row
# name: (offset in file 829, end, bytes per row); every strip is 16 rows
GROUPS = {
    "class": (0x0, 0x6E0, 11),
    "stat": (0x6E0, 0xCE0, 8),
    "user": (0xCE0, 0x13A0, 9),
    "spell": (0x13A0, 0x4FA0, 15),
    "name_wa": (0x4FA0, 0x55D0, 11),  # "<name>は", the subject of the level-up and new-spell boxes (guess)
    "name": (0x55D0, 0x6890, 10),
    "digit": (0x6890, 0x6950, 1),
    "unit": (0x6950, 0xAAF0, 14),
    "status": (0xAAF0, 0xADF0, 4),
    "item": (0xADF0, 0x14C60, 15),
}
# name: (first file, last file, bytes per row, rows)
FILES = {
    "itemdesc": (830, 1007, 36, 64),
    "spelldesc": (1008, 1073, 36, 64),
    "unitdesc": (1074, 1147, 36, 64),
    "day": (1151, 1168, 32, 64),
}


def read(i):
    a, b = archive.directory()[0][i]
    with open(archive.DAT, "rb") as f:
        f.seek(a * 2048)
        return f.read((b - a) * 2048)


def bitmap(b, stride):
    """Rows of 0/255 (ink = 255)."""
    return (1 - np.unpackbits(np.frombuffer(b, np.uint8)).reshape(-1, stride * 8)) * 255


def strips():
    """{group: [bitmap]}"""
    b = read(STRIPS)
    out = {}
    for name, (lo, hi, s) in GROUPS.items():
        out[name] = [bitmap(b[o:o + s * 16], s) for o in range(lo, hi - s * 16 + 1, s * 16)]
    for name, (lo, hi, s, rows) in FILES.items():
        out[name] = [bitmap(read(i)[:s * rows], s) for i in range(lo, hi + 1)]
    b, n = read(STAGES), 19 * 16
    out["stage"] = [bitmap(b[o:o + n], 19) for o in range(0, len(b) - n + 1, n) if any(b[o:o + n])]
    return out


if __name__ == "__main__":
    from PIL import Image, ImageDraw
    if sys.argv[1:2] != ["sheets"]:
        sys.exit(__doc__)
    out = Path(sys.argv[2])
    out.mkdir(parents=True, exist_ok=True)
    for name, pics in strips().items():
        h, w = pics[0].shape
        cols, rows = max(1, 640 // (w + 34)), max(1, 640 // (h + 4))
        for k in range(0, len(pics), cols * rows):
            im = Image.new("L", (cols * (w + 34), rows * (h + 4)), 90)
            d = ImageDraw.Draw(im)
            for j, p in enumerate(pics[k:k + cols * rows]):
                x, y = j // rows * (w + 34), j % rows * (h + 4)
                d.text((x + 2, y + 2), str(k + j), 255)
                im.paste(Image.fromarray(p.astype(np.uint8)), (x + 30, y + 2))
            im.resize((im.width * 2, im.height * 2), 0).save(out / f"{name}_{k:03d}.png")
