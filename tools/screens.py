"""Tile screens in FS2_FILE.DAT: header, palette, map, 8x8 tiles, all big-endian (docs/re/graphics.md).

    python -X utf8 tools/screens.py sheets OUTDIR [LO HI]    -> contact sheets of every tile screen
    python -X utf8 tools/screens.py one N OUT.png
    python -X utf8 tools/screens.py linear OUTDIR            -> the row-by-row 8bpp pictures that hold text"""
import struct
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

import archive

UI_PALETTE = 752  # used by the screens that carry none
# row-by-row pictures with text. file: (width, bytes of palette in front)
LINEAR = {23: (320, 0), 306: (1024, 512), **{i: (72, 0) for i in range(4278, 4303)}}


def palette(raw):
    c = np.frombuffer(raw[:512], ">u2").astype(int)
    return np.stack([(c >> s & 31) * 255 // 31 for s in (0, 5, 10)], 1).astype(np.uint8)


def parse(b):
    """(w, h, palette or None, map, tiles) or None. Map entries count 32-byte units, so 8bpp tiles step by 2."""
    if len(b) < 0x20:
        return None
    w, h, size, off = struct.unpack_from(">4I", b)
    if not (0 < w <= 256 and 0 < h <= 256 and size and off + size <= len(b)):
        return None
    extra = off - 16 - w * h * 2 & ~15  # the tiles start 16-byte aligned
    if extra not in (0, 0x200):
        return None
    pal = palette(b[16:16 + 512]) if extra else None
    m = np.frombuffer(b, ">u2", w * h, 16 + extra).reshape(h, w)
    return w, h, pal, m, np.frombuffer(b, np.uint8, size, off)


def render(b, ui):
    p = parse(b)
    if not p:
        return None
    w, h, pal, m, t = p
    n = len(t) // 64
    t = t[:n * 64].reshape(n, 8, 8)
    if not n:
        return None
    idx = np.minimum(m // 2, n - 1)
    px = t[idx].transpose(0, 2, 1, 3).reshape(h * 8, w * 8)
    return Image.fromarray((pal if pal is not None else ui)[px])


def files():
    dat = np.memmap(archive.DAT, np.uint8, "r")
    return [dat[a * 2048:b * 2048].tobytes() for a, b in archive.directory()[0]]


if __name__ == "__main__":
    fs = files()
    ui = palette(fs[UI_PALETTE])
    if sys.argv[1:2] == ["one"]:
        render(fs[int(sys.argv[2])], ui).save(sys.argv[3])
    elif sys.argv[1:2] == ["linear"]:
        out = Path(sys.argv[2])
        out.mkdir(parents=True, exist_ok=True)
        for i, (w, skip) in LINEAR.items():
            px = np.frombuffer(fs[i], np.uint8, (len(fs[i]) - skip) // w * w, skip).reshape(-1, w)
            Image.fromarray((palette(fs[i]) if skip else ui)[px]).save(out / f"l{i:04d}.png")
    elif sys.argv[1:2] == ["sheets"]:
        out = Path(sys.argv[2])
        out.mkdir(parents=True, exist_ok=True)
        lo, hi = (int(x) for x in sys.argv[3:5]) if len(sys.argv) > 3 else (0, len(fs) - 1)
        W = H = 1400
        im = Image.new("RGB", (W, H), (90, 0, 90))
        x = y = rowh = 0
        first = None
        found = []
        for i in range(lo, hi + 1):
            p = render(fs[i], ui)
            if p is None:
                continue
            found.append(i)
            p = p.crop((0, 0, min(p.width, W), min(p.height, H - 12)))
            if x + p.width > W:
                x, y, rowh = 0, y + rowh + 2, 0
            if y + p.height + 12 > H:
                im.save(out / f"t{first:04d}.png")
                im = Image.new("RGB", (W, H), (90, 0, 90))
                x = y = rowh = 0
                first = None
            first = i if first is None else first
            ImageDraw.Draw(im).text((x, y), str(i), (255, 255, 0))
            im.paste(p, (x, y + 11))
            x += max(p.width, 30) + 4
            rowh = max(rowh, p.height + 12)
        im.save(out / f"t{first:04d}.png")
        print(len(found), "tile screens:", *found)
    else:
        sys.exit(__doc__)
