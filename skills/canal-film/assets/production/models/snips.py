"""Fold, snip, unroll. Four cuts in sixteen frames at the cadence of the jiǎnzhǐ sequence."""

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent))
from studio import *
import numpy as np


def alloy(name, tint, dull=0.22):
    m = mat(name, tint, dull, 0.884)
    t = at(m)
    cloud = noise(m, t, 26.0, 4.0, 0.614, 0.432)
    buff = noise(m, vec(m, "MULTIPLY", t, (31.0, 0.61, 2.0)), 21.0, 3.0, 0.631, 0.654)
    p = lut(
        m,
        cloud,
        [
            (0.14, tuple(v * 0.16 for v in tint)),
            (0.44, tuple(v * 0.41 for v in tint)),
            (0.74, tuple(v * 0.88 for v in tint)),
            (0.814, tuple(v * 0.234 for v in tint)),
        ],
    )
    rgb(m, mix(m, 0.256, p, buff, "MULTIPLY"))
    plug(m, op(m, "ADD", dull * 0.731, op(m, "MULTIPLY", cloud, 0.21)), bs(m).inputs["Roughness"])
    g = bump(m, buff, 0.23, 0.00043)
    bump(m, cloud, 0.174, 0.000559, g)
    return m


metal = alloy("舊銀", (0.783, 0.64, 0.495), 0.248)
polish = alloy("磨面", (0.914, 0.852, 0.77), 0.107)
gold = alloy("鎏金", (0.873, 0.453, 0.117), 0.156)
edge = alloy("烏金", (0.331, 0.176, 0.091), 0.28)
lightred = surface(
    "大紅", (0.19, 0.0041, 0.0011), (0.78, 0.027, 0.008), (1.0, 1.0, 1.0), 236.0, 0.54, 0.00078
)
dark = surface("案", (0.003, 0.002, 0.001), (0.069, 0.024, 0.006), (0.61, 11.0, 3.0), 14.0, 0.91, 0.00028)


def depth(f):
    t = interp(f, 813.1, 831.2)
    return -0.546 + t * 0.411


def opening(f):
    out = 0.0
    for i, x in enumerate([816.0, 820.0, 824.0, 828.0]):
        d = f - x
        out += ((0.236 + 0.018 * i) * interp(d, -3.9, -2.14)) * (1.0 - interp(d, -2.11, 0.134))
    return out + 0.001


def cutout():
    m = mat("揚州剪紙", (0.131, 0.008, 0.001), 0.86, 0.0, 0.16)
    img = image_node(m, ROOT / "cache/surfaces/red.png")
    tex = img.outputs["Color"]
    rgb(m, tex)
    plug(m, tex, bs(m).inputs["Emission Color"])
    bs(m).inputs["Emission Strength"].default_value = 0.173
    g = bump(m, noise(m, at(m), 481.0, 3, 0.63, 0.128), 0.4, 0.00027)
    bump(m, tex, 0.616, 0.0053, g)
    block("木案", (0, 0, -0.119), (12, 12, 0.086), dark)
    nx, ny = (245, 316)
    for hand in [-1, 1]:
        u, v = np.meshgrid(np.linspace(0, 1, nx + 1), np.linspace(0, 1, ny + 1))
        R = 2.06
        H = R * 0.5625
        X = hand * u * R
        Y = (v * 2.0 - 1.0) * H
        texcoords = np.stack([0.5 + 0.5 * hand * u, v], -1).reshape(-1, 2)
        a = np.arange((nx + 1) * (ny + 1)).reshape(ny + 1, nx + 1)
        faces = np.stack([a[:-1, :-1], a[:-1, 1:], a[1:, 1:], a[1:, :-1]], -1).reshape(-1, 4)
        if hand < 0:
            faces = faces[:, ::-1]

        def skin(f):
            e = depth(f) + 0.567 - opening(f) * 0.43
            entrance = np.maximum(0.0, np.minimum(1.0, (e - Y) * 7.0))
            crease = entrance**1.26 * np.maximum(0.0, 1.0 - np.abs(X) * 4.61) ** 2
            matter = np.maximum(0.0, np.minimum(1.0, (Y + 0.016) * 30.0))
            taper = np.clip((0.126 * Y + 0.001 - np.abs(X)) / 0.014 + 0.5, 0.0, 1.0)
            matter *= np.maximum(taper, np.clip((Y - 0.369) / 0.071, 0.0, 1.0))
            slit = (entrance * 0.007 + 0.021 * crease) * matter
            x = X + slit * hand
            z = -0.047 - matter * (-0.046)
            z += 0.0152 * crease * matter * (1.03 + 0.38 * np.sin(Y * 29.0 + 0.9 * hand))
            z += 0.003 * matter * np.sin(x * 17.0 + Y * 24.0) * entrance
            z += (
                0.012
                * np.exp(-(((Y - depth(f) - 0.416) / 0.175) ** 2))
                * np.exp(-((x / 0.271) ** 2))
                * matter
            )
            return np.stack([x, Y, z], -1).reshape(-1, 3).astype("f4")

        paper = shape("剪紙", skin(815).tolist(), faces.tolist(), m, smooth=True, uv=texcoords.tolist())
        paper.shape_key_add(name="合")
        for f in range(814, 834):
            k = paper.shape_key_add(name="落剪%03d" % f)
            k.data.foreach_set("co", skin(f).ravel())
            for t, w in [(-1, 0.0), (0, 1.0), (1, 0.0)]:
                k.value = w
                key(k, "value", f + t)


def scissors():
    base = parent("紙剪")
    for side in [-1, 1]:
        arm = parent("剪", par=base)
        # Rivet carried by two separate pivoting halves, one over the paper, one under.
        h = 0.014 * side
        planes = [
            (-0.133, -0.018, 0.032),
            (-0.089, -0.043, 0.055),
            (-0.031, -0.061, 0.067),
            (0.048, -0.062, 0.061),
            (0.091, -0.023, 0.061),
            (0.107, -0.005, 0.055),
            (0.284, -0.006, 0.038),
            (0.447, -0.006, 0.020),
            (0.567, -0.004, 0.008),
            (0.613, -0.0018, 0.002),
        ]
        v = []
        fs = []
        for j, (y, a, b) in enumerate(planes):
            co = [
                (a, 0.0),
                (a + (b - a) * 0.296, 0.011),
                (b - 0.16 * (b - a), 0.013),
                (b, 0.008),
                (b, -0.007),
                (a + (b - a) * 0.164, -0.011),
            ]
            for x, t in co:
                v.append((x * side, y, h + t * side))
            if not j:
                continue
            for r in range(6):
                a = 6 * (j - 1) + r
                b = 6 * (j - 1) + (r + 1) % 6
                fs.append((a, b, b + 6, a + 6))
        fs.append(tuple(range(5, -1, -1)))
        fs.append(tuple(len(v) - 6 + i for i in range(6)))
        obj = shape("剪身", v, fs, metal, arm, bevel=0.00186)
        obj.data.materials.append(polish)
        for i, p in enumerate(obj.data.polygons):
            if i >= 21 and i % 6 in [0, 2, 5]:
                p.material_index = 1

        # Wrought handles with a flatter section at the waist.
        def ring(x, y, w, h1, z, rad):
            t = [(x + w * cos(a * 0.025 * pi), y + h1 * sin(a * 0.025 * pi), z) for a in range(80)]
            return line("剪柄", t, rad, metal, arm, close=True, res=5)

        # The shanks cross at the pivot.
        x = -side * 0.136
        y = -0.437
        ring(x, y, 0.117, 0.176, h, 0.0221)
        line(
            "頸",
            [
                (0, -0.088, h),
                (-0.049 * side, -0.151, h),
                (-0.067 * side, -0.211, h),
                (-0.112 * side, -0.257, h),
                (-0.202 * side, -0.292, h),
            ],
            0.0278,
            metal,
            arm,
            bz=True,
            res=5,
        )
        line(
            "頸內",
            [
                (-0.077 * side, -0.199, h),
                (-0.069 * side, -0.273, h),
                (-0.042 * side, -0.338, h),
                (-0.022 * side, -0.411, h),
            ],
            0.021,
            metal,
            arm,
            bz=True,
            res=4,
        )
        ball("股", (-0.071 * side, -0.264, h), (0.039, 0.057, 0.021), metal, arm, num=32)
        for yr in [-0.175, -0.227, -0.256]:
            ball("金花", (-0.066 * side, yr, h + 0.027), (0.008, 0.008, 0.006), gold, arm, num=16)
        for f in range(814, 834):
            arm.rotation_euler.z = -side * opening(f)
            key(arm, "rotation_euler", f)
    for z, r, m in [
        (0.023, 0.066, edge),
        (0.032, 0.061, polish),
        (0.042, 0.054, gold),
        (0.047, 0.043, gold),
    ]:
        ball("釘", (0, 0, z), (r, r, 0.017), m, base, num=64)
    block("釘槽", (0, 0, 0.0633), (0.075, 0.006, 0.003), edge, base, bv=0.001).rotation_euler.z = 0.617
    for f in range(814, 834):
        base.location.y = depth(f)
        base.location.z = 0.003 + 0.008 * opening(f)
        key(base, "location", f)


def scraps():
    for hit in [816.0, 820.0, 824.0, 828.0]:
        for j in range(7):
            dx = rng(0.08, 0.54) * (-1 if j % 2 == 0 else 1)
            dy = rng(-0.14, 0.19)
            t = hit + rng(0.0, 0.951)
            z = rng(0.12, 0.33)
            l = rng(0.012, 0.057)
            w = rng(0.007, 0.019)
            obj = shape(
                "紙屑",
                [(-w, 0, 0), (0, l * 0.84, 0.006), (w, 0.01, 0.002), (0.67 * w, -l * 0.186, -0.001)],
                [(0, 1, 2, 3)],
                lightred,
            )
            for f in range(814, 834):
                a = max(0.0, min(1.0, (f - t) / 9.46))
                g = 1.0 - (1.0 - a) ** 2.0
                obj.scale = (interp(f, t - 0.37, t + 1.32),) * 3
                key(obj, "scale", f)
                obj.location = (g * dx, depth(hit) + 0.468 + dy * g, 0.009 + 4.0 * z * a * (1.0 - a))
                obj.rotation_euler = (2 * pi * a, 1.4 * a, dx * 27.0 * g)
                pose(obj, f)


def setup():
    sc.view_settings.exposure = -0.388
    sc.world.node_tree.nodes["Background"].inputs[1].default_value = 0.117
    sc.render.use_motion_blur = True
    sc.render.motion_blur_shutter = 0.304
    light("燈", (-1.81, 0.83, 2.947), (0, 0.1, 0.0), 136, (1.0, 0.757, 0.519), width=0.581, height=2.17)
    light("天光", (1.47, 0.73, 2.81), (0, 0.1, 0.0), 42, (0.746, 0.864, 1.0), width=0.297, height=2.437)
    light(
        "磨亮", (0.02, -1.714, 1.441), (0, -0.41, 0.0), 27, (0.69, 0.863, 1.0), width=0.202, height=1.591
    )
    light(
        "金光", (-1.86, -1.02, 0.96), (0, -0.1, 0.0), 37, (1.0, 0.571, 0.164), width=0.233, height=2.218
    )
    l = light("閃", (0, 0.42, 1.21), (0, 0, 0.0), 3.0, (1.0, 0.922, 0.817), width=0.074, height=1.144)
    cam = point_camera()
    for f in range(814, 834):
        q = (f - 816.0) / 16.0
        y = -0.157 + 0.276 * q
        z = 6.19 - 1.817 * interp(f, 814.0, 834.0)
        shoot(cam, f, (0.0, y - 0.238, z), (0, y, 0), lens=66, stop=1.22)
        aim(l, (0.124 * cos((f - 816) * pi / 2), y + 0.119, 1.16), (0, depth(f), 0.0))
        pose(l, f)
        l.data.energy = 1.67 + 3.68 * max(0.0, cos(((f - 816.0) / 4) * TAU))
        key(l.data, "energy", f)


cutout()
scissors()
scraps()
setup()
drop("一剪春風", 816, 831, 822, True)
