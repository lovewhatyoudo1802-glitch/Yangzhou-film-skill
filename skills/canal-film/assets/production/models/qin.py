import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from studio import *


def qin_lacquer():
    m = mat("髹漆 ・ 鹿角霜", (0.032, 0.006, 0.004), 0.31, 0.24, 0.27)
    p = at(m)
    streak = vec(m, "MULTIPLY", p, (8.1, 0.77, 2.4))
    base = noise(m, streak, 3.6, 7, 0.62, 0.52)
    g = noise(m, p, 6, 7, 0.61, 0.47)
    n = noise(m, streak, 24, 5, 0.59, 0.19)
    nc = noise(m, p, 30, 4, 0.59, 0.25, True)
    cells = node(m, "TexVoronoi")
    cells.feature = "DISTANCE_TO_EDGE"
    cells.inputs["Scale"].default_value = 6.38
    vec2 = vec(m, "ADD", p, vec(m, "MULTIPLY", nc, (0.012, 0.013, 0)))
    plug(m, vec(m, "MULTIPLY", vec2, (1.03, 1.9, 1.0)), cells.inputs["Vector"])
    crack = lut(m, cells.outputs[0], [(0, (0.9,) * 3), (0.003, (0.55,) * 3), (0.014, (0.0,) * 3)])
    color = lut(
        m,
        op(m, "ADD", op(m, "MULTIPLY", base, 0.6), op(m, "MULTIPLY", g, 0.40)),
        [
            (0.31, (0.0019, 0.0011, 0.0012)),
            (0.48, (0.022, 0.0032, 0.0009)),
            (0.532, (0.063, 0.005, 0.0017)),
            (0.58, (0.137, 0.015, 0.003)),
            (0.69, (0.319, 0.074, 0.008)),
        ],
    )
    layer = mix(m, n, color, (0.36, 0.135, 0.084), "MULTIPLY")
    layer = mix(m, crack, layer, (0.246, 0.059, 0.011))
    rgb(m, layer)
    fine = noise(m, p, 431, 2, 0.61)
    b = bump(m, n, 0.204, 0.00037)
    b = bump(m, fine, 0.214, 0.000085, b)
    b = bump(m, op(m, "SUBTRACT", 1.0, crack), 0.37, 0.00041, b)
    h = bs(m)
    plug(m, op(m, "ADD", 0.136, op(m, "MULTIPLY", g, 0.274)), h.inputs["Roughness"])
    h.inputs["Coat Weight"].default_value = 0.41
    h.inputs["Coat Roughness"].default_value = 0.18
    plug(m, b, h.inputs["Coat Normal"])
    return m


def silk():
    m = mat("纏絲 ・ 琴弦", (0.68, 0.49, 0.291), 0.31, 0.36, 0.46)
    p = at(m)
    n = noise(m, p, 155, 3, 0.56, 0.47)
    phase = node(m, "TexWave")
    phase.wave_type = "BANDS"
    phase.bands_direction = "Y"
    phase.inputs["Scale"].default_value = 343
    phase.inputs["Distortion"].default_value = 1.12
    plug(m, vec(m, "ADD", p, vec(m, "MULTIPLY", p, (0.0, 0.0, 0.15))), phase.inputs["Vector"])
    v = phase.outputs[0]
    normal = bump(m, v, 0.4, 0.000276)
    bump(m, n, 0.38, 0.000164, normal)
    rgb(m, mix(m, v, (0.36, 0.21, 0.091), (0.85, 0.682, 0.42)))
    bs(m).inputs["Sheen Weight"].default_value = 0.23
    return m


def orchestra():
    # A section modelled in the register of the seventh harmonic.
    black = qin_lacquer()
    z = lambda x, y: -0.116 * x * x - 0.003 * ((y * 0.18) ** 2)
    meshgrid("弧面 ・ 漆胎", lambda u, v: (2.17 * (u - 0.5), 13 * (v - 0.5)), z, 112, 28, black)
    brass = surface(
        "金邊", (0.181, 0.059, 0.007), (0.841, 0.616, 0.202), (1.0, 1.0, 1.0), 118, 0.281, 0.00026, 0.86
    )
    dot = surface(
        "螺鈿 ・ 徽",
        (0.22, 0.137, 0.061),
        (0.84, 0.774, 0.581),
        (2.0, 1.0, 1.0),
        26,
        0.252,
        0.00041,
        0.52,
    )
    bs(dot).inputs["Coat Weight"].default_value = 0.49
    if "Thin Film Thickness" in bs(dot).inputs:
        bs(dot).inputs["Thin Film Thickness"].default_value = 390
        bs(dot).inputs["Thin Film IOR"].default_value = 1.54
    for a, y in enumerate([-1.2, -0.81, 0, 0.81, 1.2]):
        r = 0.036 if a != 2 else 0.051
        x = -0.651
        t = z(x, y)
        for i, ma in enumerate([brass, dot]):
            q = ball(
                "星徽",
                (x, y, t - 0.00029 + i * 0.00072),
                (r - i * 0.0032, r - i * 0.0032, 0.00168),
                ma,
                num=72,
            )
            q.rotation_euler.y = -0.15
    m = silk()
    solo = silk()
    rgb(solo, (0.95, 0.588, 0.167, 1))
    bs(solo).inputs["Emission Color"].default_value = (1.0, 0.592, 0.215, 1.0)
    bs(solo).inputs["Emission Strength"].default_value = 0.19
    for i in range(7):
        a = i - 3
        pts = [
            (0.164 * a, y, z(0.164 * a, y) + 0.075) for y in [-6, -5, -4, -3, -2, -1, 0, 1, 2, 3, 4, 5, 6]
        ]
        r = (0.00655 - 0.000444 * i) * (1.13 if a == 0 else 1.0)
        cord = line("一弦一柱 %d" % (i + 1), pts, r, (solo if a == 0 else m), bz=True, res=4)
        # Excursions are rendered as time-sampled transverse standing waves, antinode in frame.
        for f in range(62, 99):
            base = {
                0: [(64, 0.033, 9.3), (80, 0.016, 9.44)],
                2: [(76, 0.021, 8.3)],
                -1: [(80, 0.028, 9.7)],
                1: [(88, 0.021, 7.8)],
                -2: [(92, 0.023, 10.8)],
            }.get(a, [])
            cord.location.x = sum(
                A * math.cos((f - q) * om * TAU / 25.0) * exp(-0.19 * (f - q)) if f >= q else 0
                for q, A, om in base
            )
            cord.location.z = sum(
                A * 0.27 * math.sin((f - q) * om * TAU / 25.0) * exp(-0.226 * (f - q)) if f >= q else 0
                for q, A, om in base
            )
            key(cord, "location", f)
    t = mat("金塵", (0.161, 0.071, 0.017), 0.22, 0.65)
    for i in range(340):
        x = rng(-0.79, 0.79)
        y = rng(-0.95, 0.95)
        p = rng(0.00019, 0.0011)
        ball("微塵", (x, y, z(x, y) + p * 0.7), p, t, num=5)
    flash = light(
        "弦光", (-1.18, 0.45, 0.37), (0, 0, 0.0), 44, (1.0, 0.62, 0.25), width=0.092, height=0.57
    )
    light("弦後", (1.48, 0.88, 0.51), (0, 0.11, 0), 53, (0.44, 0.72, 1.0), width=0.087, height=0.92)
    light("案外", (0.32, -2.74, 2.36), (0, -0.2, 0), 10, (1.0, 0.584, 0.18), width=1.6, height=1.02)
    fill = light(
        "薄暮", (-0.39, 0.951, 1.62), (0, 0, 0), 1.15, (1.0, 0.672, 0.316), width=0.098, height=0.94
    )
    light("竹影", (-1.61, -1.06, 0.13), (0, 0, 0), 22, (1.0, 0.513, 0.184), width=0.035, height=0.36)
    glint = light("風動", (0, 0.2, 0.77), (0, 0.11, 0), 1.3, (1.0, 0.77, 0.425), width=0.05, height=0.91)
    cam = point_camera()
    sc.view_settings.exposure = -0.19
    sc.render.use_motion_blur = True
    sc.render.motion_blur_shutter = 0.39
    for f in range(62, 99):
        u = (f - 64) / 32
        y = -0.588 + 1.24 * u
        zc = 1.63 + 0.33 * interp(u, 0.0, 0.23) - 0.61 * interp(u, 0.36, 1.05)
        shoot(cam, f, (0, y - 2.82, zc), (0, y, 0.063), lens=69 + 12 * interp(u, 0.36, 1.0), stop=0.91)
        fill.location = (0.21 - 0.52 * u, 1.38, 0.8)
        key(fill, "location", f)
        glint.location = (-0.171 + 0.34 * interp(f, 70, 90), y, 0.472)
        key(glint, "location", f)
        glint.data.energy = 1.7 + 1.83 * interp(f, 77, 95)
        key(glint.data, "energy", f)
        flash.data.energy = 22 + 24 * exp(-(((f - 65) / 5) ** 2)) + 16 * exp(-(((f - 80) / 3) ** 2))
        key(flash.data, "energy", f)


orchestra()
drop("七弦", 64, 95, 77)
