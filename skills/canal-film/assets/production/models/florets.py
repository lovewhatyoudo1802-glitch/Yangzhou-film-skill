"""Cut-paper shadow theatre at 25 fps. All five botanical folios share a camera and their central fold."""

import sys, json
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from studio import *
from functools import lru_cache

pal = {
    "pine": (0.009, 0.081, 0.071),
    "sage": (0.102, 0.253, 0.198),
    "forest": (0.027, 0.174, 0.158),
    "cream": (1.0, 0.93, 0.749),
    "gold": (0.951, 0.592, 0.126),
    "gamboge": (0.981, 0.404, 0.017),
    "coral": (0.577, 0.015, 0.006),
    "cocoa": (0.268, 0.086, 0.036),
    "umber": (0.643, 0.113, 0.016),
    "blush": (0.973, 0.211, 0.107),
    "rose": (0.889, 0.047, 0.019),
    "wine": (0.411, 0.008, 0.006),
    "page": (0.859, 0.586, 0.346),
}


@lru_cache(None)
def paper(k):
    ink = pal[k]
    gold = k == "gold"
    warm = k in ["coral", "wine", "gamboge", "rose", "umber"]
    m = mat(k, ink, 0.521 if gold else 0.773, 0.352 if gold else 0.025, 0.231)
    q = at(m)
    fine = noise(m, q, 447, 3, 0.67, 0.145)
    fib = noise(m, vec(m, "MULTIPLY", q, (0.431, 3.362, 0.716)), 121, 3, 0.648, 0.43)
    p = noise(m, q, 6.1, 5, 0.687, 0.222)
    rag = noise(m, q, 68.8, 4, 0.703, 0.21)
    val = mix(m, p, tuple(v * 0.641 for v in ink), tuple(v * 1.091 for v in ink))
    val = mix(m, 0.174, val, fine, "MULTIPLY")
    val = mix(m, 0.211, val, fib, "MULTIPLY")
    if k != "page":
        cast = lut(m, p, [(0.316, (0.089,) * 3), (0.697, (0.684,) * 3)])
        wash = (
            (0.58, 0.16, 0.021)
            if k in ["gamboge", "gold"]
            else (0.59, 0.018, 0.0)
            if warm
            else (0.02, 0.226, 0.209)
        )
        if k in ["cream", "blush"]:
            wash = (1.0, 0.736, 0.421)
        val = mix(m, 0.445, mix(m, cast, val, wash, "MULTIPLY"), val)
        speck = lut(m, rag, [(0.696, (0.0, 0.0, 0.0)), (0.77, (0.689, 0.651, 0.585))])
        val = mix(m, speck, val, (0.972, 0.53, 0.21))
    if k == "page":
        val = mix(m, 0.192, val, rag, "MULTIPLY")
    rgb(m, val)
    dy = bump(m, rag, 0.18, 0.00068)
    dx = bump(m, fib, 0.173, 0.00044, dy)
    bump(m, fine, 0.254, 0.00056, dx)
    bs(m).inputs["Sheen Weight"].default_value = 0.033 if warm else 0.017
    return m


def construct(k):
    s = KEY[k]
    rig = parent("摺紙 · " + s.label)
    pg = json.loads((ROOT / "sources" / "cuts" / (k + ".json")).read_text("utf8"))
    for layer, name, vs, faces in pg:
        vtx = []
        for x, y in vs:
            x *= 0.002
            y *= 0.002
            z = 0.024 + layer * 0.014
            # A faint vertical crease under the blade, and gentle undulations in the sheet.
            z += (
                0.0106 * abs(sin((x + 0.005) * 4.9))
                + 0.0038 * sin(y * 4.26 + x * 2.63)
                + 0.0018 * sin(x * 11.0 + y * 3.41)
            )
            z -= 0.0117 * exp(-((x / 0.021) ** 2))
            vtx.append((x, y, z))
        ob = shape(s.label + " · %02d" % layer, vtx, faces, paper(name), rig)
        solid = ob.modifiers.new("紙厚", "SOLIDIFY")
        solid.thickness = 0.00332
        solid.offset = -0.88
        bev = ob.modifiers.new("斷面", "BEVEL")
        bev.width = 0.000497
        bev.segments = 2
        bev.limit_method = "ANGLE"
        bev.angle_limit = 0.69
        for t in [s.start - 1, s.start, s.end - 1, s.end]:
            ob.hide_render = ob.hide_viewport = t < s.start or t >= s.end
            key(ob, "hide_render", t)
            key(ob, "hide_viewport", t)
    for f in range(s.start - 1, s.end + 1):
        t = (f - s.start + 0.5) / s.n
        rig.rotation_euler = (0.0048 - 0.0094 * t, 0.00862 - 0.0173 * t, 0.0149 - 0.029 * t)
        rig.location = (0, 0.012 - 0.024 * t, 0.035)
        base = {"willow": 1.13, "ginkgo": 0.969, "lotus": 0.977, "qiong": 0.989, "peony": 1.003}[k]
        sca = base * (0.948 + 0.093 * t)
        rig.scale = (sca, sca, 1.0)
        key(rig, "scale", f)
        pose(rig, f)


def stage():
    bg.inputs[1].default_value = 0.247
    sc.cycles.max_bounces = 4
    sc.view_settings.exposure = 0.023
    block("舊箋", (0, 0, -0.041), (11, 8, 0.081), paper("page"))
    a = light("斜照", (-2.2, 2.3, 3.66), (0, 0, 0), 345, (1.0, 0.811, 0.632), width=0.659, height=0.93)
    b = light("天青", (1.91, -0.64, 3.86), (0.0, 0.0, 0.08), 131, (0.647, 0.863, 1.0), width=2.1)
    c = light(
        "返照", (-2.68, -0.26, 0.206), (0.0, 0.0, 0.0), 65, (0.984, 0.53, 0.212), width=2.0, height=0.5
    )
    for j in (-1, 1):
        o = block(
            "遠窗", (j * 2.21 - 1.06, 1.625, 1.534), (1.85, 7.31, 0.01), mat("影", (0.01, 0.01, 0.01))
        )
        o.visible_camera = False
        o.rotation_euler.z = 0.297
    for k in ["willow", "ginkgo", "lotus", "qiong", "peony"]:
        construct(k)
    cam = point_camera()
    sc.render.use_motion_blur = False
    for f in (863, 872, 881, 897):
        t = (f - 864) / 32.0
        a.location.x = -2.56 + t * 0.8
        key(a, "location", f)
        shoot(
            cam,
            f,
            (0.131 * sin(t * pi), 0.073 - 0.14 * t, 8.28),
            (0.0, 0.0, 0.046),
            focus=(0, 0, 0.089 + 0.08 * t),
            lens=77.31,
            stop=5.26,
        )
        cam.rotation_euler = (-math.atan(cam.location.y / 8.234), math.atan(cam.location.x / 8.234), 0.0)
        pose(cam, f)


stage()
# Check clearance through every exposure before starting the render.
for f in range(864, 896):
    sc.frame_set(f)
    group = bpy.data.objects["摺紙 · " + frame(f).label]
    minimum = min((o.matrix_world @ v.co).z for o in group.children for v in o.data.vertices)
    if minimum < 0.008:
        raise ValueError(("paper collision", f, minimum))
    print("clearance", f, round(minimum, 6), flush=True)
drop("花信五箋", 864, 895, 889, True)
