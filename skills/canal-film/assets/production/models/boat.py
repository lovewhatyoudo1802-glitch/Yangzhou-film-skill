"""A model of a gilt pleasure barge. Stern faces -Y. The orthographic pass is projected
onto our water scene in world space. One model, independent contact shadow and waves."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from studio import *

brass = surface("雕金", (0.23, 0.071, 0.008), (0.899, 0.527, 0.113), (1, 1, 1), 63, 0.282, 0.00036, 0.667)
cap = surface(
    "琉璃瓦", (0.291, 0.09, 0.003), (0.995, 0.413, 0.026), (6.0, 2.0, 2.0), 16.0, 0.32, 0.00068, 0.218
)
glazed = surface(
    "琉璃勾頭", (0.352, 0.129, 0.008), (0.961, 0.596, 0.071), (2.0, 1.0, 1.0), 33, 0.212, 0.00028, 0.41
)
ridge = surface(
    "瓦壟", (0.312, 0.085, 0.008), (0.931, 0.502, 0.136), (2.0, 7.0, 1.0), 24, 0.237, 0.00046, 0.306
)
verm = surface(
    "丹柱", (0.052, 0.002, 0.001), (0.428, 0.012, 0.002), (15.0, 1.0, 2.0), 17.0, 0.287, 0.00031, 0.084
)
wood = surface(
    "桐板", (0.058, 0.012, 0.004), (0.422, 0.171, 0.072), (13.0, 0.41, 2.0), 14.0, 0.51, 0.00045
)
black = surface(
    "艙", (0.004, 0.002, 0.0013), (0.035, 0.011, 0.007), (13.0, 0.62, 2.0), 9.0, 0.286, 0.0006, 0.142
)
cinn = surface("朱漆", (0.023, 0.0021, 0.001), (0.129, 0.011, 0.004), (6.0, 1.0, 3.0), 19, 0.21, 0.00026)
amber = surface("編繩", (0.132, 0.053, 0.011), (0.688, 0.418, 0.153), (1.0, 1.0, 2.0), 78.0, 0.6, 0.00051)
mal = surface(
    "青綠彩繪", (0.0012, 0.023, 0.018), (0.016, 0.211, 0.201), (3.0, 1.0, 1.0), 43.0, 0.288, 0.0005, 0.09
)
silk = surface(
    "紗燈", (0.185, 0.0031, 0.0002), (0.892, 0.013, 0.0006), (1.0, 1.0, 53.0), 26.0, 0.341, 0.00027
)
plug(silk, (0.891, 0.019, 0.002, 1), bs(silk).inputs["Emission Color"])
plug(silk, 0.53, bs(silk).inputs["Emission Strength"])
spr = [-1, 1]


def hullwidth(y):
    return 0.429 - 0.145 * (max(0, y) / 1.8) ** 5 - 0.092 * (max(0, -y) / 1.8) ** 5


def railz(y):
    return 0.21 + 0.062 * (y / 1.8) ** 8


def keel():
    V = []
    fs = []
    for i in range(81):
        y = -1.8 + i * 0.045
        d = hullwidth(y)
        z = railz(y)
        for s, r, t in [(-1, 0.94, -0.09), (-1, 1.0, 0.0), (1, 1.0, 0.0), (1, 0.94, -0.09)]:
            V.append((s * d, y, z + t))
        if i:
            k = 4 * i
            for j in range(4):
                fs.append((k + j - 4, k + (j + 1) % 4 - 4, k + (j + 1) % 4, k + j))
    fs.extend([(0, 1, 2, 3), (323, 322, 321, 320)])
    shape("髹漆船舷", V, fs, black, bevel=0.006)
    for i in range(-6, 7):
        x = i * 0.062
        yt = 1.772
        yb = -1.772
        while abs(x) + 0.031 > hullwidth(yt):
            yt -= 0.015
        while abs(x) + 0.031 > hullwidth(yb):
            yb += 0.015
        z = 0.001 * rng(-1, 1)
        S = lambda x: railz(x) + 0.004 + z
        meshgrid(
            "柚木",
            lambda u, v: (x + (u - 0.5) * 0.0615, yb + v * (yt - yb)),
            lambda px, y: S(y),
            1,
            36,
            wood,
        )
    for sign in spr:
        for a, b, m, r in [
            (1.0, 0.016, verm, 0.018),
            (0.94, 0.029, brass, 0.005),
            (0.91, 0.018, black, 0.014),
            (0.94, 0.164, cinn, 0.017),
            (0.94, 0.127, verm, 0.011),
            (0.94, 0.18, brass, 0.003),
        ]:
            line(
                "圍欄",
                [
                    (sign * a * hullwidth(y), y, railz(y) + b)
                    for y in [-1.785 + j * 3.57 / 80 for j in range(81)]
                ],
                r,
                m,
            )
        for i in range(35):
            y = i * 3.56 / 34.0 - 1.78
            x = 0.94 * hullwidth(y) * sign
            block("朱欄", (x, y, railz(y) + 0.086), (0.021, 0.021, 0.148), verm, bv=0.0026)
            if i % 2 == 0:
                ball("望柱", (x, y, railz(y) + 0.181), 0.014, brass, num=12)
        for q in [-1.0, 1.0]:
            x1 = sign * 0.205
            y1 = q * 1.64
            for i in range(5):
                line(
                    "索",
                    [
                        (
                            x1 + (0.041 + i * 0.0045) * cos(u * TAU / 48),
                            y1 + 0.06 * sin(u * TAU / 48),
                            railz(y1) + 0.015 + 0.007 * i,
                        )
                        for u in range(48)
                    ],
                    0.0058,
                    amber,
                    close=True,
                )
            block("繫柱", (x1, y1, railz(y1) + 0.033), (0.035, 0.035, 0.074), black, bv=0.005)
            ball("柱頭", (x1, y1, railz(y1) + 0.073), 0.024, brass)
    for end in spr:
        y = 1.783 * end
        w = hullwidth(y) * 0.94
        for z, m, r in [
            (0.164, cinn, 0.018),
            (0.18, brass, 0.004),
            (0.015, verm, 0.019),
            (0.033, brass, 0.003),
            (0.109, verm, 0.011),
        ]:
            line("雕欄", [(-w, y, railz(y) + z), (w, y, railz(y) + z)], r, m)
        for i in range(-4, 5):
            x = w * 0.216 * i
            block("朱欄", (x, y, railz(y) + 0.089), (0.018, 0.022, 0.166), verm, bv=0.003)
            if i % 2 == 0:
                ball("望柱", (x, y, railz(y) + 0.178), 0.012, brass)


def hall():
    block("艙", (0, -0.035, 0.371), (0.633, 2.63, 0.292), cinn, bv=0.016)
    for i in range(9):
        y = -1.35 + i * 0.3275
        for d in spr:
            x = d * 0.35
            line("圓柱", [(x, y, 0.21), (x, y, 0.93)], 0.019, verm)
            for z in [0.26, 0.771, 0.801]:
                line("柱箍", [(x, y, z), (x, y, z + 0.019)], 0.023, brass)
        block("栱", (0, y, 0.867), (0.87, 0.027, 0.063), mal, bv=0.006)
        block("梁", (0, y, 0.903), (0.923, 0.036, 0.036), cinn, bv=0.004)
    for d in spr:
        for i in range(8):
            y = -1.19 + i * 0.328
            x = 0.344 * d
            for j in range(6):
                t = y + (0.042 * j - 0.102)
                block("欞", (x, t, 0.56), (0.011, 0.012, 0.43), verm, bv=0.002)
            block("檻", (x, y, 0.614), (0.026, 0.35, 0.024), brass, bv=0.004)
        for z, m in [(0.912, verm), (0.822, mal), (0.793, brass), (0.737, verm)]:
            block("雀替", (d * 0.362, -0.035, z), (0.062, 2.69, 0.033), m, bv=0.005)


def lamp(x, y, z):
    line("燈桿", [(0.72 * x, y, z + 0.127), (x, y, z + 0.127), (x, y, z + 0.072)], 0.007, brass)
    ball("燈", (x, y, z), (0.062, 0.062, 0.081), silk, num=32)
    for i in range(10):
        a = i * TAU / 10
        line(
            "竹絲",
            [
                (x + 0.0625 * cos(a) * cos(b), y + 0.0625 * sin(a) * cos(b), z + 0.081 * sin(b))
                for b in [-1.21 + j * 2.42 / 14 for j in range(15)]
            ],
            0.00123,
            brass,
        )
    for b in spr:
        for h, r, m in [(0.076, 0.032, brass), (0.084, 0.024, cinn)]:
            ball("燈座", (x, y, z + h * b), (r, r, 0.008), m, num=16)
    line("穗", [(x, y, z - 0.086), (x, y, z - 0.16)], 0.0076, verm)


def roof(y0, a, b, h):
    # straight ridge, concave tiled slopes, four rising hips and turned finials
    def elev(x, y):
        u, v = abs(x) / a, abs(y - y0) / b
        q = min(1.08, max(u, v))
        return h + 0.174 * (1.0 - q) ** 2 + 0.057 * (1.0 - q) + 0.116 * (u * v) ** 3

    def face(s, t, r=0, edge=0):
        def xy(u, v):
            # s and t are the X and Y components of the edge normal
            return ((s * a + t * a * (u * 2.0 - 1.0)) * v, y0 + (t * b + s * b * (u * 2.0 - 1.0)) * v)

        meshgrid("黃琉璃", xy, lambda x, y: elev(x, y), 38, 23, cap)
        n = max(13, int(round(2 * (b if s else a) / 0.037)))
        for i in range(n + 1):
            u = i / n
            if i not in (0, n):
                k = abs(u * 2.0 - 1.0)
                vs = [k + j * (1.0 - k) / 18 for j in range(19)]
                path = []
                for v in vs:
                    x, y = (a * (s * v + t * (u * 2 - 1)), y0 + b * (t * v + s * (u * 2 - 1)))
                    path.append((x, y, elev(x, y) + 0.002))
                line("筒瓦", path, 0.0075, glazed)
            x, y = xy(u, 1.0)
            ball("滴水", (x, y, elev(x, y) - 0.007), (0.014, 0.014, 0.014), glazed)
        for l, z, r, m in [
            (0.995, -0.012, 0.018, cinn),
            (0.98, -0.049, 0.013, mal),
            (0.983, -0.061, 0.004, brass),
            (1.0, 0.007, 0.004, glazed),
        ]:
            path = []
            for j in range(41):
                x, y = xy(j / 40.0, l)
                path.append((x, y, elev(x, y) + z))
            line("簷", path, r, m)

    for s in spr:
        face(s, 0)
        face(0, s)
        for t in spr:
            path = []
            for i in range(30):
                u = i / 29
                x = s * a * u
                y = y0 + t * b * u
                path.append((x, y, elev(x, y) + 0.036 + 0.094 * u**18))
            line("角脊", path, 0.022, ridge)
            line("金脊", [(x, y, z + 0.021) for x, y, z in path], 0.009, glazed)
            for u in [0.71, 0.78, 0.85, 0.92, 0.985]:
                x = s * a * u
                y = y0 + t * b * u
                z = elev(x, y) + 0.076 + 0.082 * u**18
                ball("走獸", (x, y, z), (0.017, 0.017, 0.023), brass)
    for r, z, m in [
        (0.084, 0.22, ridge),
        (0.062, 0.252, brass),
        (0.05, 0.287, cap),
        (0.039, 0.328, glazed),
        (0.022, 0.367, brass),
    ]:
        ball("攢尖", (0, y0, h + z), (r, r, r * 0.84), m, num=24)


keel()
hall()
for a, b, h, y in [
    (0.477, 0.556, 0.951, -0.934),
    (0.492, 0.562, 0.972, 0.906),
    (0.528, 0.646, 1.149, -0.016),
]:
    roof(y, a, b, h)
for i in [-1, 1]:
    for y in [-1.385, -0.771, 0.0, 0.729, 1.363]:
        lamp(i * 0.519, y, 0.672)
    for j in [-1, 1]:
        lamp(i * 0.299, j * 1.56, 0.652)
sc.render.film_transparent = True
sc.render.image_settings.color_mode = "RGBA"
sc.world.node_tree.nodes["Background"].inputs[1].default_value = 0.39
light("晨金", (-3.7, 1.51, 3.16), (0, 0, 0.7), 432, (1.0, 0.819, 0.619), width=0.75, height=2.15)
light("天青", (2.8, 1.31, 2.73), (0, 0, 0.65), 154, (0.69, 0.819, 1.0), width=1.51, height=3.26)
light("水光", (-1.37, -3.4, 0.98), (0, 0, 0.59), 127, (0.929, 0.651, 0.42), width=2.41, height=0.27)
sc.view_settings.exposure = -0.1
cam = point_camera()
cam.location = (0, 0, 9.0)
cam.rotation_euler = (0.0, 0.0, 0.0)
cam.data.type = "ORTHO"
cam.data.ortho_scale = 1.32
cam.data.dof.use_dof = False
drop("畫舫", 248, 331, 248, False, ratio=3)
