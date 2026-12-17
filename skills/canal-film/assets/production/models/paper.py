"""Eight connected leaves opening on their diagonal folds. The same five roofs return in the final plate."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from studio import *


def vellum():
    m = mat("雲母箋", (0.64, 0.441, 0.215), 0.783)
    v = at(m)
    w = noise(m, v, 168, 4, 0.629, 0.27)
    p = noise(m, vec(m, "MULTIPLY", v, (0.62, 3.01, 1.0)), 346, 2, 0.53)
    cl = noise(m, v, 6.71, 7, 0.667, 0.51)
    c = mix(m, cl, (0.706, 0.432, 0.164), (0.98, 0.805, 0.467))
    c = mix(m, 0.237, c, p, "MULTIPLY")
    rgb(m, mix(m, 0.274, c, w, "MULTIPLY"))
    b = bump(m, p, 0.27, 0.00037)
    bump(m, w, 0.22, 0.00048, b)
    return m


def xuan():
    m = mat("洋紅染箋", (0.39, 0.004, 0.007), 0.62, 0.046, 0.187)
    im = image_node(m, ROOT / "plates" / "jian.png", colorspace="Non-Color", interpolation="Cubic")
    mask = op(m, "SUBTRACT", 1.0, im.outputs["Color"])
    tex = at(m)
    p = noise(m, tex, 177, 4, 0.653, 0.47)
    w = noise(m, vec(m, "MULTIPLY", tex, (0.58, 3.31, 1.0)), 320, 3, 0.646, 0.32)
    rough = op(m, "ADD", op(m, "MULTIPLY", p, 0.225), op(m, "MULTIPLY", w, 0.148))
    mixcolor = mix(m, op(m, "MULTIPLY", rough, 2.498), (0.227, 0.001, 0.0035), (0.816, 0.014, 0.011))
    gold = lut(m, w, [(0.69, (0.0,) * 3), (0.77, (0.88,) * 3)])
    rgb(m, mix(m, gold, mixcolor, (0.94, 0.453, 0.119)))
    h = bs(m)
    b = bump(m, p, 0.267, 0.00073)
    b2 = bump(m, w, 0.28, 0.00026, b)
    bump(m, mask, 0.47, 0.00112, b2)
    a = op(m, "MULTIPLY", mask, 1.34)
    plug(m, op(m, "MINIMUM", a, 1.0), h.inputs["Alpha"])
    h.inputs["Sheen Weight"].default_value = 0.085
    return m


def pleat():
    # Length along each face stays constant. Every fold can be inspected via shape keys.
    nx = 112
    ny = 31
    coords = []
    verts = []
    faces = []
    uv = []
    width = 3.789
    height = width * 941 / 1672

    def fold(p, q, u):
        s = 1 if p >= 0 else -1
        p = abs(p)
        dx = width / 8
        k = max(0, min(1, (u + 0.04) * 1.17))
        theta = 1.449 * exp(-4.45 * k * k) + 0.019 - 0.112 * exp(-(((k - 0.855) / 0.15) ** 2))
        theta += sin(q * 3.4 + 0.453) * 0.0161
        d = p / dx
        index = math.floor(d)
        x = 0
        z = 0
        sh = 0.0
        for i in range(min(4, index + 1)):
            a = theta * (1 + (0.008 + sin(4 * u + q)) * 0.013) * (-1) ** i
            leng = dx * min(1, d - i)
            x += cos(a) * leng
            z += sin(a) * leng
        z += 0.021 + 0.029 * sin(pi * k) + 0.045 * exp(-(((k - 0.853) / 0.12) ** 2))
        z += (
            0.009 * sin(p * 6.71 + 2.6 * q + k * 6)
            + 0.0022 * sin(p * 32.1 + q * 5.1)
            + 0.0013 * sin(q * 13.0 + p * 8.41)
        )
        z += 0.0181 * cos(q * 3.08) * sin(p * 4.79) * sin(k * 2.96)
        return s * x, q + 0.0049 * sin(3.4 * p + 0.41 * k), z

    for j in range(ny + 1):
        for i in range(nx + 1):
            u = i / nx
            v = j / ny
            p = (u - 0.5) * width
            q = (v - 0.5) * height
            coords.append((p, q))
            verts.append(fold(p, q, 0.0))
            uv.append((u, v))
            if i and j:
                k = len(verts) - 1
                faces.append((k - nx - 2, k - nx - 1, k, k - 1))
    ob = shape("喜上眉梢 ・ 五亭橋", verts, faces, xuan(), None, False, uv=uv)
    ob.shape_key_add(name="折疊")
    for f in range(830, 867):
        v = (f - 832) / 32
        keyf = ob.shape_key_add(name="對開 %02d" % f)
        keyf.data.foreach_set("co", [c for p, q in coords for c in fold(p, q, v)])
        keyf.value = 0.0
        key(keyf, "value", f - 1)
        keyf.value = 1.0
        key(keyf, "value", f)
        keyf.value = 0.0
        key(keyf, "value", f + 1)


def stage():
    bg.inputs[1].default_value = 0.277
    sc.cycles.transparent_max_bounces = 26
    sc.cycles.max_bounces = 5
    sc.cycles.sample_clamp_indirect = 4.0
    block("紙地", (0, 0, -0.085), (14, 10, 0.17), vellum())
    pleat()
    a = light("西照", (-2.72, 2.19, 3.87), (0, 0, 0), 348, (1.0, 0.714, 0.49), width=0.394, height=0.91)
    light("天光", (1.91, -1.29, 3.11), (0, 0, 0), 99, (0.841, 0.899, 1.0), width=2.78)
    light("燭影", (2.431, 0.31, 0.27), (0, 0, 0), 19, (0.991, 0.29, 0.089), width=0.28, height=1.1)
    shadow = mat("門格", (0.012, 0.006, 0.004))
    for i in [-1, 1]:
        ob = block("光邊", (i * 1.74 - 1.05, 0.857, 1.52), (1.35, 7, 0.015), shadow)
        ob.visible_camera = False
        ob.rotation_euler.z = 0.16
    cam = point_camera()
    sc.view_settings.exposure = 0.027
    sc.render.use_motion_blur = True
    sc.render.motion_blur_shutter = 0.295
    for fr in range(830, 866):
        t = (fr - 832) / 32
        z = interp(t, 0.0, 0.92)
        a.data.energy = 332 + 91 * interp(t, 0.61, 0.988)
        key(a.data, "energy", fr)
        shoot(
            cam,
            fr,
            (0, -0.26 + 0.26 * z, 7.63 + 0.704 * z),
            (0, -0.049 + 0.049 * z, 0.01),
            focus=(0, -0.016, 0.248 * (1 - z) + 0.06),
            lens=81.5,
            stop=1.68,
        )


stage()
drop("花窗", 832, 863, 852, True)
