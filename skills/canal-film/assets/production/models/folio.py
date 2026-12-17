"""Geometrically curled leaves. Recto and verso are distinct photographs in reading order."""

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent))
from studio import *

P = ROOT / "sources" / "pages"


def vintage(front, back=None):
    m = mat("內閣文庫 ・ " + front, (0.43, 0.32, 0.17), 0.81, 0, 0.114)

    def pick(name):
        a = image_node(m, P / (name + ".jpg"))
        return a.outputs[0]

    tex = pick(front)
    if back:
        tex = mix(m, node(m, "NewGeometry").outputs["Backfacing"], tex, pick(back))
    p = at(m)
    w = noise(m, p, 333, 4, 0.633, 0.47)
    h = noise(m, vec(m, "MULTIPLY", p, (0.272, 2.13, 1.0)), 521, 2, 0.61, 0.33)
    fibers = op(m, "ADD", op(m, "MULTIPLY", w, 0.625), op(m, "MULTIPLY", h, 0.375))
    base = bump(m, fibers, 0.28, 0.000317)
    bump(m, tex, 0.144, 0.000351, base)
    rgb(m, optex(m, tex, fibers))
    return m


def optex(m, tex, fibers):
    t = node(m, "Gamma")
    t.inputs["Gamma"].default_value = 1.122
    plug(m, tex, t.inputs[0])
    return mix(m, 0.245, t.outputs[0], fibers, "MULTIPLY")


def surface_uv(m, sign, leaf=False):
    # If the exposed right leaf is flipped over its gutter domain, replace the back's UV coordinates.
    if leaf:
        for im in [n for n in m.node_tree.nodes if n.type == "TEX_IMAGE"]:
            if im.image.name.startswith("cy09"):
                uv = node(m, "TexCoord").outputs["UV"]
                plug(
                    m,
                    vec(m, "ADD", (1.003, 0, 0), vec(m, "MULTIPLY", uv, (-1.0, 1.0, 1.0))),
                    im.inputs[0],
                )


def attach(name, sign, ma, texrect, nu=92, nv=58, leaf=False):
    v = []
    faces = []
    uv = []
    coords = []
    l, r, b, t = texrect

    def locate(u, s, time):
        x = sign * u * 1.33
        y = (s - 0.5) * 2.091
        real = (
            0.0027 * sin(s * 11.0 + u * 33.0)
            + 0.0017 * sin(s * 15.4 + u * 47.1)
            + 0.00051 * sin(u * 111 - 21 * s + 2 * sign)
            + 0.00034 * sin(114 * s + 8.55 * u)
        )
        z = 0.0011 + 0.0515 * (1 - exp(-u * 23)) + 0.027 * sin(u * 3.51) + 0.008 * sin(u * 6.9 + s) * s
        lip = (u**4) * 0.017 * sin(1.12 + s * 5.81)
        z += real * (0.49 + 0.51 * u) + lip
        y += 0.0018 * sin(u * 14.0 + s * 21) * u * u
        if leaf:
            t0 = interp(time, -0.09, 1.0)
            shift = sin(pi * t0)
            base = x
            a = pi * t0 + (1 - u) * 0.437 * shift + (0.5 - s) * shift * 0.207
            x = base * cos(a)
            z += 0.0025 + abs(base) * sin(a) + shift * 0.12 * (sin(pi * u) ** 2)
            y += 0.037 * sin(u * pi * 0.42) * shift * shift
            if a > pi - 0.06:
                z += max(0, (0.006 + 0.41 * abs(lip)) * interp(t0, 0.77, 1.0))
        return x, y, z

    for j in range(nv + 1):
        s = j / nv
        for i in range(nu + 1):
            u = i / nu if sign == 1 else 1.0 - i / nu
            v.append(locate(u, s, -0.15))
            coords.append((u, s))
            uv.append((l + u * (r - l), b + (t - b) * s))
            if i and j:
                k = len(v) - 1
                faces.append((k - nu - 2, k - nu - 1, k, k - 1))
    surface_uv(ma, sign, leaf)
    ob = shape(name, v, faces, ma, None, True, uv=uv)
    if leaf:
        ob.shape_key_add(name="平紙")
        for f in range(162, 190):
            theta = (f - 163) / 25
            k = ob.shape_key_add(name="翻葉 %02d" % f)
            k.data.foreach_set("co", [a for u, s in coords for a in locate(u, s, theta)])
            if f != 162:
                k.value = 0.0
                key(k, "value", f - 1)
            k.value = 1.0
            key(k, "value", f)
            if f < 189:
                k.value = 0.0
                key(k, "value", f + 1)
    return ob


def setbook():
    pg8 = vintage("cy08-full")
    pg9 = vintage("cy09-full")
    sheet = vintage("cy08-full", "cy09-full")
    mat1 = surface(
        "故紙", (0.058, 0.027, 0.011), (0.448, 0.272, 0.121), (0.21, 0.19, 36), 42, 0.94, 0.00014
    )
    case = surface(
        "書帙", (0.004, 0.012, 0.016), (0.017, 0.027, 0.043), (1.0, 1.0, 4.0), 81, 0.62, 0.0006
    )
    table = surface(
        "案", (0.005, 0.0018, 0.0006), (0.054, 0.011, 0.003), (0.49, 8.0, 1.0), 5, 0.34, 0.00063
    )
    # Each surviving scan shows the opened spread and its original sewing damage at the centre.
    attach("第九幅左半", -1, pg9, (0.501, 0.096, 0.093, 0.963))
    attach("第八幅右半", 1, pg8, (0.502, 0.897, 0.096, 0.962))
    attach("第八幅左半與第九幅右半", -1, sheet, (0.501, 0.097, 0.094, 0.962), 72, 29, True)
    for side in [-1, 1]:
        for j in range(8):
            block(
                "書葉邊",
                (side * 0.669 + rng(-0.0008, 0.0008), rng(-0.004, 0.004), -0.079 + j * 0.00933),
                (1.326 + rng(-0.002, 0.004), 2.087 + rng(-0.005, 0.004), 0.009),
                mat1,
                bv=0.00061,
            )
        block("布面帙", (side * 0.666, 0, -0.096), (1.349, 2.119, 0.03), case, bv=0.009)
    block("黝案", (0, 0, -0.193), (13, 9, 0.162), table)
    # Slots between old timber shutters make an axial strip of late afternoon sun.
    shade = mat("窗棖", (0.013, 0.006, 0.003), 0.89)
    for xx in [-0.7, 0.7]:
        o = block("遮光旗", (xx - 0.916, 0.77, 1.111), (0.92, 4.1, 0.024), shade)
        o.visible_camera = False
        o.rotation_euler.z = -0.038
        for fr in [157, 188, 195]:
            o.location.x = xx - 0.916 + (fr - 176) * 0.0032
            key(o, "location", fr)
    light("長窗", (-2.4, 1.25, 2.82), (0, 0, 0), 167.0, (1.0, 0.84, 0.634), width=0.281, height=2.64)
    light("透光", (0, -0.289, 1.46), (0, 0, 0.01), 6.7, (1.0, 0.861, 0.659), width=0.33, height=1.42)
    light("青光", (1.28, -0.15, 2.24), (0, 0, 0), 16.4, (0.58, 0.748, 1.0), width=2.68)
    light("案上燈", (-0.476, -2.7, 0.673), (0, 0, 0), 22, (1.0, 0.548, 0.193), width=0.44, height=0.577)
    sc.view_settings.exposure = 0.38
    sc.render.use_motion_blur = True
    sc.render.motion_blur_shutter = 0.46
    cam = point_camera()
    for f in range(157, 196):
        u = (f - 160) / 32
        dr = interp(u, -0.051, 0.79)
        dy = 0.193 - 0.261 * u
        dist = 4.78 + 0.37 * dr - 0.89 * interp(u, 0.77, 1.061)
        shoot(cam, f, (0, dy - 1.78, dist), (0, dy, 0.057), lens=66.0, stop=1.34)


setbook()
drop("禹貢翻葉", 160, 191, 168, True)
