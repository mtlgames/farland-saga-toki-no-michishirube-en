"""Redraw the Japanese inside tile screens and row-by-row pictures (docs/re/graphics.md) from gfx/*.tsv and art.py.

    python -X utf8 tools/gfx.py check                -> every row draws and every file still fits; exit 1 if not
    python -X utf8 tools/gfx.py preview OUTDIR [N..]  -> NNNN.png: original above English, 2x

gfx/*.tsv: file, x, y, w, h, align, text, options. x y w h is the box of the Japanese ink. It is cleared to the
commonest colour of each of its rows, then the English is drawn centred on the box (c), from its left edge (l) or up to
its right edge (r). {..} in a text is the greyed-out state: shadow colour, no shadow. Options, separated by spaces:
ink=N shadow=N|none (palette indices),also=N,N (more indices to clear), top=N (row of the text cell), clear=all (every pixel
of the box goes), font=2 (double size). An empty text only clears. build.py calls patch()."""
import re
import struct
import sys
from pathlib import Path

import numpy as np
from PIL import Image

import archive
import art
import font
import gfx_over
import screens

TABLES = archive.ROOT / "gfx"
INK, SHADOW = 2, 1
# Columns the game puts text in, moved: (address of the addiu, old column, new column).
COLUMNS = [
    (0x801B5E9C, 0x1A, 0x1E), (0x801B5EBC, 0x1D, 0x1A),  # FUN_801b5bc0, a save's day: number, 日目 -> Day, number
    (0x801B2C80, 8, 10), (0x801B2CAC, 8, 10),  # FUN_801b2b10, shop: how many you own, cell cleared and drawn (file 1178)
    (0x801B3BAC, 1, 6),  # FUN_801b3afc: the spell stands behind "learned" (file 1197)
    (0x801B3D4C, 7, 10),  # FUN_801b3c98: the number stands behind "reached level" (file 1196)
]


def rows():
    """[(where, file, (x, y, w, h), align, text, options)]"""
    out = []
    for path in sorted(TABLES.glob("*.tsv")):
        for n, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            if not line or line.startswith("#"):
                continue
            c = line.split("\t")
            if len(c) not in (6, 7, 8):  # empty text and options at the end may be missing
                raise ValueError(f"{path.name}:{n}: {len(c)} columns, not 8")
            text, options = (c[6:] + ["", ""])[:2]
            out.append((f"{path.name}:{n}", int(c[0]), tuple(map(int, c[1:5])), c[5], text,
                        dict(o.split("=") for o in options.split())))
    return out


def pixels(i, b):
    """Palette indices of the picture in file i, and its palette (None: the UI palette)."""
    if i in screens.LINEAR:
        w, skip = screens.LINEAR[i]
        return np.frombuffer(b, np.uint8, (len(b) - skip) // w * w, skip).reshape(-1, w).copy(), \
            screens.palette(b) if skip else None
    w, h, pal, m, t = screens.parse(b)
    t = t[:len(t) // 64 * 64].reshape(-1, 8, 8)
    return t[m // 2].transpose(0, 2, 1, 3).reshape(h * 8, w * 8), pal


def encode(i, b, new):
    """File b with its picture replaced. Cells that did not change keep their tile; the others take the tiles that
    fell free, then new ones up to the end of the file's last sector."""
    if i in screens.LINEAR:
        skip = screens.LINEAR[i][1]
        return b[:skip] + new.tobytes() + b[skip + new.size:]
    w, h, _, m, t = screens.parse(b)
    size, at = struct.unpack_from(">2I", b, 8)
    tiles = [x.tobytes() for x in t[:len(t) // 64 * 64].reshape(-1, 64)]
    cells = [x.tobytes() for x in new.reshape(h, 8, w, 8).transpose(0, 2, 1, 3).reshape(-1, 64)]
    refs = (m // 2).ravel().copy()
    changed = [n for n, c in enumerate(cells) if tiles[refs[n]] != c]
    kept = set(np.delete(refs, changed).tolist())
    known = {tiles[k]: k for k in sorted(kept, reverse=True)}
    free = [k for k in range(len(tiles)) if k not in kept][::-1]
    for n in changed:
        if cells[n] not in known:
            if not free:
                free.append(len(tiles))
                tiles.append(b"")
            known[cells[n]] = free.pop()
            tiles[known[cells[n]]] = cells[n]
        refs[n] = known[cells[n]]
    data = b"".join(x or bytes(64) for x in tiles)
    if at + len(data) > len(b):
        raise ValueError(f"file {i}: {len(tiles)} tiles, room for {(len(b) - at) // 64}")
    data = data.ljust(size, b"\0") if len(data) < size else data
    out = bytearray(b)
    struct.pack_into(">I", out, 8, len(data))
    start = at - w * h * 2 & ~15  # the map stands right behind header and palette
    start = 16 + (0x200 if start >= 0x210 else 0)
    out[start:start + w * h * 2] = (refs * 2).astype(">u2").tobytes()
    out[at:at + len(data)] = data
    return bytes(out)


def line_mask(text, scale):
    """(ink, grey) bool arrays, 13 rows, of one line with {greyed} parts."""
    parts = [p for p in re.split(r"(\{[^}]*\})", text) if p]
    ink, grey = [], []
    for n, p in enumerate(parts):
        off = p.startswith("{")
        p = p.strip("{}")
        width = font.width(p + "|") - font.width("|")  # with the gap behind the last glyph
        if n == len(parts) - 1:
            width -= 1
        a = font.draw([p], (font.ROWS, width), 0, 0)
        ink.append(a & (not off))
        grey.append(a & off)
    return tuple(np.kron(np.concatenate(x, 1), np.ones((scale, scale), bool)) for x in (ink, grey))


def draw(px, box, align, text, opt):
    """One table row on the picture, in place."""
    x, y, w, h = box
    ink, scale = int(opt.get("ink", INK)), int(opt.get("font", 1))
    shadow = int(opt.get("shadow", SHADOW)) if opt.get("shadow") != "none" else None
    lettering = {ink, *([] if shadow is None else [shadow]), *map(int, filter(None, opt.get("also", "").split(",")))}
    area = (slice(y, min(y + h + 1, px.shape[0])), slice(x, min(x + w + 1, px.shape[1])))  # the shadow is 1 px longer
    old = px[area]
    paper = np.zeros(px.shape[0], int) - 1
    for r, row in enumerate(old):
        rest = row[~np.isin(row, list(lettering))]
        if len(rest):
            paper[y + r] = np.bincount(rest).argmax()
    if (paper[area[0]] < 0).any():
        raise ValueError("a row of the box holds nothing but lettering")
    page = np.repeat(paper[area[0]][:, None], old.shape[1], 1)
    px[area] = page if opt.get("clear") == "all" else np.where(np.isin(old, list(lettering)), page, old)
    if not text:
        return
    on, grey = line_mask(text, scale)
    wide = on.shape[1]
    left = {"l": x, "r": x + w - wide, "c": x + (w - wide) // 2}[align]
    cell = (y - 1) // 8 * 8 if (y - 1) % 8 < 3 else y - 1
    top = int(opt.get("top", cell)) + 2
    used = np.flatnonzero((on | grey).any(1))
    if left < 0 or left + wide > px.shape[1] or top < 0 or top + used[-1] >= px.shape[0]:
        raise ValueError(f"{wide} px leaves the picture")
    on, grey = on[:used[-1] + 1], grey[:used[-1] + 1]
    sheet = px[top:top + len(on) + 1, left:left + wide + 1]
    fall = np.zeros((len(on) + 1, wide + 1), bool)
    fall[1:, 1:] = on & (shadow is not None)
    fall = fall[:sheet.shape[0], :sheet.shape[1]]
    mark = fall.copy()
    mark[:len(on), :wide] |= on | grey
    for r in np.flatnonzero(mark.any(1)):  # only plain paper may be drawn on
        row = sheet[r]
        want = paper[top + r]
        if want < 0:
            want = np.bincount(row).argmax()
        if (row[mark[r]] != want).any():
            raise ValueError(f"{wide} px runs over the frame or a neighbour (row {top + r})")
    if shadow is not None:
        sheet[fall] = shadow
        sheet[:len(on), :wide][grey] = shadow
    sheet[:len(on), :wide][on] = ink


def leftovers(old, new, box, opt, cleared):
    """[(x, y)] of old lettering that still touches a row's box from outside: the box missed a stroke of it.
    What is larger than a letter (the box's height) or runs on for more than 8 px is a frame or a line of the picture.
    cleared: the pixels inside any row's box."""
    x, y, w, h = box
    top, left, bottom, right = y - 8, x - 8, y + h + 9, x + w + 9
    ink = np.zeros(old.shape, bool)
    for r in range(max(top, 0), min(bottom, old.shape[0])):
        part = slice(max(left, 0), right)
        if opt.get("clear") == "all":  # lettering in many colours: whatever is not the paper of its row
            ink[r, part] = old[r, part] != np.bincount(new[r, part]).argmax()
        else:
            ink[r, part] = np.isin(old[r, part], [int(opt.get("ink", INK)), *(
                [] if opt.get("shadow") == "none" else [int(opt.get("shadow", SHADOW))]),
                *map(int, filter(None, opt.get("also", "").split(",")))])
    todo = {(int(c), int(r)) for r, c in np.argwhere(ink & ~cleared & (old == new))}
    out = []
    while todo:
        stroke = [todo.pop()]
        for c, r in stroke:
            near = {(c + i, r + j) for i in (-1, 0, 1) for j in (-1, 0, 1)} & todo
            todo -= near
            stroke += near
        across, down = ({p[k] for p in stroke} for k in (0, 1))
        art = max(len(across), len(down)) > h + 1 or across & {left, right - 1} or down & {top, bottom - 1}
        if not art and any(x - 1 <= c <= x + w + 1 and y - 1 <= r <= y + h + 1 for c, r in stroke):
            out += stroke
    return sorted(out)


def redraw(fs):
    """{file: (old pixels, new pixels, palette)}; collects every problem before raising."""
    out, bad, cleared = {}, [], {}
    for i, picture in {**art.PICTURES, 308: gfx_over.game_over}.items():
        old, pal = pixels(i, fs[i])
        out[i] = (old, picture(old, pal), pal)
    for where, i, box, align, text, opt in rows():
        if i not in out:
            old, pal = pixels(i, fs[i])
            out[i] = (old, old.copy(), pal)
        try:
            draw(out[i][1], box, align, text, opt)
        except ValueError as e:
            bad.append(f"{where}: file {i} {text!r}: {e}")
        x, y, w, h = box
        cleared.setdefault(i, np.zeros(out[i][0].shape, bool))[y:y + h + 1, x:x + w + 1] = True
    for where, i, box, _, text, opt in rows():
        left = leftovers(*out[i][:2], box, opt, cleared[i])
        if left:
            bad.append(f"{where}: file {i} {text!r}: Japanese left outside the box at {left[:6]}")
    if bad:
        raise ValueError("\n".join(bad))
    return out


def patch(dat, exe):
    """Write the redrawn files into the open copy dat, COLUMNS into the bytearray exe. Returns [(file, offset, length)]."""
    fs, done = screens.files(), []
    for at, old, new in COLUMNS:
        assert exe[at - archive.LOAD] == old, hex(at)
        exe[at - archive.LOAD] = new
        done.append(("exe", at - archive.LOAD, 1))
    for i, (_, new, _) in redraw(fs).items():
        data = encode(i, fs[i], new)
        assert len(data) == len(fs[i])
        dat.seek(archive.directory()[0][i][0] * 2048)
        dat.write(data)
        done.append(("dat", archive.directory()[0][i][0] * 2048, len(data)))
    return done


if __name__ == "__main__":
    files = screens.files()
    try:
        drawn = redraw(files)
        for i, (_, new, _) in drawn.items():
            assert (pixels(i, encode(i, files[i], new))[0] == new).all(), i
    except ValueError as e:
        sys.exit(str(e))
    if sys.argv[1:2] == ["preview"] and len(sys.argv) > 2:
        folder, only = Path(sys.argv[2]), set(map(int, sys.argv[3:]))
        folder.mkdir(parents=True, exist_ok=True)
        ui = screens.palette(files[screens.UI_PALETTE])
        for i, (old, new, pal) in drawn.items():
            if not only or i in only:
                im = Image.fromarray((ui if pal is None else pal)[np.concatenate([old, new])])
                im.resize((im.width * 2, im.height * 2), 0).save(folder / f"{i:04d}.png")
    elif sys.argv[1:] != ["check"]:
        sys.exit(__doc__)
    print(f"gfx: {len(drawn)} pictures redrawn")
