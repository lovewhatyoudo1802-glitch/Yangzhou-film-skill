"""The embroiderer's thread. Three twisted plies, individually coloured and intermittently
frayed fibres slide through a hollow, burnished eye. The geometric centre of the eye never shifts."""

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent))
from studio import *
import numpy as np


def metal():
    m = mat("針・鍛銀", (0.823, 0.752, 0.645), 0.154, 0.979)
    if "Anisotropic IOR Level" in bs(m).inputs:
        bs(m).inputs["Anisotropic IOR Level"].default_value = 0.34
    v = at(m)
    c = noise(m, vec(m, "MULTIPLY", v, (38.0, 0.46, 37.0)), 59.0, 4, 0.531, 0.114)
    src = noise(m, v, 72.0, 3, 0.617, 0.34)
    plug(m, op(m, "ADD", 0.083, op(m, "MULTIPLY", c, 0.193)), bs(m).inputs["Roughness"])
    g = bump(m, src, 0.156, 0.00013)
    bump(m, c, 0.122, 0.000092, g)
    return m


def build_eye():
    from forge import cast

    v, F = cast()
    mesh = bpy.data.meshes.new("銀")
    mesh.vertices.add(len(v))
    mesh.vertices.foreach_set("co", v.ravel())
    mesh.loops.add(F.size)
    mesh.loops.foreach_set("vertex_index", F.ravel())
    mesh.polygons.add(len(F))
    mesh.polygons.foreach_set("loop_start", np.arange(len(F), dtype="i4") * 4)
    mesh.materials.append(metal())
    mesh.update()
    shaft = link(bpy.data.objects.new("穿珠", mesh))
    mod = shaft.modifiers.new("精磨", "SMOOTH")
    mod.factor = 0.794
    mod.iterations = 29
    mesh.polygons.foreach_set("use_smooth", np.ones(len(F), bool))
    shaft.rotation_euler.y = 0.249
    shaft.scale = (0.849, 1.0, 0.946)


def silk():
    palette = []
    for i, tint in enumerate(
        [
            (0.514, 0.0036, 0.004),
            (0.238, 0.0017, 0.002),
            (0.782, 0.0172, 0.004),
            (0.419, 0.0032, 0.001),
            (0.109, 0.0005, 0.001),
            (0.52, 0.007, 0.006),
        ]
    ):
        m = mat("生絲 %02d" % i, tint, 0.324 + i * 0.018, 0.079)
        if "Sheen Weight" in bs(m).inputs:
            bs(m).inputs["Sheen Weight"].default_value = 0.131
            bs(m).inputs["Sheen Tint"].default_value = (0.487, 0.057, 0.033, 1.0)
        palette.append(m)
    # mesh topology is constant through the take. The fibres move along a three-dimensional catenary-like path.
    nu = 583
    ns = 5
    bundle = []
    for twist in range(3):
        for j in range(23):
            r = rng(0.009, 0.020)
            off = rng(0.0, 2 * pi)
            rad = rng(0.0017, 0.0033)
            if j < 6:
                r *= 0.54
                rad *= 1.91
            loose = 0.0
            if j >= 18:
                r *= 1.296
                rad *= 0.294
                loose = rng(0.005, 0.028)
            span = rng(-0.032, 0.016)
            bundle.append((twist * TAU / 3, r, off, rad, loose, span))
        bundle.append((twist * TAU / 3, 0.0, 0, 0.0148, 0, 0))
    g = np.random.default_rng(3147)
    M = len(bundle)
    mesh = np.array(bundle, np.float32)
    phi, r, off, rad, loose, start = [i[:, None] for i in mesh.T]
    R = g.random((M, 1), dtype=np.float32)
    L = np.linspace(-7.04, 0.0, nu, dtype="f4")[None, :]
    S = L + start
    theta = phi + L * 8.03
    alpha = off - L * (19.3 + R * 3.36)
    flyout = loose * (0.6 + 0.4 * np.sin(L * (9.7 + R * 5.43) + off * 2.0)) ** 10
    fray = 1.0 + 0.79 * np.exp(L * 24.0)
    dx = (0.01947 * np.sin(theta) + (r + flyout) * np.sin(alpha)) * fray
    dy = (0.01947 * np.cos(theta) + (r + flyout) * np.cos(alpha)) * fray
    q = np.linspace(0.0, 2.0 * np.pi, ns, endpoint=False, dtype="f4")[None, None, :]
    DY = dy[..., None] + rad[..., None] * np.cos(q)
    DZ = dx[..., None] + rad[..., None] * np.sin(q)

    def vertices(f):
        t = (f - 560) / 24.0
        advance = -0.774 + 4.1 * interp(f, 558.0, 579.0) + 0.223 * t
        x = S + advance
        z = -0.313 * x - 0.158 * np.tanh(9.7 * x)
        slack = 1.0 - 0.878 * interp(f, 572.4, 581.88)
        y = 0.148 - 0.092 * x + 0.034 * np.sin(2.66 * t + 0.08)
        y += (
            slack
            * x
            * (0.093 * np.sin(3.53 * x - 5.619 * t + 0.17) + 0.061 * np.sin(5.986 * x - 9.644 * t))
        )
        y += 0.067 * np.sin((f - 575) * 1.34) * interp(f, 571, 575) * exp(-0.171 * max(0.0, f - 575))
        oz = 0.084 * np.sin(3.317 * x - 2.5 * t) * slack * np.clip(abs(x) - 0.135, 0.0, 1.0)
        z += oz
        dzdx = -(0.313 + 1.531 * (1.0 - np.tanh(9.7 * x) ** 2))
        a = np.sqrt(1.0 + dzdx**2)
        X = x[..., None] - (dzdx / a)[..., None] * DZ
        Y = y[..., None] + DY
        Z = z[..., None] + (1.0 / a)[..., None] * DZ
        return np.stack((X, Y, Z), axis=-1).astype("f4").reshape(-1, 3)

    p = np.arange(M * nu * ns).reshape(M, nu, ns)
    q0 = p[:, :-1, :]
    q1 = np.roll(q0, -1, 2)
    fs = np.stack((q0, q1, q1 + ns, q0 + ns), -1).reshape(-1, 4)
    m = bpy.data.meshes.new("捻線")
    v = vertices(560)
    m.vertices.add(len(v))
    m.vertices.foreach_set("co", v.ravel())
    m.loops.add(fs.size)
    m.loops.foreach_set("vertex_index", fs.astype("i4").ravel())
    m.polygons.add(len(fs))
    m.polygons.foreach_set("loop_start", np.arange(len(fs), dtype="i4") * 4)
    for a in palette:
        m.materials.append(a)
    keys = g.integers(0, len(palette), M, dtype="i4")
    m.polygons.foreach_set("material_index", np.repeat(keys, (nu - 1) * ns))
    m.polygons.foreach_set("use_smooth", np.ones(len(fs), dtype="bool"))
    m.update()
    ob = link(bpy.data.objects.new("一縷", m))
    ob.shape_key_add(name="引")
    for f in range(558, 586):
        k = ob.shape_key_add(name="穿線 %03d" % f)
        k.data.foreach_set("co", vertices(f).ravel())
        for a, b in [(-1, 0.0), (0, 1.0), (1, 0.0)]:
            k.value = b
            key(k, "value", f + a)


def set_light(m, rgb, power):
    bs(m).inputs["Emission Color"].default_value = (*rgb, 1.0)
    bs(m).inputs["Emission Strength"].default_value = power


def studio():
    sc.world.node_tree.nodes["Background"].inputs[1].default_value = 0.035
    sc.view_settings.exposure = -0.16
    sc.render.use_motion_blur = True
    sc.render.motion_blur_shutter = 0.274
    # Jade glass and out-of-focus amber lights.
    m = surface("松煙", (0.0003, 0.0021, 0.002), (0.004, 0.043, 0.036), (1.0, 1.0, 1.0), 0.82, 0.883, 0.0)
    set_light(m, (0.00037, 0.0081, 0.0085), 0.94)
    n = at(m)
    broad = noise(m, n, 0.671, 2, 0.69, 0.47)
    setting = lut(
        m,
        broad,
        [
            (0.19, (0.0004, 0.009, 0.007)),
            (0.4, (0.0015, 0.026, 0.024)),
            (0.617, (0.016, 0.086, 0.068)),
            (0.824, (0.226, 0.102, 0.026)),
        ],
    )
    plug(m, setting, bs(m).inputs["Emission Color"])
    bs(m).inputs["Emission Strength"].default_value = 0.36
    block("窗紗", (0, 0, -6.14), (22, 12, 0.22), m)
    green = mat("竹青", (0.01, 0.026, 0.024))
    set_light(green, (0.005, 0.094, 0.077), 0.33)
    orange = mat("茶", (0.127, 0.041, 0.002))
    set_light(orange, (0.693, 0.454, 0.103), 0.196)
    for j in range(8):
        r = rng(0.013, 0.053)
        ball(
            "檐燈",
            (rng(-2.71, 2.69), rng(-1.21, 1.21), rng(-2.81, -2.71)),
            r,
            orange if j == 1 else green,
            num=12,
        )
    ember = mat("金屑", (0.147, 0.043, 0.002))
    set_light(ember, (0.573, 0.287, 0.101), 0.118)
    for x, y, r in [
        (1.58, -0.43, 0.217),
        (-1.78, 0.88, 0.195),
        (1.681, -0.831, 0.092),
        (-1.14, 0.547, 0.061),
    ]:
        ball("金斑", (x, y, -4.34), r, ember, num=24)
    light("大明", (-1.17, 1.27, 1.33), (0, 0.33, 0), 38, (1.0, 0.698, 0.369), width=0.684, height=2.821)
    light("月", (1.53, 0.2, 1.06), (0, 0.2, 0), 26, (0.467, 0.736, 1.0), width=0.28, height=4.04)
    light("底", (-1.8, 0.571, -0.624), (0, 0.31, 0), 43, (1.0, 0.514, 0.174), width=0.073, height=3.31)
    light("頂", (-0.472, 1.67, -0.461), (0, 0.0, 0), 32, (1.0, 0.827, 0.662), width=0.153, height=1.415)
    light("右", (1.306, 0.697, -0.735), (0, 0.11, 0), 42, (1.0, 0.939, 0.768), width=0.374, height=1.932)
    light("匣", (-0.821, -1.81, 1.723), (0, 0.36, -0.1), 14, (0.773, 0.947, 1.0), width=1.2, height=0.36)
    catch = light(
        "銀絲",
        (-0.091, 0.728, 0.611),
        (0, 0.426, 0),
        1.807,
        (1.0, 0.941, 0.813),
        width=0.033,
        height=0.454,
    )
    light(
        "龍脊",
        (-0.914, -0.583, 1.831),
        (0, -0.6, -0.02),
        9.2,
        (0.391, 0.624, 0.72),
        width=0.216,
        height=2.37,
    )
    cam = point_camera()
    for f in range(558, 586):
        t = (f - 560) / 24.0
        c = interp(f, 559.0, 581.43)
        y = 0.113 + 0.041 * sin(3.0 * t)
        shoot(cam, f, (0.312 - 0.64 * c, y + 0.059, 5.29 + 1.78 * c), (0, y, 0.0), lens=69.0, stop=0.649)
        cam.rotation_euler = (
            V((0.0, 0.0, 1.0))
            .rotation_difference((cam.location - V((0.0, y, 0.0))).normalized())
            .to_euler()
        )
        key(cam, "rotation_euler", f)
        aim(catch, (0.12 - 0.33 * c, 1.16 - 2.24 * c, 0.576), (0, y, 0))
        pose(catch, f)
        catch.data.energy = (
            0.83 + 1.626 * exp(-(((f - 564.0) / 1.9) ** 2)) + 0.83 * exp(-(((f - 578.0) / 2.6) ** 2))
        )
        key(catch.data, "energy", f)


build_eye()
silk()
studio()
drop("穿針引線", 560, 583, 569)
