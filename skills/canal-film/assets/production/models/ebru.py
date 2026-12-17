"""Material plate for the rigid silk fan. The same field drives colour, glints and microrelief."""

import sys, moderngl as gl
import numpy as np
import random
from pathlib import Path
from PIL import Image, ImageDraw
from inkpaths import letter, have
from camera import source, texture

colours = [
    "f8f2df",
    "083040",
    "154963",
    "0a747d",
    "38a899",
    "8cc6b3",
    "aecabd",
    "e8f1db",
    "f6eacc",
    "c6a263",
    "f2c479",
    "b24527",
    "ec7c49",
    "223038",
    "006289",
    "398abb",
    "afcbda",
    "2a7f7c",
]


def character():
    a = Image.new("L", (516, 256), 0)
    h = ImageDraw.Draw(a)
    h.rounded_rectangle((10, 9, 504, 247), radius=10, fill=255)
    for i, k in enumerate("陵廣"):
        if any(have(face, k) for face in ("seal", "pen", "kai", "song")):
            letter(h, "seal", k, 134 + 246 * i, 129, 213, 0)
        else:
            # Use two water channels in place of missing glyphs. No private font is needed.
            x = 134 + 246 * i
            h.rounded_rectangle((x - 89, 37, x + 89, 219), radius=12, outline=0, width=12)
            for dr in (-1, 1):
                h.line([(x + dr * 16, 39), (x + dr * 43, 122), (x + dr * 16, 220)], fill=0, width=13)
    return np.array(a)


def settle(seed):
    rng = random.Random(407 + seed)
    g = rng.uniform
    rows = []

    def whorl(x, y, r, k):
        rows.append((x, y, -r, k))

    def drop(x, y, r, c):
        rows.append((x, y, r, c))

    # Successive drops shift every previous ring without recolouring it.
    for side in [-1, 1]:
        for k, y in enumerate([-0.91, -0.33, 0.16, 0.79]):
            x = side * g(0.33, 0.72)
            opts = [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17]
            cset = rng.choice(
                [
                    [0, 1, 9, 3, 7, 5, 1, 4, 10],
                    [3, 5, 8, 17, 4, 1, 9, 3, 4],
                    [0, 7, 1, 10, 2, 4, 7, 3, 0],
                    [14, 2, 1, 10, 15, 16, 2, 8, 14],
                    [1, 3, 8, 9, 11, 10, 3, 8, 2],
                ]
            )
            r = g(0.098, 0.209)
            for j, c in enumerate(cset):
                c = cset[j]
                rr = r * (g(0.6, 1.2) if c not in (10, 9, 11) else g(0.16, 0.5))
                drop(x + g(-0.089, 0.089), y + g(-0.098, 0.098), rr, c)
            whorl(x + g(-0.15, 0.15), y + g(-0.11, 0.11), g(0.171, 0.359), g(-2.62, 2.62))
    if seed > 12:
        # Fine threads remain between each pair of deposits.
        for i in range(11):
            xx = g(-0.84, 0.84)
            yy = g(-1.12, 0.801)
            if abs(xx) < 0.112:
                xx += 0.22
            for cc in rng.choice(
                [
                    [0, 2, 10, 8, 3, 9],
                    [7, 3, 10, 1, 17, 5],
                    [1, 9, 0, 7, 4, 2],
                    [1, 10, 5, 0, 9, 14],
                    [17, 0, 9, 14, 10, 3],
                ]
            ):
                drop(
                    xx + g(-0.049, 0.049),
                    yy + g(-0.046, 0.046),
                    g(0.022, 0.096) if cc not in (9, 10) else g(0.014, 0.041),
                    cc,
                )
            whorl(xx + g(-0.227, 0.221), yy + g(-0.14, 0.045), g(0.116, 0.47), g(-2.01, 2.412))
        for i in range(9):
            whorl(g(-0.87, 0.87), g(-0.918, 0.984), g(0.238, 0.575), g(-2.3, 2.91))
    whorl(-0.52, 0.12, 0.537, g(1.48, 3.42))
    whorl(0.41, -0.27, 0.697, g(-4.02, -1.98))
    whorl(0.6, 0.5, 0.385, g(-1.33, 0.813))
    for j in range(23):
        x = g(-1.0, 1.0)
        y = g(-1.0, 1.0)
        drop(x, y, g(0.012, 0.041), rng.choice([8, 8, 10, 7, 0, 3, 4, 8, 10]))
        whorl(x + g(-0.09, 0.09), y, g(0.057, 0.258), g(-2.54, 2.01))
    for j in range(2):
        x = g(-0.137, 0.137)
        # Narrow track of the stick drawn down the centre
        rows.append((x, 0.0, g(0.146, 0.37), g(-8.91, -2.74)))
    for j in range(27):
        whorl(g(-1.1, 1.1), g(-1.0, 1.0), g(0.028, 0.343), g(-1.814, 1.893))
    whorl(0.209, -0.219, 1.096, g(-0.951, 0.689))
    for j in range(32):
        whorl(g(-0.99, 0.99), g(-1.0, 1.0), g(0.016, 0.14), g(-2.23, 1.965))
    if seed > 12:
        for i in range(31):
            whorl(g(-1.046, 1.046), g(-1.0, 0.9), g(0.063, 0.35), g(-2.114, 2.47))
        for i in range(2):
            rows.append((g(-0.46, 0.38), 0.0, g(0.219, 0.51), g(-9.16, -3.14)))
        whorl(g(-0.51, 0.51), g(-0.32, 0.312), 0.741, g(-1.22, 1.22))
    if seed >= 31:
        for j in range(15):
            x = g(-0.94, 0.94)
            y = g(-0.77, 0.66)
            rows.append((x, y, g(0.074, 0.193), g(-2.27, -0.87)))
        for side in [-1, 1]:
            for k in range(8):
                x = side * g(0.153, 0.884)
                y = g(-1.01, 0.71)
                if k % 2 == 0:
                    drop(x, y, g(0.01, 0.022), rng.choice([10, 10, 11]))
                whorl(x, y, g(0.074, 0.264), g(-2.4, 1.96))
        rows.append((-0.01, 0.0, g(0.076, 0.152), g(-11.9, -6.54)))
    return list(reversed(rows))


def run():
    c = gl.create_standalone_context(require=430)
    test = "test" in sys.argv
    n = 660 if test else 4608
    path = Path("cache/lacquerstudy" if test else "sources/riverfan")
    path.mkdir(exist_ok=True, parents=True)
    p = c.program(
        vertex_shader="#version 430\n" + source("screen.vert"),
        fragment_shader="#version 430\n" + source("palette") + "\n" + source("floatpaint"),
    )
    a, b = [c.texture((n, n), 4, dtype="f1") for _ in range(2)]
    frame = c.framebuffer([a, b])
    frame.use()
    vao = c.vertex_array(p, [])
    p["res"].value = n, n
    p["test"].value = test
    seal = texture(c, character())
    seal.use(0)
    p["chop"].value = 0

    def pigment(i, k):
        return tuple(j / 255 for j in bytes.fromhex(k)) + (float(i in (9, 10)),)

    p["colour"].value = [pigment(i, k) for i, k in enumerate(colours)]
    for j in [int(v) for v in sys.argv[1:] if v.isdigit()]:

        def act():
            arr = settle(j)
            assert len(arr) <= 384
            p["operations"].value = arr + [(0.0, 0.0, 0.0, 0.0)] * (384 - len(arr))
            p["count"].value = len(arr)
            p["pattern"].value = j
            vao.render(vertices=3)

        act()
        for k, name in enumerate(["river", "metal"] if not test else ["chip"]):
            pixels = frame.read(attachment=k, components=3, alignment=1)
            im = Image.frombytes("RGB", (n, n), pixels)
            im.save(path / (name + str(j) + ".png"), compress_level=2)
        print("made", j, n, flush=True)


if __name__ == "__main__":
    run()
