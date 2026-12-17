from pathlib import Path
from fontTools.ttLib import TTFont
from functools import lru_cache
from PIL import ImageFont, ImageDraw, Image
import numpy as np, math
import os

bank = Path(os.environ.get("CANAL_FONTS", "../行舟/字形"))
fonts = {
    "hand": bank / "MasaFont-Regular.ttf",
    "pen": bank / "Bakudai-Regular.ttf",
    "seal": bank / "seal.ttf",
    "kai": bank / "kaiu.ttf",
    "song": bank / "NotoSerifTC-VF.ttf",
}


@lru_cache(None)
def cm(n):
    return TTFont(fonts[n], lazy=True).getBestCmap()


@lru_cache(200)
def font(n, sz):
    return ImageFont.truetype(str(fonts[n]), int(sz))


def have(n, c):
    return fonts[n].exists() and ord(c) in cm(n)


def letter(d, n, c, x, y, sz, f=255):
    if c in " 　":
        return
    if not have(n, c):
        n = next((s for s in ["pen", "kai", "song"] if have(s, c)), n)
    a = font(n, int(sz))
    l, t, r, b = a.getbbox(c)
    d.text((round(x - (r + l) * 0.5), round(y - (b + t) * 0.5)), c, fill=f, font=a)


def line(d, n, s, x, y, sz, pitch=None, f=255, center=False):
    pitch = pitch or 1.18 * sz
    if center:
        y -= (len(s) - 1) * pitch * 0.5
    for j, c in enumerate(s):
        letter(d, n, c, x, y + j * pitch, sz, f)
