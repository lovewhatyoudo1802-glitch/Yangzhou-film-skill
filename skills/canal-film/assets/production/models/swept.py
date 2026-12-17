"""一柄水色. A rigid silk tuanshan leaving a shallow vat of marbled water.
Motion keys refer to film frames. Two shapes for each field: a formed leaf,
and a travelling capillary wave on the wet surface of the lacquer bath."""

from pathlib import Path
import os, sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from studio import *
import numpy as np
from turnpath import arc, view, gate, ARC

seed = int(os.environ.get("YZ_CHIP", "18"))
seq = range(554, 596)
F = 566
W = 1.182
H = 0.966
src = ROOT / "sources/riverfan"


def materials():
    m = mat("水拓 · 金粉 / 青黛 / 花青", (0.193, 0.276, 0.204), 0.446, 0.02, 0.302)
    paper = image_node(m, src / f"river{seed}.png", interpolation="Cubic")
    pigment = image_node(m, src / f"metal{seed}.png", "Non-Color", interpolation="Linear")
    uv = node(m, "TexCoord").outputs["UV"]
    d = at(m)
    sep = node(m, "SeparateXYZ")
    plug(m, pigment.outputs[0], sep.inputs[0])
    metal, binder, stock = sep.outputs[0], sep.outputs[1], sep.outputs[2]
    weave = noise(m, vec(m, "MULTIPLY", uv, (1.1, 0.28, 1.0)), 1207.0, 3, 0.657, 0.047)
    cross = noise(m, vec(m, "MULTIPLY", uv, (0.21, 1.0, 1.0)), 886.0, 2, 0.675, 0.037)
    pool = noise(m, uv, 71.0, 4, 0.576, 0.358)
    particle = noise(m, uv, 326.0, 3, 0.577, 0.616)
    tooth = op(m, "MULTIPLY", weave, cross)
    flake = lut(
        m,
        particle,
        [(0.264, (0.373, 0.137, 0.023)), (0.411, (0.88, 0.491, 0.112)), (0.716, (1.0, 0.842, 0.45))],
    )
    ground = mix(m, 0.193, paper.outputs["Color"], tooth, "MULTIPLY")
    ground = mix(m, metal, ground, flake)
    height = node(m, "SeparateXYZ")
    plug(m, node(m, "NewGeometry").outputs["Position"], height.inputs[0])
    wet = op(
        m,
        "MAXIMUM",
        0.0,
        op(m, "SUBTRACT", 1.0, op(m, "MULTIPLY", op(m, "ABSOLUTE", height.outputs[2]), 49.0)),
    )
    surfaceColour = mix(m, op(m, "MULTIPLY", wet, 0.296), ground, (1.0, 0.915, 0.709))
    depth = op(m, "MAXIMUM", 0.0, op(m, "MULTIPLY", height.outputs[2], -1.0))
    depthweight = op(m, "EXPONENT", op(m, "MULTIPLY", depth, -3.163))
    rgb(m, mix(m, depthweight, (0.033, 0.091, 0.088), surfaceColour))
    plume = op(m, "MINIMUM", 1.0, op(m, "MULTIPLY", depth, 47.0))
    plug(m, ground, bs(m).inputs["Emission Color"])
    plug(
        m,
        op(m, "MULTIPLY", 0.316, op(m, "MULTIPLY", plume, depthweight)),
        bs(m).inputs["Emission Strength"],
    )
    plug(m, op(m, "MULTIPLY", metal, 0.95), bs(m).inputs["Metallic"])
    dry = op(m, "SUBTRACT", 0.51, op(m, "MULTIPLY", 0.248, binder))
    plug(m, op(m, "ADD", dry, op(m, "MULTIPLY", 0.061, pool)), bs(m).inputs["Roughness"])
    plug(m, op(m, "ADD", 0.036, op(m, "MULTIPLY", binder, 0.291)), bs(m).inputs["Coat Weight"])
    bs(m).inputs["Coat Roughness"].default_value = 0.202
    bs(m).inputs["Sheen Weight"].default_value = 0.068
    a = bump(m, tooth, 0.218, 0.00056)
    a = bump(m, pool, 0.148, 0.00041, a)
    a = bump(m, binder, 0.316, 0.00088, a)
    bump(m, metal, 0.483, 0.000995, a)
    return m


def foil(root):
    # Thin irregular flecks of gold held to the pigment. No specular billboard.
    gold = mat("箔金", (0.918, 0.628, 0.233), 0.239, 0.874, 0.442)
    rnd = random.Random(44)
    rng = rnd.uniform
    pts = []
    quads = []
    for _ in range(1041):
        t = rng(0.1, 6.272)
        r = sqrt(rng(0.08, 0.981))
        x, y, z = leaf_point(t, r)
        if y < -0.658:
            continue
        if (x - 0.25 * sin(y * 3.0)) ** 2 < 0.089 and rng(0, 1) > 0.22:
            continue
        w = 0.000347 + rng(0.0, 0.00436) ** 1.14
        if rng(0.0, 1.0) < 0.064:
            w *= 2.31
        k = len(pts)
        for j in range(5):
            a = 1.257 * j + rng(0.0, 0.46)
            q = rng(0.668, 1.436)
            pts.append((x + q * cos(a) * w, y + q * sin(a) * w, z + 0.000284 + w * rng(-0.18, 0.432)))
        quads.append(tuple(k + v for v in range(5)))
    shape("金粉", pts, quads, gold, root)


def leaf_point(t, r):
    # High shoulders and gently rounded foot. In plan the silk is nearly circular.
    k = (abs(cos(t)) ** 2.295 + abs(sin(t)) ** 2.295) ** (-1 / 2.295)
    x = cos(t) * k * r
    y = sin(t) * k * r
    x *= 0.936 + 0.061 * y - 0.026 * y * y
    x *= 1.0 + 0.00251 * sin(t * 6.0 - 0.9) * r
    z = 0.027 * (1.0 - x * x - y * y) + 0.0071 * x * y - 0.0085 * y + 0.006 * r * r * sin(4.0 * t + 0.27)
    z += 0.00133 * sin(y * 18.0 + x * 4.0) * sin(24.0 * x - 1.3) * r * r * r
    return x * W, y * H, z


def leaf(root):
    ma = materials()
    v = []
    uv = []
    faces = []
    N = 448
    R = 74
    v.append((0.0, 0.0, 0.027))
    uv.append((0.5, 0.5))
    for j in range(1, R + 1):
        for i in range(N):
            x, y, z = leaf_point(TAU * i / N, j / R)
            uv.append((0.5 + x / (2.0 * W), 0.5 + y / (2.0 * H)))
            v.append((x, y, z))
            a = i + 1 + (j - 1) * N
            b = (i + 1) % N + 1 + (j - 1) * N
            faces.append((0, a, b) if j == 1 else (a - N, a, b, b - N))
    leaf = shape("入水的絹面", v, faces, ma, root, True, uv=uv)
    solid = leaf.modifiers.new("雙面裱合", "SOLIDIFY")
    solid.thickness = 0.0072
    solid.offset = -1.0
    binding = surface(
        "竹篾胎骨",
        (0.166, 0.071, 0.026),
        (0.618, 0.353, 0.145),
        (0.7, 3.0, 1.0),
        78.0,
        0.421,
        0.00027,
        0.114,
    )
    silk = surface(
        "米色緣",
        (0.427, 0.243, 0.095),
        (0.968, 0.802, 0.476),
        (0.75, 2.0, 1.0),
        87.0,
        0.412,
        0.00049,
        0.12,
    )
    for y, z, w, m in [
        (1.0, -0.004, 0.0061, binding),
        (0.9987, 0.0002, 0.00378, silk),
        (0.9919, 0.00039, 0.00112, binding),
    ]:
        curve = []
        for i in range(N):
            x0, y0, z0 = leaf_point(TAU * i / N, y)
            curve.append((x0, y0, z0 + z))
        line("滾邊", curve, w, m, root, True, res=3)


def ferrule(root):
    # Single long bamboo handle, mortised into a short wooden mount.
    bamboo = surface(
        "湘妃竹柄",
        (0.246, 0.093, 0.021),
        (0.682, 0.417, 0.135),
        (8.31, 0.133, 6.1),
        24.0,
        0.291,
        0.00152,
        0.01,
        3,
    )
    gold = surface(
        "纏金絲",
        (0.337, 0.137, 0.019),
        (0.994, 0.645, 0.21),
        (3.0, 1.0, 4.0),
        141.0,
        0.233,
        0.00031,
        0.75,
    )
    walnut = surface(
        "燻邊竹",
        (0.049, 0.013, 0.004),
        (0.216, 0.057, 0.022),
        (9.0, 0.36, 1.0),
        18.0,
        0.221,
        0.00063,
        0.097,
    )
    coral = surface(
        "朱紅絲",
        (0.074, 0.005, 0.003),
        (0.482, 0.029, 0.007),
        (2.0, 12.0, 2.0),
        24.0,
        0.369,
        0.00041,
        0.104,
    )

    def lathe(name, sections, m, zbase=0.0014, facets=44):
        pts = []
        faces = []
        for i, (y, w, h) in enumerate(sections):
            for j in range(facets):
                u = TAU * j / facets
                pts.append((w * cos(u), y, zbase + h * sin(u)))
                if i:
                    b = i * facets + j
                    c = i * facets + (j + 1) % facets
                    faces.append((b - facets, b, c, c - facets))
        faces.append(tuple(range(facets)))
        faces.append(tuple(range(len(pts) - 1, len(pts) - facets - 1, -1)))
        return shape(name, pts, faces, m, root, True)

    lathe(
        "竹柄",
        [
            (-3.91, 0.058, 0.034),
            (-2.44, 0.061, 0.039),
            (-2.4, 0.059, 0.038),
            (-2.27, 0.052, 0.034),
            (-1.94, 0.047, 0.032),
            (-1.33, 0.042, 0.03),
            (-1.186, 0.045, 0.032),
            (-1.08, 0.052, 0.036),
            (-0.944, 0.074, 0.029),
            (-0.894, 0.08, 0.024),
        ],
        bamboo,
    )
    # Two cheeks where the stick meets the face, with horn and gilt pins.
    piece = [
        (-0.152, -0.808),
        (-0.152, -0.758),
        (-0.145, -0.743),
        (-0.123, -0.731),
        (-0.055, -0.724),
        (0.055, -0.724),
        (0.123, -0.731),
        (0.145, -0.743),
        (0.152, -0.758),
        (0.152, -0.808),
        (0.149, -0.908),
        (0.145, -0.94),
        (0.133, -0.964),
        (0.084, -0.984),
        (0.06, -1.026),
        (0.053, -1.1),
        (-0.053, -1.1),
        (-0.06, -1.026),
        (-0.084, -0.984),
        (-0.133, -0.964),
        (-0.145, -0.94),
        (-0.149, -0.908),
    ]

    def plate2(name, poly, z1, z2, mat):
        n = len(poly)
        verts = [(x, y, z) for z in [z1, z2] for x, y in poly]
        fs = [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))]
        for i in range(n):
            fs.append((i, n + i, n + (i + 1) % n, (i + 1) % n))
        shape(name, verts, fs, mat, root, False, 0.0055)

    plate2("雙片竹托", piece, 0.013, 0.045, bamboo)
    plate2("背托", piece, -0.026, -0.002, bamboo)
    for y1, y2, rr, m in [
        (-1.187, -1.073, 0.055, walnut),
        (-1.105, -1.076, 0.056, gold),
        (-1.18, -1.169, 0.056, gold),
        (-1.141, -1.135, 0.056, gold),
        (-1.23, -1.21, 0.047, gold),
    ]:
        lathe("束口", [(y1, rr, 0.043), (y2, rr, 0.043)], m, 0.003)
    for j in range(23):
        r = 0.046 + 0.0014 * cos(j * 0.137)
        y = -1.322 + j * 0.0058
        line(
            "束絲",
            [
                (r * sin(i * 0.19635), y + 0.00011 * i, 0.002 + 0.034 * cos(i * 0.19635))
                for i in range(33)
            ],
            0.00367,
            coral if j not in (2, 3, 18, 19) else gold,
            root,
        )
    for x in [-0.093, 0.093]:
        ball("銅釘", (x, -0.832, 0.044), (0.013, 0.013, 0.006), gold, root, num=24)
    # A narrow waist and a fine dark line carry the central composition into the paper.
    line("竹節", [(0, -1.079, 0.045), (0, -0.948, 0.045), (0, -0.729, 0.045)], 0.00109, gold, root)
    for k in [-1, 1]:
        line(
            "如意肩",
            [
                (k * x, y, 0.0451)
                for x, y in [
                    (0.033, -1.084),
                    (0.036, -1.02),
                    (0.053, -0.983),
                    (0.108, -0.952),
                    (0.123, -0.931),
                ]
            ],
            0.00159,
            walnut,
            root,
            bz=True,
        )
    return bamboo


def floatlake():
    # A lightly tinted surface with a narrow oil film on the far side of the moving contact.
    m = mat("漆池 · 水面", (0.008, 0.042, 0.038), 0.192, 0.061, 0.337)
    p = at(m)
    d = node(m, "TexCoord").outputs["UV"]
    dye = image_node(m, src / f"river{seed}.png")
    n0 = noise(m, p, 1.14, 6, 0.536, 0.34)
    sheen = noise(m, vec(m, "MULTIPLY", p, (0.86, 1.69, 1.0)), 0.736, 6, 0.516, 0.31)
    drift = vec(m, "MULTIPLY", noise(m, p, 1.44, 4, 0.537, 0.33, True), (0.066, 0.041, 0.0))
    advec = vec(m, "ADD", vec(m, "MULTIPLY", d, (0.92, 0.81, 1.0)), drift)
    plug(m, advec, dye.inputs["Vector"])
    line0 = lut(
        m,
        sheen,
        [(0.157, (0.002, 0.005, 0.008)), (0.479, (0.008, 0.035, 0.038)), (0.723, (0.015, 0.077, 0.068))],
    )
    ink = lut(
        m,
        n0,
        [
            (0.252, (0.001, 0.001, 0.001)),
            (0.39, (0.012, 0.012, 0.012)),
            (0.478, (0.101, 0.101, 0.101)),
            (0.573, (0.016, 0.016, 0.016)),
            (0.654, (0.084, 0.084, 0.084)),
        ],
    )
    pigment = mix(m, 1.0, dye.outputs["Color"], ink, "MULTIPLY")
    rgb(m, mix(m, 0.321, line0, pigment, "ADD"))
    bs(m).inputs["Coat Weight"].default_value = 0.177
    bs(m).inputs["Coat Roughness"].default_value = 0.173
    bs(m).inputs["IOR"].default_value = 1.338
    micro = noise(m, vec(m, "MULTIPLY", p, (1.2, 2.4, 1.0)), 6.8, 4, 0.493, 0.17)
    normal = bump(m, micro, 0.364, 0.00579)
    # Actual refraction under the leading edge. A dim green reflection remains behind it.
    # Deeper parts of the dipped silk disappear with distance through the opaque lacquer.
    glass = node(m, "BsdfGlass")
    glass.inputs["IOR"].default_value = 1.337
    glass.inputs["Roughness"].default_value = 0.049
    glass.inputs["Color"].default_value = (0.379, 0.715, 0.663, 1.0)
    plug(m, normal, glass.inputs["Normal"])
    blend = node(m, "MixShader")
    plug(m, bs(m).outputs[0], blend.inputs[1])
    plug(m, glass.outputs[0], blend.inputs[2])
    plug(m, op(m, "ADD", 0.207, op(m, "MULTIPLY", n0, 0.144)), blend.inputs[0])
    goal = next(o for o in m.node_tree.nodes if o.type == "OUTPUT_MATERIAL")
    lightpath = node(m, "LightPath")
    shadow = node(m, "MixShader")
    shade = node(m, "BsdfTransparent")
    shade.inputs[0].default_value = (0.47, 0.679, 0.643, 1.0)
    plug(m, lightpath.outputs["Is Shadow Ray"], shadow.inputs[0])
    plug(m, blend.outputs[0], shadow.inputs[1])
    plug(m, shade.outputs[0], shadow.inputs[2])
    plug(m, shadow.outputs[0], goal.inputs["Surface"])
    from drifting import drips

    n = 546 if scnsize > 1777 else 320
    a = np.load(ROOT / "cache" / ("sweep_" + ARC + "_" + str(n) + ".npz"))
    X, Y, Q = a["X"], a["Y"], a["waves"]
    ny, nx = X.shape
    rid = np.arange(nx * ny).reshape(ny, nx)
    a = rid[:-1, :-1].ravel()
    faces = np.column_stack((a, a + 1, a + nx + 1, a + nx))
    pts = np.stack([X.ravel(), Y.ravel(), np.zeros(X.size)], axis=1).astype("f4")
    uv0 = np.stack([(X.ravel() / 7.8) + 0.5, (Y.ravel() + 2.82) / 7.32], axis=1)
    ob = shape("漆池", pts.tolist(), faces.tolist(), m, smooth=True, uv=uv0.tolist())
    ob.shape_key_add(name="水")

    def capillary(x, y, amplitude, size, breadth, wavelength, shear=0.0):
        r = np.sqrt((X - x + shear * Y) ** 2 + (Y - y) ** 2 + 0.000116)
        a = r - size
        return (
            amplitude
            * np.exp(-np.minimum(37.0, (a / breadth) ** 2))
            * np.cos(
                TAU * a / wavelength
                + 0.226 * np.sin(9.0 * X + 11.0 * Y)
                + 0.096 * np.cos(X * 16.0 + Y * 32.0)
            )
        )

    # Attenuated rings made by the fan's initial sweep. The travelling waves above
    # carry the edge motion and smaller impacts follow the detached droplets below.
    for f in seq:
        t = (f - F) / 25.0
        z = 0.0041 * np.sin(9.7 * Y - 3.3 * X + 3.41 * t + 0.92 * np.cos(4.0 * X + 2.0 * Y - 0.724 * t))
        z += 0.0032 * np.sin(7.2 * X + 5.7 * Y - 0.71 * np.sin(X * 7.16) + 4.1 * t) + 0.0052 * np.sin(
            2.6 * Y - 3.0 * t - X * 0.39
        )
        z += 0.0021 * np.cos(
            Y * 18.0 + 9.11 * X + 1.7 * np.cos(3.7 * Y + 5.42 * X + 4.11 * t) - 0.715 * t
        )
        z += 1.21 * Q[f - 554]
        z += capillary(
            -0.697, 0.495, 0.0094 * exp(-1.45 * (t + 0.04)), 0.907 + 1.625 * t, 0.352, 0.276, 0.124
        )
        z += capillary(-0.041, 0.168, 0.0074 * exp(-1.31 * t), 0.807 + 1.331 * t, 0.277, 0.252, -0.161)
        z += capillary(
            -0.962,
            0.318,
            0.00567 * gate(f, 575.0, 580.0) * exp(-0.053 * max(f - 579.0, 0.0)),
            0.318 + 0.068 * (f - 578.0),
            0.242,
            0.193,
            -0.054,
        )
        for _, birth, r, dt, pt, p, v in drips():
            age = f - birth - dt
            if age < 0.0:
                continue
            x, y = (p + v * dt)[:2]
            z += capillary(
                x,
                y,
                0.0111 * (r / 0.019) * gate(age, 0.0, 1.15) * exp(-0.128 * age),
                0.028 + 0.072 * age,
                0.079 + 0.012 * age,
                0.114 + age * 0.0032,
            )
            z -= (
                np.exp(-np.minimum(35.0, ((X - x) ** 2 + (Y - y) ** 2) / 0.0032))
                * 0.0213
                * exp(-age * 1.03)
            )
        if f == seq[0]:
            ob.data.vertices.foreach_set("co", pts.ravel())
        pts[:, 2] = z.ravel()
        k = ob.shape_key_add(name="扇波 %02d" % f)
        k.data.foreach_set("co", pts.ravel())
        k.value = 0.0
        key(k, "value", f - 1)
        k.value = 1.0
        key(k, "value", f)
        k.value = 0.0
        key(k, "value", f + 1)
    sub = ob.modifiers.new("細波", "SUBSURF")
    sub.levels = 1
    sub.render_levels = 1
    return ob


def dew(root):
    # Contact beads collect near the last area to leave the bath.
    glass = mat("露", (0.83, 0.92, 0.947), 0.066, 0.017, 0.53)
    bs(glass).inputs["Transmission Weight"].default_value = 0.9
    bs(glass).inputs["IOR"].default_value = 1.35
    bs(glass).inputs["Coat Weight"].default_value = 0.29
    rnd = random.Random(209)
    for i in range(54):
        tt = rnd.uniform(0.15, 2.89)
        rr = rnd.uniform(0.874, 1.0) if i < 36 else rnd.uniform(0.24, 0.86)
        radius = rnd.uniform(0.0014, 0.0122) * (rr**0.6)
        x, y, z = leaf_point(tt, rr)
        ball(
            "漆珠",
            (x, y, z + radius * 0.12),
            (radius, radius * 0.971, radius * 0.556),
            glass,
            root,
            num=10,
        )
    for i, tt in enumerate([0.159, 0.212, 1.01, 1.27, 1.341, 2.26, 2.95, 2.38, 2.444, 2.712]):
        x, y, z = leaf_point(tt, 0.9978)
        r = 0.010 + 0.0181 * rnd.random()
        ball("水珠", (x, y, z - 0.0091), (r * 0.759, r * 0.786, r * 1.04), glass, root, num=14)


def detach(root):
    from drifting import drips, borne, GRAV

    m = mat("掛水", (0.64, 0.94, 0.873), 0.036, 0.029, 0.45)
    bs(m).inputs["Transmission Weight"].default_value = 0.849
    bs(m).inputs["IOR"].default_value = 1.336
    bs(m).inputs["Coat Weight"].default_value = 0.47
    for i, birth, r, dt, pt, p, v in drips():
        drop = ball("簷滴%02d" % i, (0.0, 0.0, 0.0), r, m, num=15)
        for f in seq:
            u = f - birth
            if u < 0.0:
                centre = borne(f, pt)
                centre[2] -= 0.0044 + 0.0052 * gate(u, -3.0, 0.0)
            else:
                centre = p + u * v - np.array([0.0, 0.0, 0.5 * GRAV * u**2])
            stretch = 1.0 + 0.829 * exp(-(((u + 0.29) / 0.89) ** 2)) + 0.228 * gate(u, 0.0, dt)
            scale = gate(u, -8.4, -1.54) * gate(u, dt + 0.676, dt - 0.288)
            radius = max(1.0e-6, r * scale)
            drop.location = centre.tolist()
            drop.scale = (radius * 0.91 / sqrt(stretch), radius * 0.99 / sqrt(stretch), radius * stretch)
            key(drop, "location", f)
            key(drop, "scale", f)


def flight():
    root = parent("撚轉 · 團扇")
    root.rotation_mode = "YXZ"
    leaf(root)
    ferrule(root)
    dew(root)
    foil(root)
    floatlake()
    detach(root)
    cam = point_camera()
    sc.render.use_motion_blur = True
    sc.render.motion_blur_shutter = 0.456
    sc.cycles.max_bounces = 5
    sc.cycles.transparent_max_bounces = 4
    sc.view_settings.exposure = -0.159
    sc.world.node_tree.nodes["Background"].inputs[1].default_value = 0.087
    light(
        "東窗",
        (-2.4, -1.34, 3.641),
        (-0.22, 0.05, 0.16),
        141.0,
        (1.0, 0.813, 0.619),
        width=1.46,
        height=2.17,
    )
    light(
        "天光",
        (1.843, 0.84, 3.16),
        (0.163, -0.5, 0.15),
        44.0,
        (0.472, 0.814, 1.0),
        width=1.873,
        height=1.965,
    )
    light(
        "竹光",
        (0.962, -2.12, 1.09),
        (0.023, -0.875, 0.097),
        14.1,
        (1.0, 0.692, 0.383),
        width=0.36,
        height=1.874,
    )
    edge = light(
        "西窗映水",
        (-2.34, 2.46, 3.912),
        (-1.82, 0.89, 0.0),
        52.0,
        (1.0, 0.69, 0.361),
        width=0.257,
        height=1.143,
    )
    rim = light(
        "揚波",
        (2.311, 2.468, 2.833),
        (0.52, 0.7, 0.19),
        21.0,
        (1.0, 0.77, 0.457),
        width=0.177,
        height=1.09,
    )
    sheen = light(
        "一抹金光",
        (-0.693, 2.41, 3.352),
        (-0.121, 0.03, 0.1),
        15.2,
        (1.0, 0.698, 0.319),
        width=0.079,
        height=0.633,
    )
    for l in bpy.data.lights:
        if l.name == "天光":
            l.specular_factor = 0.126
        if l.name in ("東窗", "竹光"):
            l.specular_factor = 0.42
        if l.name in ("揚波", "西窗映水"):
            l.specular_factor = 0.70
    for f in seq:
        j = f - F
        o = interp(j, -5.0, 20.0)
        root.location, root.rotation_euler = arc(f)
        pose(root, f)
        glint = interp(j, 4.0, 27.0)
        rim.location.x = 2.6 - glint * 0.97
        key(rim, "location", f)
        sheen.location.x = -0.693 + 1.836 * interp(j, 9.0, 29.0)
        key(sheen, "location", f)
        sheen.data.energy = 10.0 + 16.7 * interp(j, 17.0, 27.0)
        key(sheen.data, "energy", f)
        edge.location.y = 2.31 + 0.41 * o
        key(edge, "location", f)
        eye, target, focus = view(f)
        shoot(cam, f, eye, target, focus, lens=60.6, stop=4.723)


scnsize = int(sys.argv[sys.argv.index("--") + 2])
flight()
drop("漆扇迴瀾", 555, 592, 584, True)
