"""The second game-over screen (file 308): the stamps of the ground and Al's apology in English. Everything in front of
the stamps is cut out by the outlines below and copied from the disc's pixels."""
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

import art

ORANGE, RED, TAN = (197, 106, 0), (197, 0, 0), (200, 188, 180)
SHADE = (65, 35, 0)


def pts(text):
    return [tuple(map(float, p.split(","))) for p in text.split()]


KARIN = pts(
    # bow and ribbon
    "189.5,34.5 191,32 194,30 197.5,30 203,33 208.5,37 214,37.5 220,37 227,35 234,34 240,34.5 244.5,42 245,45 244,51 "
    "242,53 241,56 244,58.5 250,62.5 257,65 265,66 273,65.5 280,62.5 286,58.5 292,56 298,56 304,58.5 308,61 308,63 "
    "305,64 304,67 303,67 302,63 299,60 294.5,58.5 290,60.5 284,65 277,70 270,72.5 262,73 255,70.5 249,66 243,61 240,58.5 "
    # hair, right side, and the two locks
    "240,62 243,70 247,75 252,82 259,88 266,90.5 273,91.5 280,92.5 290,93 298,95.5 303,98.5 306.5,102 307.5,110 "
    "305,114 301,118 298,122 295.5,126 294,131 295,135 298,138 301.5,142 302.5,146 301.5,148 299,150.5 296,154 "
    "297,150 299,145.5 297,142.5 292,140 287,135 285,133.5 283,139 284.5,143 289,147 292,149.5 291,151.5 288,150.5 "
    "285,149.5 "
    # pompom
    "286,151 289,154 291,158 293,162 293,169 290,172.5 286,175.5 281,177 277,176 274,177.5 272,175 270,173 267,169 "
    "265,166 265,162 266.5,159 266,157.5 "
    # lower edge of the scarf end, then back along the hair above it
    "264,159 255,160.5 250,160 "
    # boots
    "242,159 236,157 232,158 234,160 238,164 239,167.5 243,170 248,175 250.5,179 250,182.5 247,185 242,186 239,185.5 "
    "240,188 244,192 247,196 248,201 246.5,206 243,209.5 238,211 234,210 230,207 226.5,204 225,202 222,199 218,197 "
    "216,193.5 212,193.5 209,196.5 205,197 "
    # inside Al's part
    "200,200 185,195 165,185 162.5,171 162.5,164 165,160 161,157 158,154 "
    # red flap and ribbon, sleeve, long lock
    "165,150 170,146 176,139 182,134 185,132 183,131 180.5,130 180,127.5 182,125 182.5,122 180,120 178.5,118 182,116.5 "
    "179,114.5 176.5,112 176,107.5 175.5,104 176,102 174,103 170,104 165,106 161,109 160,114 160,117 157,120 159,122 "
    "158,126 156,125 154.5,121 153,117 153,113 154,108 155.5,101 158,96 154.5,108 153.5,116 153.5,108 156,102 160,97.5 "
    "165,94 170,92.5 175,91 178,91 177,89 174,88 171,86.5 170,83 169,80 166,84 165,82 166,77 168,71 171.5,66 176,62 "
    # top of the head
    "180,57 184,53 188,50 189.5,44.5")
# the lock that hangs left of the sleeve
LOCK = pts("178,91 172,92 165,94 160,97.5 156,102 154,108 153,113 153,117 154.5,121 156,125 158,126 158.5,122 157.5,120 "
           "159,117.5 160.5,114 161.5,109 165,106 170,104 174,103 178,101 184,97 182,92")
AL = pts(
    "100,178 101,170 102.5,166 105,162 110,159 116,157 124,155.5 127,151 128,150 128,154 134,154.5 134,156 136.5,149 "
    "146.5,151 148,145 156.5,148.5 155,153.5 164,156 162,165 164,164 185,180 200,196 206,198 207,205 206,214 202,219 "
    "198,220.5 194,221.5 186,220.5 180,221 175,224 169,225 166,230 164,232 161,230.5 160,229 157,229.5 155.5,226.5 "
    "153.5,226 150,227 148,225 147,224 146,220 147,217 145,216.5 140,218.5 134,220 122,220 116,217 110,215 108,210 "
    "106,209 100,210 95,210 93,212 93,221 91,221 91,213 87,212 85,219 80,221 76,224 73,224 72,220.5 75,216 76,213 "
    "72,213 68,217 66,220.5 61,220 56,217 53.5,214 53.5,208 57,203 62,201 60,199 59,196 61,191 67,192 71,187.5 79,189.5 "
    "77,195 82,199.5 81,202 84,201 88,194 92,195 93,189 98,186")
PUFF = pts("108.5,110 110.5,109 111,105 115,101 120,100 124,101 126.5,103 129,100.5 133,100 137,101.5 139.5,105 "
           "140.5,110 144,113 147,116 148,121 146.5,124 143,125 146,128 145,130 150,135 156,141 158,143.5 166,149 "
           "164,149.5 156,144.5 152,142 145,135.5 140,132 135,128 130,127 127,128.5 122,128 119,125 117,122 113,121 "
           "109.5,118 108,114")
# ground seen between her hair and the end of the scarf
GAP = pts("230,140 238,140 245,143 253,143.5 260,142 264,143 265.5,146 263,146.5 261,147 262,149 265,149 268,147 "
          "270,150 268,154 262,152 254,151 245,148.5 236,144")
# the two hairs that stick out of Al's head (lines, 2 pixels wide)
HAIRS = [pts("75,188 80,184.5 88,182.5 97,182.5 104,184.5 112,187.5"),
         pts("115,192.5 104,195 97,200 93,207 91.5,215 92,221")]
BUBBLE = pts("37.2,152.8 36.7,158.3 37.8,164 41,169.5 45.5,174 52,178 59,180.5 68,181 76.7,180 80.5,178.3 83,180.5 "
             "87,180.5 83,177 83,175.5 89,173 95.5,169 100,165 103,161 104,157 103.5,152 102,147 99,141.7 94.4,135 "
             "86.7,130 77.8,128 69,129 60,131 52,135 45.5,140.5 40,146.7")


def mask(polygons, lines=()):
    big = Image.new("L", (1280, 960))
    d = ImageDraw.Draw(big)
    for p in polygons:
        d.polygon([(x * 4, y * 4) for x, y in p], 255)
    for p in lines:
        d.line([(x * 4, y * 4) for x, y in p], 255, 8, "curve")
    return np.asarray(big)[2::4, 2::4] > 0


def grow(m, n=1):
    for _ in range(n):
        p = np.pad(m, 1)
        m = p[1:-1, 1:-1] | p[:-2, 1:-1] | p[2:, 1:-1] | p[1:-1, :-2] | p[1:-1, 2:]
    return m


def front(rgb):
    """Where the pixels of the original stay."""
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    figures = mask([KARIN, LOCK, AL, PUFF]) & ~mask([GAP])
    ground = (np.abs(rgb - ORANGE).sum(2) < 20) | (np.abs(rgb - RED).sum(2) < 20)
    edge = figures & grow(~figures, 2)
    figures &= ~(edge & ground)
    figures |= mask([], HAIRS) & ~ground

    # the logo: white outline and blue bands; the thin grey stripes between two bands are closed vertically
    box = mask([pts("5,4 158,4 158,95 5,95")])
    logo = box & ((rgb.min(2) >= 222) | (b > r + 35) | ((b > r + 8) & (r < 60)))
    near = lambda s: np.roll(logo, s, 0) | np.roll(logo, 2 * s, 0)
    logo |= near(1) & near(-1)
    logo |= box & grow(logo) & (r > 200) & (g > 135) & (b > 80)  # the outline's soft rim
    logo |= box & grow(logo) & (rgb.max(2) < 60) & (b >= r)  # black in the blue bands, not the brown shadow

    # the two small marks: thin lines on plain orange
    marks = mask([pts("159,32 182,32 182,53 159,53"), pts("248,23 266,23 266,41 248,41")])
    marks &= (np.abs(rgb - ORANGE).sum(2) > 20) & (r < 185) & (g > 40) & (rgb.min(2) < 120)  # no stamp red, tan or their blends
    return figures | marks, logo


def stamps():
    """The orange ground with JUDGMENT! on a lattice close to the original's (25,44 / 112,-7), with steps of whole
    tiles so that the stamps share them: the file has room for about 1040."""
    k = 4
    w, h = 86 * k, 23 * k
    f = art.face("sans", 110)
    text = "JUDGMENT!"
    ink = f.getbbox(text, stroke_width=2)
    word = Image.new("L", (ink[2] - ink[0], ink[3] - ink[1]))
    ImageDraw.Draw(word).text((-ink[0], -ink[1]), text, 255, f, stroke_width=2, stroke_fill=255)
    one = Image.new("L", (w + 16 * k, h + 16 * k))
    one.paste(word.resize((w, h), Image.LANCZOS), (8 * k, 8 * k))
    red = one.rotate(30, Image.BICUBIC, expand=True)
    rim = one.filter(ImageFilter.MaxFilter(2 * 6 + 1)).rotate(30, Image.BICUBIC, expand=True)

    size = (320 * k, 240 * k)
    reds, rims = Image.new("L", size), Image.new("L", size)
    for i in range(-8, 9):
        for j in range(-5, 6):
            x = 46 + i * 24 + j * 112
            y = 132 + i * 40 - j * 8  # phase that leaves the faint puff by the logo on plain orange
            at = (round(x * k - red.width / 2), round(y * k - red.height / 2))
            reds.paste(255, at, red)
            rims.paste(255, at, rim)
    shade = Image.new("L", size)
    shade.paste(rims, (-5 * k, 5 * k))
    shade = shade.filter(ImageFilter.GaussianBlur(2 * k)).point(lambda v: v * 6 // 10 if v > 60 else 0)  # faint tails cost tiles
    out = Image.new("RGB", size, ORANGE)
    out.paste(SHADE, (0, 0), shade)
    out.paste(TAN, (0, 0), rims)
    out.paste(RED, (0, 0), reds)
    return out.resize((320, 240), Image.BOX)


def apology(colour, edge):
    """The bubble's inside at 4x with the two lines, each letter a little off like handwriting."""
    k = 4
    layer = Image.new("L", (90 * k, 60 * k))
    f = art.face("sans", 17 * k)
    for text, cx, cy in (("I'm", 45, 19), ("sorry~", 46, 38)):
        x = cx * k - (f.getlength(text) + (len(text) - 1) * k // 2) / 2
        for n, c in enumerate(text):
            g = Image.new("L", (30 * k, 34 * k))
            ImageDraw.Draw(g).text((15 * k, 17 * k), c, 255, f, anchor="mm" if c in "'~" else "ms", stroke_width=1,
                                   stroke_fill=255)
            g = g.rotate((4, -5, 3, -3, 5, -4)[n % 6], Image.BICUBIC)
            dy = {"'": -8, "~": -5}.get(c, (0, -1, 1, 0, -1, 1)[n % 6])
            layer.paste(255, (round(x + f.getlength(c) / 2 - 15 * k), (cy + dy - 17 + 6) * k), g)
            x += f.getlength(c) + k // 2
    layer = layer.rotate(17, Image.BICUBIC, center=(45 * k, 30 * k))
    out = Image.new("RGB", layer.size, (246, 246, 246))
    out.paste(edge, (0, 0), layer.filter(ImageFilter.MaxFilter(3)))
    out.paste(colour, (0, 0), layer)
    return out.resize((90, 60), Image.BOX)


def game_over(old, palette):
    rgb = palette[old].astype(int)
    keep, logo = front(rgb)

    ground = stamps()
    shade = Image.new("L", (320, 240))
    shade.paste(Image.fromarray(logo.astype(np.uint8) * 255), (-4, 4))
    shade = shade.filter(ImageFilter.GaussianBlur(1.6)).point(lambda v: v * 6 // 10 if v > 60 else 0)
    ground.paste(SHADE, (0, 0), shade)

    # the bubble is drawn anew, the Japanese tilde ran over its edge
    big = ground.resize((1280, 960), Image.NEAREST)
    d = ImageDraw.Draw(big)
    edge = [(x * 4, y * 4) for x, y in BUBBLE]
    d.polygon(edge, (246, 246, 246))
    d.line(edge + edge[:2], (132, 123, 115), 5, "curve")
    ground = big.resize((320, 240), Image.BOX)
    text = Image.new("RGB", (320, 240), (246, 246, 246))
    text.paste(apology((255, 41, 32), (222, 0, 0)), (25, 125))
    inside = mask([BUBBLE])
    inside &= ~grow(~inside, 2)
    ground.paste(text, (0, 0), Image.fromarray(inside.astype(np.uint8) * 255))

    out = art.indices(ground, old, palette)
    # one single orange, so that plain cells share one tile
    orange = art.indices(Image.new("RGB", (320, 240), ORANGE), old, palette)
    out[np.abs(palette[out].astype(int) - ORANGE).sum(2) < 26] = orange[0, 0]
    keep |= logo
    out[keep] = old[keep]
    return out
