"""Procedural moving thumbnails, drawn at the target size. No stock images or font download."""

from functools import lru_cache
from math import cos, exp, pi, sin

import numpy as np
from PIL import Image, ImageDraw, ImageFont

INK = "#112e32"
JADE = "#286267"
PALE = "#86aea0"
PAPER = "#ecdfc5"
GOLD = "#d8ac6c"
RED = "#ab432d"
PINK = "#e2b9a5"
MOON = "#fff1d3"


def ease(x):
    x = min(max(x, 0.0), 1.0)
    return x * x * (3 - 2 * x)


@lru_cache(maxsize=12)
def paper(w, top, bottom):
    h = w * 9 // 16
    rng = np.random.default_rng(1216)
    shade = rng.normal(0, 1.3, (h, w)).astype("f4")
    x = np.linspace(-1.0, 1.0, w, dtype="f4")
    y = np.linspace(-1.0, 1.0, h, dtype="f4")[:, None]
    shade -= 7 * (x * x + y * y)
    rgb = []
    for k in (1, 3, 5):
        a, b = [int(c[k : k + 2], 16) for c in (top, bottom)]
        rgb.append(np.clip(a + (b - a) * (0.5 + 0.5 * y) + shade, 0, 255).astype("u1"))
    return Image.fromarray(np.stack(rgb, axis=-1))


@lru_cache(maxsize=24)
def font(name, size):
    return ImageFont.truetype(name, size) if name else ImageFont.load_default(size=size)


class Board:
    def __init__(self, w, top, bottom):
        self.scale = w / 960
        self.image = paper(w, top, bottom).copy()
        self.draw = ImageDraw.Draw(self.image)

    def xy(self, x, y):
        return round(x * self.scale), round(y * self.scale)

    def line(self, pts, c, s=2):
        self.draw.line(
            [self.xy(*p) for p in pts], fill=c, width=max(1, round(self.scale * s)), joint="curve"
        )

    def poly(self, pts, c):
        self.draw.polygon([self.xy(*p) for p in pts], c)

    def oval(self, x, y, r, c, ry=None, stroke=0):
        ry = ry if ry is not None else r
        bbox = [self.xy(x - r, y - ry), self.xy(x + r, y + ry)]
        if stroke:
            self.draw.ellipse(bbox, outline=c, width=max(1, round(stroke * self.scale)))
        else:
            self.draw.ellipse(bbox, fill=c)

    def text(self, x, y, s, px, c, face=None, anchor="mm"):
        self.draw.text(
            self.xy(x, y), s, font=font(face, max(8, round(px * self.scale))), fill=c, anchor=anchor
        )

    def leaf(self, x, y, a, r, c):
        self.poly(
            [
                (x + r * t * cos(a) - r * z * sin(a), y + r * t * sin(a) + r * z * cos(a))
                for t, z in ((0, 0), (0.32, -0.12), (0.65, -0.11), (1, 0), (0.54, 0.11), (0.27, 0.1))
            ],
            c,
        )

    def flower(self, x, y, r, n, angle, c):
        for j in range(n):
            a = 2 * pi * j / n + angle
            self.leaf(x, y, a, r, c)
            self.oval(x + 0.68 * r * cos(a), y + 0.68 * r * sin(a), r * 0.22, c)
        self.oval(x, y, max(1.0, r * 0.117), GOLD)

    def roof(self, x, y, w, h, c):
        self.poly(
            [
                (x - w, y - 14),
                (x - w * 0.73, y - 9),
                (x - w * 0.32, y - h * 0.58),
                (x, y - h),
                (x + w * 0.32, y - h * 0.58),
                (x + w * 0.73, y - 9),
                (x + w, y - 14),
                (x + w * 0.78, y + 2),
                (x - w * 0.78, y + 2),
            ],
            c,
        )
        self.line([(x - w * 0.86, y - 3), (x, y + 3), (x + w * 0.86, y - 3)], GOLD, 1.8)

    def tower(self, x, y, h, c, levels=6):
        delta = h / (levels + 1)
        self.line([(x, y), (x, y - h)], c, max(2, h * 0.013))
        for j in range(levels):
            v = y - j * delta
            w = (0.19 - 0.085 * j / levels) * h
            self.poly(
                [
                    (x - w * 0.57, v),
                    (x + w * 0.57, v),
                    (x + w * 0.49, v - delta),
                    (x - w * 0.49, v - delta),
                ],
                c,
            )
            for i in (-0.28, 0.0, 0.28):
                self.line(
                    [(x + w * i, v - delta * 0.29), (x + w * i, v - delta * 0.62)],
                    GOLD,
                    max(2, h * 0.013),
                )
            self.roof(x, v - delta * 0.77, w, delta * 0.59, c)


def water(b, n, t, id_, poem, face):
    night = id_ == "dusk"
    if id_ not in ("prologue", "dusk"):
        b.oval(707 - 104 * t, 136, 53, PAPER)
    elif night:
        b.oval(482, 182 - 38 * t, 74, GOLD)
    for j, c in enumerate((PALE, JADE, INK)):
        points = [
            (
                i,
                264
                + 32 * j
                + (23 - 4 * j) * sin(i * 0.016 + j * 1.8 + n * 0.002)
                + 11 * cos(0.027 * i + j * 2.1),
            )
            for i in range(-10, 975, 10)
        ]
        b.poly(points + [(970, 404), (-10, 404)], c)
    if id_ == "white":
        b.roof(480, 249 - 17 * t, 164, 75, INK)
        for j in (-84, -33, 33, 84):
            b.line([(480 + j, 240 - 17 * t), (480 + j, 369)], INK, 12)
        b.line([(243, 368), (710, 368)], GOLD, 5)
    elif night:
        b.tower(480, 353, 218, INK, 6)
    else:
        x = 466 + 44 * t
        b.line([(x, 352), (x, 228 - 60 * t)], INK, 3)
        b.poly([(x, 232 - 60 * t), (x - 45, 325), (x - 2, 317)], PAPER)
        b.poly([(x - 67, 341), (x + 54, 341), (x + 33, 354), (x - 48, 354)], GOLD)
    for i in range(58):
        y = 373 + (i * 37) % 164
        length = 5 + (i * 7) % 81
        x = (i * 177 + 10 * sin(i * 1.73 + n * 0.091)) % 980 - 10
        b.line([(x, y), (x + length, y)], GOLD if abs(x - 480) < 76 else PALE, 1.35)
    if id_ in ("prologue", "dusk"):
        phrase = "明月何時照我還" if night else "京口瓜洲一水間"
        for j, mark in enumerate(poem):
            f = (930 + j * 6) if night else mark
            if n < f:
                continue
            x = 480 + (3 - j) * 58
            y = (68 if night else 118) + 9 * (1 - ease((n - f + 1) / 4))
            if face:
                b.text(x, y, phrase[j], 43, MOON if night else INK, face)
            else:
                b.line([(x, y - 17), (x, y + 17)], GOLD if night else INK, 3.5)
                b.line([(x - 9, y - 12 + j * 3), (x + 9, y - 12 + j * 3)], GOLD if night else INK, 2)
        if night and n >= 963:
            b.text(480, 460, "揚州  廣陵" if face else "Y A N G Z H O U", 26, MOON, face)


def book(b, n, t, id_, face):
    # Two rules project out towards the viewer. At the centre the paper itself becomes water.
    if id_ == "zhou":
        phase = ease((n - 200) / 20)
        a = 11 + 78 * phase + 66 * ease((n - 220) / 13)
    elif id_ == "roof":
        phase = 1 - ease((n - 259) / 13)
        a = 12 + 143 * phase + 9 * sin((n - 246) * 0.23)
    else:
        phase = 0
        a = 12 + 3 * sin(t * pi)
    b.poly(
        [(480 - a * 0.44, 0), (480 + a * 0.44, 0), (480 + a * 1.72, 540), (480 - a * 1.72, 540)],
        JADE if phase > 0.04 else PAPER,
    )
    for sign in (-1, 1):
        for j in range(2):
            b.line(
                [(480 + sign * (a * 0.44 + j * 6), 0), (480 + sign * (a * 1.72 + j * 6), 540)],
                INK,
                2.7 if j == 0 else 1.2,
            )
        for j in range(11):
            x = 480 + sign * (74 + 38 * j + a * 1.4 + 10 * t)
            for i in range(17):
                y = 20 + 31 * i - 7 * t
                if j == 0 and 5 <= i <= 10:
                    continue
                u = 6 + 3 * sin(j * i + sign + n * 0.003)
                b.line([(x - u, y + 3), (x + u, y)], JADE, 2.1)
                b.line([(x - 3, y - 8), (x - 2, y + 10)], INK, 2.3)
                b.line([(x + 4, y - 5), (x + u, y + 7)], INK, 2)
        x = 480 + sign * (70 + a * 1.4)
        if face:
            txt = {"page": "淮海惟揚州", "citrus": "厥包橘柚", "zhou": "水中可居者"}.get(id_, "一水間")
            for i, g in enumerate(txt):
                b.text(x, 188 + i * 29, g, 26, INK, face)
        if phase < 0.5:
            b.poly([(480, 80), (480 + sign * 11, 66), (480 + sign * 11, 86), (480, 99)], INK)
    if phase > 0.06:
        y = 341 - 5.6 * (n - 220)
        r = phase * (16 + 11 * ease((n - 233) / 13))
        b.poly(
            [
                (480, y - 2 * r),
                (480 + r, y - 0.7 * r),
                (480 + 0.71 * r, y + 1.6 * r),
                (480 - 0.71 * r, y + 1.6 * r),
                (480 - r, y - 0.7 * r),
            ],
            INK,
        )
        b.line([(480, y - 1.33 * r), (480, y + 1.16 * r)], GOLD, max(1, r * 0.59))
        for i in range(24):
            dy = (i * 13 + n * 4) % 318
            x = min(dy * 0.46 + 6, a * 1.3)
            for s in (-1, 1):
                b.line(
                    [(480 + s * x, y + 1.77 * r + dy), (480 + s * (x + 7), y + 1.77 * r + dy + 9)],
                    MOON,
                    2,
                )
    if id_ in ("peel", "citrus"):
        b.oval(480, 285, 24 + 60 * t, RED)


def carving(b, t, k, face):
    # Print a reverse character and reveal its positive impression on the next exposure.
    b.poly([(0, 0), (960, 0), (960, 540), (0, 540)], INK)
    for i in range(82):
        x = i * 13
        b.line(
            [(x + 9 * sin(y * 0.011 + i) + 4 * cos(i * 0.17 + y * 0.02), y) for y in range(0, 560, 8)],
            JADE if i % 4 else PALE,
            1.1 if i % 4 else 0.8,
        )
    r = 151 + 18 * t
    b.poly([(480 - r, 270 - r), (480 + r, 270 - r), (480 + r, 270 + r), (480 - r, 270 + r)], RED)
    b.line(
        [
            (480 - r + 9, 279 - r),
            (480 + r - 9, 279 - r),
            (480 + r - 9, 261 + r),
            (480 - r + 9, 261 + r),
            (480 - r + 9, 279 - r),
        ],
        PAPER,
        3,
    )
    if face:
        size = max(16, round(237 * b.scale))
        tile = Image.new("L", (size * 2, size * 2))
        ImageDraw.Draw(tile).text((size, size), "州", anchor="mm", font=font(face, size), fill=255)
        if k == "press":
            tile = tile.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
        else:
            ImageDraw.Draw(tile).rectangle((0, size * (0.52 + t), size * 2, size * 2), fill=0)
        b.image.paste(
            PAPER,
            (
                round(480 * b.scale) - size,
                round(270 * b.scale) - size,
                round(480 * b.scale) + size,
                round(270 * b.scale) + size,
            ),
            tile,
        )
    else:
        for j in (-1, 0, 1):
            b.line([(480 + j * 76, 178), (480 + j * 76, 345), (465 + j * 76, 374)], PAPER, 13)
            b.line([(450 + j * 76, 239), (456 + j * 76, 275)], PAPER, 9)
    if k == "press":
        y = 117 + 278 * t
        b.poly([(441, y - 266), (519, y - 266), (500, y), (460, y)], JADE)
        b.poly([(459, y - 35), (501, y - 35), (500, y), (460, y)], GOLD)
        for j in range(17):
            b.line([(494 + j * 7, y - 2 * j), (498 + j * 7, y - 2 * j - 5)], PAPER, 2)
    else:
        y = 95 + 344 * t
        b.line([(217, y), (743, y)], GOLD, 6)


def wetland(b, n, t):
    b.poly([(0, 0), (960, 0), (960, 540), (0, 540)], JADE)
    for s in (-1, 1):
        for j in range(43):
            x = 480 + s * (117 + (113 * j) % 404 + 37 * sin(j + t))
            y = (j * 167 + 89 * t) % 660 - 47
            size = 19 + 18 * (1 + cos(3 * j))
            b.oval(x - 9, y + 23, size, INK)
            b.oval(x, y, size, PALE if j % 4 else GOLD)
            b.oval(x + 7, y - 11, size * 0.78, INK if j % 6 else JADE)
    if n >= 360:
        for j in (-1, 1):
            b.line([(0, 301 + j * 15 - 105 * t), (960, 333 + j * 15 - 105 * t)], RED, 11)
        for i in range(66):
            b.line([(15 * i, 291 + i * 0.5 - 105 * t), (15 * i, 310 + i * 0.5 - 105 * t)], PAPER, 2)
    else:
        y = 323 - 226 * t
        b.poly([(480, y - 43), (493, y), (489, y + 47), (471, y + 47), (467, y)], PAPER)
        for s in (-1, 1):
            b.line([(480, y + 41), (480 + 101 * s, 529)], PALE, 2)


def motif(shot, n, w, plan, face=None):
    k = shot["id"]
    v = (n - shot["start"] + 0.5) / (shot["end"] - shot["start"])
    t = 0.32 * v + 0.68 * ease(v)
    light = k in [
        "press",
        "block",
        "zhou",
        "roof",
        "folio",
        "page",
        "citrus",
        "shell",
        "egg",
        "tea",
        "steam",
        "bao",
        "needle",
        "silk",
        "cut",
        "qiong",
        "paper",
        "bamboo",
    ]
    night = k in [
        "dusk",
        "avenue",
        "lamp",
        "tassel",
        "spire",
        "ledge",
        "crown",
        "octagon",
        "skylight",
        "pavilion",
    ]
    b = Board(w, *((INK, JADE) if night else (MOON, PAPER) if light else (PAPER, PALE)))
    colour = MOON if night else INK
    if k in ("press", "block"):
        carving(b, t, k, face)
    elif k == "wake":
        wetland(b, n, t)
    elif k in ("prologue", "dusk", "sails", "white"):
        water(b, n, t, k, plan.get("poem", []), face)
        if k in ("sails", "wake") and n >= shot["start"] + 12:
            for j in range(6):
                x = 245 + 395 * t + j * 61
                y = 153 + 31 * sin(j * 2 + n * 0.064)
                z = 18 * sin(n * 0.57 + j)
                b.line([(x - 21, y - z), (x, y), (x + 21, y - z)], MOON, 4)
    elif k in ("zhou", "roof", "folio", "page", "citrus"):
        book(b, n, t, k, face)
    elif k in ("door", "sky", "bamboo", "qin", "rail", "needle", "silk"):
        for j in (1, -1):
            if k in ("door", "sky"):
                r = 12 + 94 * t
                b.poly(
                    [
                        (480 + j * r, 0),
                        (480 + j * 500, 0),
                        (480 + j * 500, 540),
                        (480 + j * (r + 29), 540),
                    ],
                    INK,
                )
                if k == "door":
                    b.oval(480 + j * (r + 86), 263, 43, GOLD, stroke=8)
                else:
                    for i in range(11):
                        y = i * 68 - 107 * t
                        b.line([(480 + j * r, y), (480 + 500 * j, y - 91)], JADE, 11)
            if k == "bamboo":
                for i in range(3):
                    x = 480 + j * (19 + 124 * i) + t * j * 18
                    b.line([(x, 0), (x + 21 * j, 540)], JADE, 22 - i * 6)
                    for p in range(4):
                        y = p * 165 - 22 * t
                        b.line([(x + 8 * j - 15, y), (x + 8 * j + 15, y - 2)], INK, 3)
                        for m in range(4):
                            b.leaf(
                                x + 8 * j,
                                y,
                                m * 0.52 + j * 1.21 + t * 0.2,
                                77 + 22 * m,
                                INK if m == 0 else JADE,
                            )
        if k == "qin":
            b.poly([(271, 0), (687, 0), (742, 540), (217, 540)], INK)
            for i in range(7):
                x = 480 + (i - 3) * 54
                b.line(
                    [(x, 0), (x + 13 * sin(0.71 * n + i) * exp(-2 * t), 260), (x, 540)],
                    GOLD,
                    1.8 + i * 0.36,
                )
        if k == "rail":
            for i in range(13):
                y = 65 + 485 * ((i * 0.079 + t * 0.36) % 1) ** 2
                b.line([(459 - 0.56 * y, y), (501 + 0.56 * y, y)], INK, 4 + 0.012 * y)
            for s in (-1, 1):
                b.line([(480 + 18 * s, 0), (480 + 226 * s, 540)], JADE, 12)
        if k in ("needle", "silk"):
            if k == "needle":
                b.line([(480, 202), (480, 569)], INK, 9)
                b.oval(480, 172, 19, INK, 41, 6)
                b.line([(460, 174), (500, 174)], PAPER, 9)
            b.line(
                [
                    (
                        i,
                        174
                        + (1 if k == "needle" else 2.3) * 59 * sin((i - 480) * 0.013) * sin(0.86 + t * 2),
                    )
                    for i in range(-15, int(478 + 520 * t), 5)
                ],
                RED,
                4,
            )
            if k == "silk":
                b.flower(480, 276, 44 + 106 * t, 12, t * 0.7, RED)
    elif k in ("leaf", "tea", "steam", "bao", "shell", "egg", "peel", "orange"):
        if k == "leaf":
            for i in range(18):
                b.leaf(480, 282, 2 * pi * i / 18 + t * 0.29, 176 + 35 * sin(i + t), JADE)
            b.oval(480, 273, 23 + 13 * t, MOON)
        elif k in ("tea", "steam", "bao"):
            if k == "tea":
                b.line([(457, 0), (480, 108), (480, 320)], GOLD, 13 - 4 * t)
                b.poly([(333, 269), (627, 269), (559, 430), (402, 430)], INK)
                b.oval(480, 269, 147, MOON, 46)
                b.oval(480, 273, 98 + 41 * t, GOLD, 27 + 14 * t)
            else:
                b.oval(480, 278, 222 + 18 * t, GOLD, 196)
                b.oval(480, 276, 201 + 17 * t, INK, 177)
                for j in range(3):
                    x = 480 + 86 * sin(2 * pi * j / 3)
                    y = 278 - 86 * cos(2 * pi * j / 3)
                    b.oval(x, y, 69 + t * 9, PAPER if k == "steam" else MOON)
                    b.flower(x, y, 33, 10, t * 0.4, GOLD)
            for i in range(2):
                b.line(
                    [(458 + 47 * i + 14 * sin(j * 0.052 - t * 4), j) for j in range(27, 221, 6)], PALE, 2
                )
        else:
            if k == "orange":
                b.poly([(0, 0), (960, 0), (960, 405), (0, 405)], JADE)
                for j in range(9):
                    x = (j * 185 - 446 * t) % 1150 - 90
                    b.line([(x, 0), (x - 20, 410)], INK, 8)
                b.line([(0, 409), (960, 409)], GOLD, 11)
            r = 147 * (1 - 0.37 * t) if k == "egg" else 112 if k == "orange" else 132 + 16 * t
            is_fruit = k in ("peel", "orange")
            x = 480 + 10 * sin(t * pi)
            y = 298 if k == "orange" else 265
            b.oval(x, y, r + 24, PALE if k == "shell" else RED if is_fruit else MOON)
            if k != "shell":
                b.oval(x, y, r, GOLD if is_fruit else RED)
                for i in range(10):
                    a = i * pi / 5 + 0.27 * t
                    b.line(
                        [(x + 9 * cos(a), y + 9 * sin(a)), (x + r * cos(a), y + r * sin(a))],
                        PAPER if is_fruit else GOLD,
                        3,
                    )
            if is_fruit:
                b.leaf(x, y - r - 19, -0.71 + t * 0.27, 119, INK)
            else:
                b.line([(x, 75), (x - 19, 179), (x + 11, 231), (x - 7, 373)], JADE, 3)
    elif k in ("fan", "lacquer", "cherry", "lamp", "tassel"):
        if k == "fan":
            u = ease(t)
            y = 371 - 187 * u
            theta = 1.26 * (1 - u) + 0.25
            dx = sin(theta) * 44
            b.line([(480 + dx, y - 267), (480, y + 2)], INK, 13)
            # A moving silhouette marks the gesture. Use the Cycles surface for final photography.
            for j, c in enumerate((INK, GOLD, JADE, PALE, JADE, INK, PAPER)):
                r = (174 + 31 * t) * (1 - j * 0.128)
                b.oval(480 + dx * (j / 7), y + 8 * sin(n * 0.19 + j), r * cos(theta), c, r)
            for j in range(12):
                v0 = -0.83 + 0.143 * j
                b.line(
                    [
                        (
                            480 + (174 + 31 * t) * cos(theta) * (v0 + 0.07 * sin(z * 0.13 + j + 4 * t)),
                            y + z * 1.33,
                        )
                        for z in range(-58, 60)
                    ],
                    GOLD if j % 3 else JADE,
                    1.72,
                )
            b.poly([(0, 411), (960, 411), (960, 540), (0, 540)], JADE)
            for i in range(6):
                b.oval(480, 413 + i * 17, 79 + 157 * t + 18 * i, GOLD, 10 + 5 * i, 2)
        elif k in ("lacquer", "cherry"):
            if k == "lacquer":
                b.poly([(0, 0), (960, 0), (960, 540), (0, 540)], INK)
            for i in range(32):
                a = i * 2.4 + t * 0.16
                r = i * 12 + 37
                x = 480 + cos(a) * r * (1.27 + 0.29 * t)
                y = 259 + sin(a) * r
                b.flower(x, y, 20 + (i * 17) % 53, 5, a, PINK if k == "cherry" else PALE)
            b.flower(480, 270, 72 + 28 * t, 8, t, PAPER)
        else:
            y = 222 + 24 * t
            x = 480 + sin(t * pi) * 11
            b.line([(480, 0), (x, y + 225)], GOLD, 4)
            b.oval(x, y, 118, RED, 128)
            for i in (38, 77, 113):
                b.oval(x, y, i, GOLD, 128, 1.8)
            b.line([(x - 49, y - 122), (x + 49, y - 122)], INK, 24)
            for i in range(13):
                b.line(
                    [(x + i - 6, y + 134), (x + (i - 6) * 3 + 27 * t, y + 236 + (k == "tassel") * 74)],
                    RED,
                    2,
                )
    elif k in ("cut", "qiong"):
        if k == "cut":
            for side in (-1, 1):
                x = side * (152 - 141 * ease(t))
                b.line([(480 - x * 0.57, 391), (480, 270), (480 + x, 56)], INK, 12)
                b.oval(480 - x * 0.68, 427, 37, INK, 49, 10)
            b.oval(480, 270, 11, GOLD)
            b.line([(480, 0), (480, 124 + 121 * t)], RED, 4)
        else:
            for i in range(8):
                a = pi * i / 4 + t * 0.31
                s = ease(t * 2.42 - 0.16 * i)
                b.flower(480 + 135 * cos(a), 269 + 135 * sin(a), 10 + 59 * s, 5, a, RED)
            b.flower(480, 269, 91, 12, t * 0.3, GOLD)
    elif k in ("paper", "cross", "arch", "canopy", "sanwan", "lift"):
        c = RED if k in ("paper", "sanwan", "lift") else INK
        r = 1.0 - 0.23 * t if k == "paper" else 1.0 + (1.41 if k == "arch" else 0.32) * t
        b.poly([(0, 374), (960, 374), (960, 540), (0, 540)], JADE)
        for j in range(-2, 3):
            x = 480 + j * 165 * r
            y = 267 + 19 * abs(j) - 24 * t
            b.line([(x - 86 * r, y), (x + 86 * r, y)], c, 21)
            if k in ("sanwan", "lift"):
                b.line([(x - 84 * r, y), (x, y - 120 - 40 * t), (x + 84 * r, y)], c, 10)
                b.line([(x - 84 * r, y - 74), (x + 84 * r, y + 35)], c, 4)
            else:
                b.roof(x, y - 70 * r, 94 * r, 62 * r, c)
                for sign in (-1, 1):
                    b.line([(x + sign * 48 * r, y - 71 * r), (x + sign * 48 * r, y)], c, 9)
            for sign in (-1, 1):
                b.line([(x + sign * 78 * r, y), (x + sign * 78 * r, 421)], c, 13)
            b.line(
                [(x + 66 * r * cos(i * pi / 40), 393 - 92 * sin(i * pi / 40)) for i in range(41)], c, 21
            )
        b.oval(480, 417, 55 + 88 * t, PALE, 12, 2)
    elif k in ("pavilion", "octagon", "skylight", "crown", "courtyard"):
        count = {"pavilion": 12, "octagon": 8, "skylight": 4, "crown": 16, "courtyard": 6}[k]
        for i in range(11):
            r = (i + 1.4 + 0.93 * t) * 39
            b.line(
                [
                    (
                        480 + r * cos(2 * pi * j / count + 0.22 * t + 0.17 * i),
                        270 + r * sin(2 * pi * j / count + 0.22 * t + 0.17 * i),
                    )
                    for j in range(count + 1)
                ],
                GOLD if i % 2 else colour,
                3 + i * 0.28,
            )
    else:
        levels = {"qiling": 7, "sun": 6, "wen": 3, "avenue": 2, "spire": 5, "ledge": 4}.get(k, 4)
        b.oval(480 + 137 * (1 - t), 214, 117, GOLD)
        if k == "avenue":
            for i in (1, -1):
                for j in range(4):
                    b.tower(480 + i * (87 * j + 107 + t * 78), 376 + j * 26, 132 + 74 * j, INK, 2)
        else:
            b.tower(480, 480 + 61 * t, 346 + 122 * t, INK, levels)
        b.line([(0, 459), (960, 459)], JADE, 9)
    if k not in ("prologue", "dusk"):
        label = shot["label"] if face else k.upper()
        b.text(906, 44, label, 19, colour, face, anchor="ra")
        b.line([(910, 74), (910, 98 + 20 * t)], RED if light else GOLD, 3)
    return b.image
