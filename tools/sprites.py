"""Sprite files of FS2_FILE.DAT, little-endian (docs/re/graphics.md): sheets to look for text in them.

    python -X utf8 tools/sprites.py sheets OUTDIR [LO HI] [--first N]    N = frames per file (default 4)"""
import struct
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

import screens

PALETTE = 754  # good enough to read shapes; the real palette differs per scene


def frames(b):
    """[index array] or None when b is no sprite file."""
    if len(b) < 0x40:
        return None
    count = struct.unpack_from("<H", b, 4)[0]
    table, _, _, tiles = struct.unpack_from("<4I", b, 0x10)
    if not (0 < count < 512 and 0x20 <= table < len(b) and 0x20 <= tiles < len(b) and table + count * 4 <= len(b)):
        return None
    t = np.frombuffer(b, np.uint8, (len(b) - tiles) // 64 * 64, tiles).reshape(-1, 8, 8)
    out = []
    for p in struct.unpack_from(f"<{count}I", b, table):
        if not 0x20 <= p <= len(b) - 6:
            return None
        h, w = b[p], b[p + 1]
        if not (0 < w <= 64 and 0 < h <= 64 and p + 6 + w * h * 2 <= len(b)):
            return None
        idx = np.frombuffer(b, "<u2", w * h, p + 6).astype(int)
        if idx.max() >= len(t):
            return None
        out.append(t[idx].reshape(h, w, 8, 8).transpose(0, 2, 1, 3).reshape(h * 8, w * 8))
    return out


if __name__ == "__main__":
    args = sys.argv[1:]
    keep = 4
    if "--first" in args:
        k = args.index("--first")
        keep = int(args[k + 1])
        del args[k:k + 2]
    if args[:1] != ["sheets"]:
        sys.exit(__doc__)
    out = Path(args[1])
    out.mkdir(parents=True, exist_ok=True)
    fs = screens.files()
    lo, hi = (int(x) for x in args[2:4]) if len(args) > 2 else (0, len(fs) - 1)
    pal = screens.palette(fs[PALETTE])
    W = H = 1400
    im = Image.new("RGB", (W, H), (90, 0, 90))
    x = y = rowh = 0
    first, good, bad, seen = None, 0, [], set()
    for i in range(lo, hi + 1):
        if screens.parse(fs[i]) or not any(fs[i]):
            continue
        fr = frames(fs[i])
        if fr is None:
            bad.append(i)
            continue
        good += 1
        for f in fr[::max(1, len(fr) // keep)][:keep]:
            if f.tobytes() in seen:
                continue
            seen.add(f.tobytes())
            f = f[:min(f.shape[0], H - 12)]
            p = Image.fromarray(pal[f])
            if x + max(p.width, 26) > W:
                x, y, rowh = 0, y + rowh + 2, 0
            if y + p.height + 12 > H:
                im.save(out / f"p{first:04d}.png")
                im = Image.new("RGB", (W, H), (90, 0, 90))
                x = y = rowh = 0
                first = None
            first = i if first is None else first
            ImageDraw.Draw(im).text((x, y), str(i), (255, 255, 0))
            im.paste(p, (x, y + 11))
            x += max(p.width, 26) + 2
            rowh = max(rowh, p.height + 12)
    if first is not None:
        im.save(out / f"p{first:04d}.png")
    print(good, "sprite files; not sprites:", *bad)
