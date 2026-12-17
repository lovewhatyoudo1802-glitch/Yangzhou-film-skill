"""Marginal notes for 一水間 · 03. Opacity, counterform and ink are composited on the final exposure.
Two scales of writing face one another across two unequal rules. The little notch echoes the fish tail.
The plate is always placed relative to the print aperture and is independent of lens and camera gain."""

from dataclasses import dataclass
from functools import lru_cache
from inkpaths import have, fonts, font
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter
import cv2, os
import numpy as np
from dec16 import *
from math import *


@dataclass(frozen=True)
class Legend:
    a: int
    b: int
    main: str
    small: str = ""
    dark: bool = False
    x: float = 0.903
    y: float = 0.168
    size: float = 1.0
    key: str = ""


# A caption identifies a whole phrase. A change of shot never resets its opacity.
notes = [
    Legend(155, 181, "揚州雕版", "", False, 0.903, 0.151),
    Legend(181, 219, "說文解字", "州部", True, 0.900, 0.152),
    Legend(225, 260, "瓜洲古渡", "大運河", False, 0.906, 0.167),
    Legend(271, 319, "尚書", "禹貢", True, 0.900, 0.146),
    Legend(345, 372, "清水潭", "高郵", False, 0.903, 0.157),
    Legend(395, 431, "揚州早茶", "", False, 0.898, 0.145),
    Legend(564, 597, "揚州刺繡", "", False, 0.906, 0.158),
    Legend(598, 627, "漆扇", "", False, 0.904, 0.158, 1.14),
    Legend(636, 660, "鑒真大道", "櫻花", False, 0.905, 0.156, 1.01),
    Legend(684, 754, "揚州剪紙", "非遺", False, 0.903, 0.156, 1.02),
    Legend(759, 804, "五亭橋", "瘦西湖", False, 0.904, 0.156),
    Legend(804, 825, "剪影橋", "三灣", False, 0.902, 0.159),
    Legend(866, 925, "中國大運河博物館", "", False, 0.911, 0.122, 0.898),
]


def ease(a, b, x):
    r = min(1.0, max(0.0, (x - a) / (b - a)))
    return r * r * (3 - 2 * r)


def letter(draw, face, g, x, y, size, fill, sw):
    ft = font(face, round(size))
    assert have(face, g), (face, g)
    l, t, r, b = ft.getbbox(g)
    draw.text(
        (round(x - (l + r) * 0.5), round(y - (t + b) * 0.5)),
        g,
        font=ft,
        stroke_width=sw,
        stroke_fill=fill,
        fill=fill,
    )


def plate(meta, height):
    # Set type on a further oversampled grid so the tips survive HD and mobile downscaling.
    N = 4
    sp = height / 1080.0
    r = N * sp
    sz = meta.size
    w0 = round(313 * sp)
    h0 = round((168 + len(meta.main) * 65 * sz) * sp)
    w, h = w0 * N, h0 * N
    X = 168.0
    Y = 89.0
    pen = Image.new("L", (w, h))
    thin = Image.new("L", (w, h))
    accent = Image.new("L", (w, h))
    d = ImageDraw.Draw(pen)
    m = ImageDraw.Draw(thin)
    a = ImageDraw.Draw(accent)

    def point(x, y):
        return (round(x * r), round(y * r))

    def poly(g, coords, v=255):
        g.polygon([point(x, y) for x, y in coords], fill=v)

    # Leading is defined by hand for the main and smaller columns.
    step = 62.5 * sz
    for j, c in enumerate(meta.main):
        letter(d, "hand", c, *point(X, Y + j * step), r * 60.8 * sz, 255, max(1, round(0.47 * r)))
    if meta.small:
        for j, c in enumerate(meta.small):
            letter(
                d,
                "pen",
                c,
                *point(X - 68.5 * sz, Y + (18.4 + j * 42.1) * sz),
                r * 40.9 * sz,
                244,
                max(1, round(0.42 * r)),
            )
    # A traditional pair of fine rules, one red knot, entirely drawn at print resolution.
    shaft = X - 38.0 * sz if meta.small else X + 38.0 * sz
    l = Y - 20.0 * sz
    b = Y + (len(meta.main) - 1) * step + 19.0 * sz

    def rule(x, y, v, width, strength):
        m.line([point(x, y), point(x, v)], width=max(1, round(width * r)), fill=strength)

    sign = 1 if meta.small else -1
    rule(shaft, l + 12, b, 1.22, 214)
    rule(shaft - sign * 3.35, l + 18, b - 12, 0.615, 169)
    poly(
        a,
        [
            (shaft - 5, l - 5),
            (shaft + 5, l - 5),
            (shaft + 5, l + 7),
            (shaft, l + 3.81),
            (shaft - 5, l + 7),
        ],
    )
    rule(shaft, b + 2, b + 5, 1.08, 205)

    # Paper fibre loss applies to the letters, not to the opacity of the whole shot.
    def down(x):
        return np.asarray(x.resize((w0, h0), Image.Resampling.LANCZOS), np.float32) / 255.0

    ink = down(pen)
    rules = down(thin)
    red = down(accent)
    texture = np.random.default_rng(meta.a * 223).random(ink.shape, dtype=np.float32)
    ink *= 0.948 + 0.052 * texture
    y, x = np.indices(ink.shape, dtype="f") / np.float32(sp)
    k = ink + rules * 0.62

    def blur(t, s):
        return cv2.GaussianBlur(t, (0, 0), max(0.35, sp * s), borderType=cv2.BORDER_CONSTANT)

    m = 1.0 + 0.0 * x
    sx = X - (30.0 if meta.small else -3.0)
    sy = Y + step * (len(meta.main) - 1) * 0.5
    cloud = np.exp(
        -(((x - sx) / (88.0 if meta.small else 65.0)) ** 2)
        - (np.maximum(np.abs(y - sy) - (sy - Y), 0.0) / 56.0) ** 2
    )
    # Soft, local counter-light behind the brush. There is no hard box.
    contact = blur(k, 0.98)
    body = blur(k, 3.9)
    haze = blur(k, 12.0)
    fade = np.clip(0.31 * cloud + 0.871 * contact + 0.94 * body + 0.692 * haze, 0.0, 0.833)
    if meta.dark:
        fade *= 0.923
        if meta.main == "尚書":
            fade = np.maximum(fade, 0.884 * np.exp(-(((x - 132) / 94.0) ** 4) - ((y - 122) / 103.0) ** 4))
    x0 = round(meta.x * round(height * 16 / 9) - X * sp)
    y0 = round(meta.y * height - Y * sp)
    return (x0, y0), ink, rules, red, fade, y


@lru_cache(32)
def cached(meta, h):
    return plate(meta, h)


def apply(data, n, width, deep):
    if os.environ.get("YZ_UNTITLED") == "1":
        return data
    meta = next((m for m in notes if m.a <= n < m.b), None)
    if not meta:
        return data
    h = round(width * 9 / 16)
    (x0, y0), ink, rules, red, veil, y = cached(meta, h)
    h0, w0 = ink.shape
    assert min(x0, y0) >= 0 and x0 + w0 <= width and y0 + h0 <= h, (meta, width, x0, y0, w0, h0)
    end = ease(meta.b + 0.21, meta.b - 2.9, n)
    t = n - meta.a
    alpha = ease(-1.21, 1.78, t) * end
    if t <= 4:
        # One short sweep, then enough time to read even the secondary column.
        band = 164.0 + t * 113.5
        a = np.clip((band - y + 74.0) / 96.0, 0.0, 1.0)
        ink = ink * (0.46 + 0.54 * a)
        rules = rules * (0.6 + 0.4 * a)
    if meta.dark:
        fg = (38, 25, 17)
        low = (254, 219, 163)
        rule = (93, 44, 17)
        seal = (154, 29, 7)
    else:
        fg = (255, 239, 201)
        low = (7, 18, 21)
        rule = (255, 201, 119)
        seal = (234, 61, 26)
    # Composite in the display-referred space of the final print.
    raw = bytearray(data)
    block = np.frombuffer(raw, dtype="<u2" if deep else "u1").reshape(h, width, 4)[
        y0 : y0 + h0, x0 : x0 + w0, :3
    ]
    r = 257.0 if deep else 1.0
    u = block.astype("f")
    for a, c in [(veil, low), (rules, rule), (ink, fg), (red, seal)]:
        u += (np.array(c, dtype="f") * r - u) * (alpha * a)[:, :, None]
    block[:] = np.clip(u + 0.5, 0, 255 * r)
    return raw
