"""Dialogue messages: glyph pictures, not character codes (docs/re/dialogue.md).

    python -X utf8 tools/messages.py list            -> id, sector, lines, voice sectors
    python -X utf8 tools/messages.py sheets OUTDIR    -> numbered PNG sheets of every message picture"""
import struct
import sys
from pathlib import Path

import archive

CELLS, COLS = 42, 14  # 3 lines of 14 cells; a cell is 14 columns of 16 pixels
TEXT = CELLS * COLS * 4  # 0x930 bytes, 2bpp, leftmost/topmost pixel in the high bits
TABLES = 0x80169DB0 - archive.LOAD


def messages():
    """[(id, sector, voice sectors)]; id = 1001 + 1000 * chapter + n, as FUN_80187f54 looks it up."""
    exe = archive.EXE.read_bytes()
    out = []
    for ch, (_, base) in enumerate(archive.directory(exe)[1]):
        p = struct.unpack_from("<I", exe, TABLES + ch * 4)[0] - archive.LOAD
        n = 0
        while True:  # the offsets rise until the table ends
            off, nxt = struct.unpack_from("<2H", exe, p + n * 2)
            if nxt <= off:
                break
            out.append((1001 + ch * 1000 + n, base + off, nxt - off - 2))
            n += 1
    return out


def picture(block):
    """Array [42 cells][16 rows][14 columns] of values 0-3; the disc stores each cell column by column."""
    import numpy as np
    b = np.frombuffer(block[:TEXT], np.uint8)
    p = np.stack([b >> 6, b >> 4 & 3, b >> 2 & 3, b & 3], 1).reshape(CELLS, COLS, 16)
    return p.transpose(0, 2, 1)


def lines(block):
    """The picture as the box shows it: 48 rows (3 lines of 16) x 196 columns."""
    return picture(block).reshape(3, 14, 16, COLS).transpose(0, 2, 1, 3).reshape(48, 14 * COLS)


if __name__ == "__main__":
    msgs = messages()
    with open(archive.DAT, "rb") as f:
        if sys.argv[1:2] == ["list"]:
            for i, sec, voice in msgs:
                f.seek(sec * 2048 + TEXT)
                print(i, f"{sec:x}", struct.unpack(">I", f.read(4))[0], voice)
        elif sys.argv[1:2] == ["sheets"]:
            from PIL import Image, ImageDraw
            out = Path(sys.argv[2])
            out.mkdir(parents=True, exist_ok=True)
            per = 24
            for k in range(0, len(msgs), per):
                im = Image.new("L", (2 * 250, per // 2 * 52), 60)
                d = ImageDraw.Draw(im)
                for j, (i, sec, _) in enumerate(msgs[k:k + per]):
                    x0, y0 = j % 2 * 250, j // 2 * 52
                    d.text((x0 + 2, y0 + 16), str(i), 255)
                    f.seek(sec * 2048)
                    im.paste(Image.fromarray(lines(f.read(TEXT)) * 85), (x0 + 40, y0 + 2))
                im.resize((im.width * 2, im.height * 2), 0).save(out / f"m{msgs[k][0]}.png")
        else:
            sys.exit(__doc__)
