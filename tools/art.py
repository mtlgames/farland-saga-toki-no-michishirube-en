"""Pictures whose lettering is part of the art (docs/re/graphics.md): profile cards of the attract mode, the lines of the
ending, the company line. Drawn at build time from the pixels on the disc and the fonts in fonts/, so the repo holds no
artwork. gfx.py calls PICTURES[file](pixels, palette) -> new pixels."""
from functools import lru_cache

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

import archive

FONTS = {"sans": "LiberationSans-Bold.ttf", "serif": "LiberationSerif-Regular.ttf"}
WHITE = (255, 255, 255)


@lru_cache(None)
def face(name, size):
    return ImageFont.truetype(str(archive.ROOT / "fonts" / FONTS[name]), size)


def indices(image, old, palette):
    """An RGB picture in the palette entries the original used, the nearest one for each pixel."""
    used = np.unique(old)
    rgb = np.asarray(image.convert("RGB")).astype(int).reshape(-1, 3)
    colours, back = np.unique(rgb, axis=0, return_inverse=True)
    far = ((colours[:, None] - palette[used].astype(int)[None]) ** 2).sum(2)
    return used[far.argmin(1)][back.ravel()].reshape(old.shape).astype(np.uint8)


def fitted(name, size, text, room):
    """The largest size up to `size` at which text is at most room pixels wide."""
    while face(name, size).getlength(text) > room:
        size -= 1
    return face(name, size)


def pattern(size, word, colour, font_size, step, angle=30):
    """The word, slanted, all over a black ground."""
    w, h = size
    out = Image.new("RGB", size)
    f = face("sans", font_size)
    wide = int(f.getlength(word)) + 4
    stamp = Image.new("L", (wide, font_size + 8))
    ImageDraw.Draw(stamp).text((2, 2), word, 255, f)
    stamp = stamp.rotate(angle, Image.BICUBIC, expand=True)
    for y in range(-stamp.height // 2, h, step[1]):
        for x in range(-stamp.width // 2, w, step[0]):
            out.paste(colour, (x, y), stamp)
    return out


def carrots(old, palette):
    """The black ground of Lulu's card with its carrots: the one no letter touches, at the place of each."""
    one = Image.fromarray(palette[old[181:226, 117:151]])
    mask = Image.fromarray((np.asarray(one).max(2) > 20).astype(np.uint8) * 255)
    out = Image.new("RGB", (160, 240))
    for x, y in ((7, -14), (72, 17), (127, 47), (-1, 55), (63, 86), (126, 112), (-1, 128), (56, 151), (117, 181), (-17, 192),
                 (50, 214), (141, -30)):
        out.paste(one, (x, y), mask)
    return out


def label(draw, x, y, text, size, room, align="l", name="sans"):
    f = fitted(name, size, text, room)
    left = {"l": x, "r": x - f.getlength(text), "c": x - f.getlength(text) / 2}[align]
    draw.text((round(left), y), text, WHITE, f, anchor="ls")


LABELS = "Sex", "Age", "Class", "Likes", "Dislikes"


def card(ground, name, values, top=86, step=22):
    """The upright card: name over five rows of label and value. A value of two lines takes two rows.
    The screen shows only the columns 8 to 152 of some cards."""
    draw = ImageDraw.Draw(ground)
    label(draw, 80, 54, name, 42, 140, "c")
    y = top
    for title, value in zip(LABELS, values):
        label(draw, 59, y, title, 13, 50, "r")
        label(draw, 62, y, ":", 13, 8)
        for line in value.split("\n"):
            label(draw, 70, y, line, 13, 81)
            y += step if line == value.split("\n")[-1] else 16
    return ground


def upright(word, colour, name, values, font_size=24, step=(110, 46)):
    return lambda old, palette: indices(card(pattern((160, 240), word, colour, font_size, step), name, values), old, palette)


def sarah(old, palette):
    ground = Image.new("RGB", (160, 240))
    f = face("sans", 74)
    stamp = Image.new("L", (220, 90))
    ImageDraw.Draw(stamp).text((110, 45), "FIST", 255, f, anchor="mm")
    stamp = stamp.rotate(38, Image.BICUBIC, expand=True)
    ground.paste((106, 0, 0), (80 - stamp.width // 2, 128 - stamp.height // 2), stamp)
    return indices(card(ground, "Sarah", ("Female", "16", "Brawler", "Strong guys", "Weak guys")), old, palette)


def radish(old, palette):
    ground = pattern((320, 120), "Carefree", (0, 74, 148), 17, (96, 34))
    draw = ImageDraw.Draw(ground)
    label(draw, 160, 50, "Radish", 40, 240, "c")
    for n, (title, value) in enumerate(zip(LABELS, ("Female", "39 (looks 20)", "Siren", "Reading", "Singing"))):
        x, y = (58, 75 + 19 * n) if n < 3 else (236, 75 + 19 * (n - 3))
        label(draw, x, y, title, 14, 60, "r")
        label(draw, x + 5, y, ":", 14, 8)
        label(draw, x + 13, y, value, 14, 100 if n < 3 else 68)
    return indices(ground, old, palette)


def lulu(old, palette):
    return indices(card(carrots(old, palette), "Lulu", ("A girl", "7", "Half-elf", "Mama", "Carrots")), old, palette)


sophia = upright("Good Mom", (106, 0, 0), "Sophia", ("Female", "Unknown", "Elf", "Lulu", "Men"), 20)


def both(old, palette):
    """The sheet with Lulu's and Sophia's pictures and copies of their two cards."""
    new = old.copy()
    for x, draw in ((640, lulu), (800, sophia)):
        new[:240, x:x + 160] = draw(old[:240, x:x + 160], palette)
    return new


def glowing(*lines, size, pitch=21):
    """White lines with the dark blue glow of the ending: two from the left edge, one in the middle."""
    def draw(old, palette):
        h, w = old.shape
        ink = Image.new("L", (w, h))
        d = ImageDraw.Draw(ink)
        first = h // 2 - pitch * (len(lines) - 1) // 2 + size // 3
        for n, text in enumerate(lines):
            f = fitted("serif", size, text, w - 6)
            left = 3 if len(lines) > 1 else round((w - f.getlength(text)) / 2)
            d.text((left, first + n * pitch), text, 255, f, anchor="ls")
        glow = ink.filter(ImageFilter.GaussianBlur(1.6)).point(lambda v: min(255, v * 2))
        out = Image.composite(Image.new("RGB", (w, h), (0, 0, 70)), Image.new("RGB", (w, h)), glow)
        out.paste(WHITE, (0, 0), ink)
        return indices(out, old, palette)
    return draw


def company(old, palette):
    out = Image.new("RGB", old.shape[::-1])
    d = ImageDraw.Draw(out)
    grey = (205, 205, 205)
    d.text((5, 17), "Planned, developed and sold by", grey, face("sans", 10), anchor="ls")
    d.text((236, 17), "TGL Co., Ltd.", grey, face("sans", 12), anchor="rs")
    return indices(out, old, palette)


PICTURES = {
    0: glowing("Where would you like to go?", size=22),
    1: glowing("The time in which we live,", "the place where we once lived", size=18),
    2: glowing("To the Atracta of the present...", size=17),
    11: company,
    255: upright("Runaway", (16, 0, 139), "Alice", ("A girl", "17", "Healer", "Cute dresses", "Snakes, frogs")),
    257: radish,
    263: upright("Unlucky", (8, 0, 180), "Al", ("Male", "16 (?)", "Swordsman", "Karin", "Monsters")),
    265: sarah,
    268: lulu,
    269: sophia,
    286: upright("Lively", (115, 0, 0), "Karin", ("A girl!", "16!", "Super-cute\nmage", "Shopping", "Dark, narrow\nplaces"),
                 22, (84, 40)),
    306: both,
}
