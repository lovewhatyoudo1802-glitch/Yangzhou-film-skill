"""花間一燈. An independent 12 frame Cycles pickup at the lanterns on the avenue."""

import bpy, math, random, sys, os
from mathutils import Vector, Euler, Matrix
from math import sin, cos, radians, pi, atan2, sqrt
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
P = HERE.parent
sys.path.insert(0, str(HERE))


def setup():
    global s
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.render.engine = "CYCLES"
    a = bpy.context.preferences.addons["cycles"].preferences
    a.compute_device_type = "OPTIX"
    a.get_devices()
    for d in a.devices:
        d.use = d.type == "OPTIX"
    assert any(d.use for d in a.devices)
    s.frame_start = 648
    s.frame_end = 659
    s.render.fps = 25
    s.cycles.device = "GPU"
    s.cycles.use_adaptive_sampling = True
    s.cycles.adaptive_threshold = 0.015
    s.cycles.max_bounces = 4
    s.cycles.diffuse_bounces = 2
    s.cycles.glossy_bounces = 3
    s.cycles.use_denoising = True
    s.cycles.denoiser = "OPENIMAGEDENOISE"
    s.render.use_motion_blur = True
    s.render.motion_blur_shutter = 0.35
    s.render.resolution_percentage = 100
    s.render.image_settings.file_format = "PNG"
    s.render.image_settings.color_mode = "RGB"
    s.render.image_settings.color_depth = "16"
    s.render.image_settings.compression = 10
    s.render.use_persistent_data = True
    s.view_settings.look = "AgX - Medium High Contrast"
    s.view_settings.exposure = -0.63
    s.world = bpy.data.worlds.new("暮春")
    s.world.use_nodes = True
    bg = s.world.node_tree.nodes.get("Background")
    bg.inputs[0].default_value = (0.194, 0.232, 0.383, 1.0)
    bg.inputs[1].default_value = 0.39


def link(name, data=None, parent=None):
    x = bpy.data.objects.new(name, data)
    s.collection.objects.link(x)
    if parent is not None:
        x.parent = parent
    return x


def new(name):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    tree = m.node_tree
    nodes = tree.nodes

    def op(t, settings={}, **props):
        node = nodes.new("ShaderNode" + t)
        for k, v in props.items():
            setattr(node, k, v)
        for k, v in settings.items():
            if isinstance(v, bpy.types.NodeSocket):
                tree.links.new(v, node.inputs[k])
            else:
                node.inputs[k].default_value = v
        return node

    def ln(a, b):
        tree.links.new(a, b)

    return m, nodes.get("Principled BSDF"), op, ln


def patina(name, dark, light, scale, met, rough, g):
    m, p, op, L = new(name)
    pos = op("TexCoord").outputs["Object"]
    tex = op("TexNoise", {"Vector": pos, "Scale": scale, "Detail": 4.4, "Roughness": 0.708}).outputs[
        "Fac"
    ]
    color = op("ValToRGB", {0: tex})
    e = color.color_ramp.elements
    e[0].position = 0.28
    e[0].color = (*dark, 1.0)
    e[1].position = 0.749
    e[1].color = (*light, 1.0)
    L(color.outputs[0], p.inputs["Base Color"])
    p.inputs["Metallic"].default_value = met
    p.inputs["Roughness"].default_value = rough
    L(op("Bump", {"Strength": g, "Distance": 0.0018, "Height": tex}).outputs[0], p.inputs["Normal"])
    return m


def lighting(name, c, force, low=0.83):
    m, p, op, L = new(name)
    p.inputs["Base Color"].default_value = (*[v * low for v in c], 1.0)
    p.inputs["Emission Color"].default_value = (*c, 1.0)
    p.inputs["Emission Strength"].default_value = force
    return m


def panel(side):
    global dimmers
    m, p, op, L = new("絹地")
    pos = op("TexCoord").outputs["Object"]

    def mul(x, y):
        return op("Math", {0: x, 1: y}, operation="MULTIPLY").outputs[0]

    def add(x, y):
        return op("Math", {0: x, 1: y}, operation="ADD").outputs[0]

    p.inputs["Base Color"].default_value = (0.479, 0.248, 0.066, 1.0)
    p.inputs["Roughness"].default_value = 0.384
    p.inputs["Coat Weight"].default_value = 0.15
    p.inputs["Coat Roughness"].default_value = 0.288
    cloud = op("TexNoise", {"Vector": pos, "Scale": 5.1, "Detail": 5.1, "Roughness": 0.66}).outputs[0]
    grain = op("TexNoise", {"Vector": pos, "Scale": 146.82, "Detail": 2.7, "Roughness": 0.63}).outputs[0]
    x, y, z = op("SeparateXYZ", {0: pos}).outputs

    def line(x, d):
        return op("Math", {0: add(mul(x, d), mul(grain, 2.5))}, operation="SINE").outputs[0]

    woven = add(mul(line(x, 1199.0), 0.073), mul(line(z, 1280.0), 0.071))
    tex = add(add(mul(grain, 0.462), mul(cloud, 0.696)), woven)
    L(op("Bump", {"Strength": 0.115, "Distance": 0.00093, "Height": tex}).outputs[0], p.inputs["Normal"])
    # A warm wick gives a falloff across the silk instead of a uniformly bright box.
    len2 = add(mul(x, x), mul(z, z))
    fall = op("Math", {0: 0.45, 1: add(len2, 0.233)}, operation="DIVIDE").outputs[0]
    tones = op("ValToRGB", {0: add(mul(tex, 0.51), mul(fall, 0.305))})
    e = tones.color_ramp.elements
    e[0].position = 0.31
    e[0].color = (0.462, 0.1, 0.012, 1.0)
    e[1].position = 0.885
    e[1].color = (1.0, 0.527, 0.126, 1.0)
    e.new(0.61).color = (0.914, 0.282, 0.038, 1.0)
    # Carry the two painted designs into the close-up in the next shot, using one source.
    im = op(
        "TexImage",
        image=bpy.data.images.load(str(ROOT.parent / "一線/plates/lamp.png"), check_existing=True),
    )
    im.extension = "EXTEND"
    q = op(
        "CombineXYZ",
        {0: add(mul(x, 0.466), (0.237 if side == 0 else 0.756)), 1: add(mul(z, 0.675), 0.476)},
    )
    L(q.outputs[0], im.inputs[0])
    shade = op("MixRGB", {0: 0.53, 1: tones.outputs[0], 2: im.outputs["Color"]}, blend_type="MULTIPLY")
    glaze = op(
        "MixRGB", {0: 0.66, 1: (0.466, 0.246, 0.068, 1.0), 2: im.outputs["Color"]}, blend_type="MULTIPLY"
    )
    L(glaze.outputs[0], p.inputs["Base Color"])
    L(shade.outputs[0], p.inputs["Emission Color"])
    dimmer = op("Value")
    dimmers.append(dimmer)
    L(mul(dimmer.outputs[0], mul(add(tex, 0.381), fall)), p.inputs["Emission Strength"])
    return m


def bevel(o, w=0.005, seg=3):
    if w > 0:
        a = o.modifiers.new("鑲邊", "BEVEL")
        a.width = w
        a.segments = seg
        a.harden_normals = True
        o.modifiers.new("校正", "WEIGHTED_NORMAL")


def geom(name, v, faces, m, root=None):
    a = bpy.data.meshes.new(name)
    a.from_pydata(v, [], faces)
    a.update()
    if m:
        a.materials.append(m)
    return link(name, a, root)


def block(root, x, y, z, w, d, h, m, b=0.003, angle=0):
    pts = [
        (i * w / 2, j * d / 2, k * h / 2)
        for k in (-1, 1)
        for i, j in [(-1, -1), (1, -1), (1, 1), (-1, 1)]
    ]
    f = [(3, 2, 1, 0), (4, 5, 6, 7)] + [(j, (j + 1) % 4, (j + 1) % 4 + 4, j + 4) for j in range(4)]
    o = geom("卯", pts, f, m, root)
    o.location = (x, y, z)
    o.rotation_euler[1] = angle
    bevel(o, b)
    return o


def cage(root, name, section, m, segments=4, offset=pi / 4, radius=0.002):
    pts = [
        (r * cos(offset + j * 2 * pi / segments), r * sin(offset + j * 2 * pi / segments), z)
        for z, r in section
        for j in range(segments)
    ]
    f = []
    for i in range(len(section) - 1):
        for j in range(segments):
            n = i * segments + j
            w = i * segments + (j + 1) % segments
            f.append((n, w, w + segments, n + segments))
    o = geom(name, pts, f, m, root)
    bevel(o, radius)
    return o


def arch(p, line, d, y, m, b=0.0015):
    for (x1, z1), (x2, z2) in zip(line, line[1:]):
        l = math.hypot(x1 - x2, z1 - z2)
        block(p, (x1 + x2) / 2, y, (z1 + z2) / 2, d, d, l + 0.36 * d, m, b, atan2(x2 - x1, z2 - z1))


def polo(p, x, y, z, size, m):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=size)
    q = bpy.context.object
    q.parent = p
    q.location = (x, y, z)
    q.data.materials.append(m)
    return q


def area(name, xyz, color, power, size, height, look=(0, 0, 0)):
    a = bpy.data.lights.new(name, "AREA")
    a.energy = power
    a.color = color
    a.shape = "RECTANGLE"
    a.size = size
    a.size_y = height
    obj = link(name, a)
    obj.location = xyz
    obj.rotation_euler = (Vector(look) - obj.location).to_track_quat("-Z", "Y").to_euler()
    return obj


def build():
    global root
    iron = patina("鎏黑", (0.011, 0.009, 0.008), (0.101, 0.071, 0.046), 21.0, 0.715, 0.318, 0.196)
    gold = patina("銅綠", (0.095, 0.063, 0.026), (0.441, 0.228, 0.069), 42.0, 0.865, 0.326, 0.17)
    wood = patina("烏木", (0.018, 0.0065, 0.003), (0.118, 0.046, 0.011), 10.0, 0.214, 0.342, 0.195)
    global dimmers
    dimmers = []
    screen = [panel(0), panel(1)]
    root = link("一燈")
    a = sqrt(2.0)

    # Flared hip roof and a narrow twin brass roll.
    def ring(name, m, profile, sides=4):
        return cage(root, name, [(z, a * x) for z, x in profile], m, sides)

    ring(
        "伏簷",
        iron,
        [
            (0.555, 0.0),
            (0.555, 0.526),
            (0.571, 0.588),
            (0.592, 0.598),
            (0.606, 0.562),
            (0.663, 0.343),
            (0.729, 0.175),
            (0.762, 0.106),
            (0.762, 0),
        ],
    )
    ring("簷邊", gold, [(0.562, 0.574), (0.574, 0.607), (0.59, 0.608), (0.591, 0.599)])
    ring(
        "瓦脊",
        iron,
        [
            (0.733, 0.107),
            (0.775, 0.093),
            (0.795, 0.074),
            (0.827, 0.071),
            (0.859, 0.101),
            (0.876, 0.103),
            (0.906, 0.047),
            (1.95, 0.044),
        ],
        32,
    )
    ring("束", gold, [(0.803, 0.078), (0.813, 0.084), (0.828, 0.078)], 32)
    ring(
        "座",
        iron,
        [
            (-0.682, 0.001),
            (-0.673, 0.157),
            (-0.613, 0.428),
            (-0.589, 0.481),
            (-0.536, 0.483),
            (-0.535, 0),
        ],
    )
    ring("雲邊", gold, [(-0.596, 0.484), (-0.588, 0.49), (-0.581, 0.486)])
    ring("座", iron, [(0.532, 0), (0.532, 0.485), (0.555, 0.523), (0.566, 0.523)])
    ring("座", gold, [(0.536, 0.486), (0.545, 0.496), (0.552, 0.477)])
    for j in range(4):
        leaf = link("絹面", parent=root)
        leaf.rotation_euler.z = (0.25 + 0.5 * j) * pi
        block(leaf, 0.0, -0.411, 0.0, 0.871, 0.012, 1.094, screen[1 - j % 2], 0.0009)
        block(leaf, -0.426, -0.427, 0.0, 0.061, 0.069, 1.076, iron, 0.008)
        block(leaf, -0.423, -0.458, 0.0, 0.012, 0.011, 1.027, gold, 0.003)
        for sign in (-1.0, 1.0):
            u = sign
            block(leaf, 0.0, -0.435, 0.515 * u, 0.902, 0.053, 0.041, wood, 0.0031)
            block(leaf, 0.0, -0.441, 0.487 * u, 0.888, 0.026, 0.014, gold, 0.0017)
            block(leaf, 0.0, -0.431, 0.426 * u, 0.881, 0.021, 0.024, iron, 0.0015)
            block(leaf, 0.427, -0.436, 0.477 * u, 0.078, 0.082, 0.142, iron, 0.004)
            block(leaf, 0.427, -0.473, 0.470 * u, 0.076, 0.015, 0.053, gold, 0.003)
            polo(leaf, 0.426, -0.481, 0.47 * u, 0.011, iron)
            for side in (-1, 1):
                arch(
                    leaf,
                    [(side * 0.394, 0.316 * u), (side * 0.291, 0.316 * u), (side * 0.291, 0.425 * u)],
                    0.021,
                    -0.43,
                    iron,
                )
                arch(
                    leaf,
                    [(side * 0.125, 0.423 * u), (side * 0.125, 0.367 * u), (side * 0.0, 0.289 * u)],
                    0.022,
                    -0.434,
                    iron,
                )
        # Straight central mullion on the corner, slender divided lights on either side.
        loop = [
            (0.0, 0.291),
            (0.212, 0.144),
            (0.212, -0.148),
            (0.0, -0.294),
            (-0.212, -0.148),
            (-0.212, 0.144),
            (0.0, 0.291),
        ]
        arch(leaf, loop, 0.018, -0.438, iron, 0.002)
        for sign in (-1, 1):
            for y in (-1, 1):
                arch(
                    leaf,
                    [(0.211 * sign, 0.145 * y), (0.299 * sign, 0.062 * y), (0.408 * sign, 0.062 * y)],
                    0.017,
                    -0.438,
                    iron,
                )
        for x, z in loop[:-1]:
            polo(leaf, x, -0.45, z, 0.0129, gold)
    area("落照", (-2.14, 0.573, 1.26), (1.0, 0.563, 0.239), 255.0, 1.34, 2.68)
    area("花影", (1.21, -1.43, 2.71), (0.94, 0.89, 1.0), 66.0, 2.21, 2.81)
    area("天光", (-1.75, -3.45, 0.96), (0.414, 0.62, 1.0), 48.0, 1.4, 3.49)
    area("銅邊", (3.522, -0.93, 0.71), (1.0, 0.591, 0.276), 191.0, 0.4, 2.93)
    area("回光", (-0.032, -2.77, -1.52), (1.0, 0.516, 0.151), 40.0, 2.1, 1.941)


def street():
    m, p, op, L = new("春林")
    im = op("TexImage", image=bpy.data.images.load(str(ROOT.parent / "一線/plates/cherry.png")))
    im.extension = "EXTEND"
    mar = op("TexCoord")
    # A real garden, optically out of focus.
    uv = op(
        "Mapping",
        {"Vector": mar.outputs["UV"], "Location": (0.019, 0.271, 0), "Scale": (0.201, 0.401, 1.0)},
    )
    L(uv.outputs[0], im.inputs[0])
    L(im.outputs["Color"], p.inputs["Emission Color"])
    p.inputs["Emission Strength"].default_value = 0.367
    p.inputs["Base Color"].default_value = (0.016, 0.037, 0.032, 1.0)
    bpy.ops.mesh.primitive_plane_add(size=2, location=(0, 11.15, 1.65))
    ground = bpy.context.object
    ground.rotation_euler.x = pi / 2
    ground.scale = (8.71, 6.96, 1.0)
    ground.data.materials.append(m)
    g = random.Random(2864)
    light = [
        lighting("日", (0.99, 0.588, 0.216), 3.68),
        lighting("金", (0.99, 0.304, 0.094), 3.42),
        lighting("霞", (0.824, 0.477, 0.364), 1.05),
    ]
    for j in range(19):
        t = g.uniform(0.029, 0.059)
        polo(
            None,
            g.choice([-1.0, 1.0]) * g.uniform(0.81, 3.14),
            g.uniform(1.64, 3.212),
            g.uniform(-0.744, 2.121),
            t,
            g.choices(light, [0.21, 0.473, 0.317])[0],
        )


def shooting():
    global cam
    data = bpy.data.cameras.new("近景")
    cam = s.camera = link("燈下", data)
    cam.data.dof.use_dof = True
    cam.data.dof.aperture_blades = 9
    cam.data.dof.aperture_ratio = 1.134
    cam.data.lens = 76.0
    for f in range(647, 661):
        u = (f - 648) / 11
        root.rotation_euler.z = 0.127 * (1.0 - u) ** 2 - 0.007 * u
        root.keyframe_insert(data_path="rotation_euler", frame=f)
        t = 0.57 * u + 0.43 * u**2
        xyz = (-0.132 * (1.0 - u), -7.82 + 4.97 * t, -0.93 + 0.775 * u)
        target = Vector((0.0, -0.57, 0.043 - 0.041 * u))
        cam.location = xyz
        cam.rotation_euler = (target - Vector(xyz)).to_track_quat("-Z", "Y").to_euler()
        cam.data.dof.focus_distance = (target - Vector(xyz)).length + 0.143 - 0.118 * t
        cam.data.dof.aperture_fstop = 0.571 + 0.82 * t
        cam.keyframe_insert(data_path="location", frame=f)
        cam.keyframe_insert(data_path="rotation_euler", frame=f)
        cam.data.dof.keyframe_insert(data_path="focus_distance", frame=f)
        cam.data.dof.keyframe_insert(data_path="aperture_fstop", frame=f)
        for dimmer in dimmers:
            dimmer.outputs[0].default_value = 0.061 + 1.433 * (1.0 - math.exp(-4.19 * (u + 0.028)))
            dimmer.outputs[0].keyframe_insert(data_path="default_value", frame=f)


def main():
    setup()
    build()
    street()
    shooting()
    test = "main" not in sys.argv
    w, ns = (896, 17) if test else (2304, 68)
    s.cycles.adaptive_min_samples = min(18, ns)
    s.cycles.samples = ns
    s.render.resolution_x = w
    s.render.resolution_y = w * 9 // 16
    d = P / ("lantern_test" if test else "lantern")
    d.mkdir(parents=True, exist_ok=True)
    for f in [648, 651, 654, 657, 659] if test else range(648, 660):
        s.frame_set(f)
        s.render.filepath = str(d / ("%04d.png" % f))
        bpy.ops.render.render(write_still=True)
