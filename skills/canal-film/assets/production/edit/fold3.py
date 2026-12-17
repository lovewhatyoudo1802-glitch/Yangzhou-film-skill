"""紙上花信。A single paper sculpture. Hinged leaves, then eight individually
cut and scored florets surround the grain of the paper. Camera never parks."""

import sys, math, json
from pathlib import Path
from math import *
import bpy
from mathutils import Vector, Quaternion

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import closeb, shutter

P = HERE.parent
ROOT = shutter.ROOT


def start():
    bpy.ops.wm.open_mainfile(
        filepath=str(ROOT / "volume" / "花信五箋.blend"), load_ui=False, use_scripts=False
    )
    s = bpy.context.scene
    a = bpy.context.preferences.addons["cycles"].preferences
    from cycles_device import configure

    configure(s)
    s.cycles.use_adaptive_sampling = True
    s.cycles.adaptive_threshold = 0.014
    s.cycles.use_denoising = True
    s.cycles.denoiser = "OPENIMAGEDENOISE"
    s.render.use_motion_blur = True
    s.render.motion_blur_shutter = 0.32
    s.render.resolution_percentage = 100
    s.render.image_settings.file_format = "PNG"
    s.render.image_settings.color_depth = "16"
    s.render.image_settings.color_mode = "RGB"
    s.render.image_settings.compression = 11
    s.render.use_persistent_data = True
    s.frame_set(887)
    return s


def key(o, v, n):
    o.keyframe_insert(data_path=v, frame=n)


def sm(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3.0 - 2.0 * t)


def curve(t, a, b):
    return sm((t - a) / (b - a))


def wave(t, a, b):
    t = max(0.0, min(1.0, (t - a) / (b - a)))
    return 1.0 - cos(pi * t * 0.5) ** 2.37


def main(s):
    # Return the reference rig to its joint origins. Preserve its hand-painted materials.
    t = next(z for z in s.objects if z.type == "EMPTY" and "瓊花" in z.name)
    print("flowers", t.name, [o.name for o in t.children], flush=True)
    for ob in list(s.objects):
        if ob.parent and ob.parent != t:
            ob.hide_render = True
            ob.animation_data_clear()
    t.animation_data_clear()
    t.location = (0.0, 0.0, 0.048)
    t.rotation_euler = (0.0, 0.0, 0.0)
    t.scale = (1.0,) * 3
    for ob in t.children:
        ob.animation_data_clear()
        ob.hide_render = False
        ob.hide_viewport = False
    # Individual meshes are cut at their hinges. No spring scaling.
    for ob in list(t.children):
        l = int(ob.name.split(" · ")[-1].split(".")[0])
        mat = ob.data.materials[0].name
        for mod in list(ob.modifiers):
            if mod.type == "BEVEL":
                ob.modifiers.remove(mod)
        points = [tuple(v.co) for v in ob.data.vertices]
        flower = l in (4, 5, 6) and (l == 6 or "cream" in mat)
        # Use connectivity of each perforated flower to assign a common hinge.
        mids = [
            (0.536 * sin(pi * (i + 0.5) / 4), 0.06 + 0.536 * cos(pi * (i + 0.5) / 4)) for i in range(8)
        ]
        segments = []
        if flower:
            for x, y, z in points:
                segments.append(
                    min(
                        range(8) if l == 6 else range(l % 2, 8, 2),
                        key=lambda i: (mids[i][0] - x) ** 2 + (mids[i][1] - y) ** 2,
                    )
                )
        ob.shape_key_add(name="紙樣", from_mix=False)
        print("layer", l, mat, len(points), flush=True)

        # The first fold along the central gutter relaxes before the second ring opens.
        def sculpts(a):
            g = ob.shape_key_add(name="折起 %02d" % a, from_mix=False)
            for i, (x, y, z) in enumerate(points):
                u = x
                v = y - 0.06
                if a == 0:
                    r = abs(x)
                    theta = 0.614 + 0.021 * l
                    r = max(0.0, r - 0.396)
                    z += r * sin(theta)
                    u = x + copysign(1.0, x) * r * (cos(theta) - 1.0)
                if a == 1 and l > 2 and not flower:
                    r = hypot(u, v)
                    theta = 0.081 if l == 3 else 0.061
                    x0 = max(0.0, r - (0.333 if l == 3 else 0.011))
                    z += x0 * sin(theta)
                    u += u * x0 / max(0.01, r) * (cos(theta) - 1.0)
                    v += v * x0 / max(0.01, r) * (cos(theta) - 1.0)
                if a >= 2 and flower:
                    j = segments[i]
                    if j % 4 != a - 2:
                        continue
                    cx, cy = mids[j]
                    cy -= 0.06
                    # Pivot through the base of a floret. It almost closes over the calyx.
                    nx = cx / 0.536
                    ny = cy / 0.536
                    x0 = u * nx + v * ny - 0.253
                    theta = 0.651
                    dis = x0 * (cos(theta) - 1.0)
                    z += x0 * sin(theta) + 0.040 * ((u * ny - v * nx) / 0.24) ** 2
                    u += dis * nx
                    v += dis * ny
                g.data[i].co = (u, v + 0.06, z)
            return g

        if l < 3:
            g = sculpts(0)
            for n in range(698, 719):
                g.value = 1.0 - wave(n, 697 + 0.28 * l, 706 + 0.95 * l)
                key(g, "value", n)
        elif flower:
            for a in range(4):
                g = sculpts(a + 2)
                for n in range(697, 732):
                    g.value = 1.0 - wave(
                        n, [702.0, 706.0, 710.0, 714.0][a], [715.0, 719.0, 724.0, 729.0][a]
                    )
                    key(g, "value", n)
        else:
            g = sculpts(1)
            for n in range(697, 728):
                g.value = 1.0 - wave(n, 699 if l == 3 else 706, 714 if l == 3 else 721)
                key(g, "value", n)
    cam = s.camera
    cam.animation_data_clear()
    cam.data.animation_data_clear()
    cam.data.dof.focus_object = None
    for f in range(697, 734):
        u = (f - 700) / 31.0
        # A track from the blade edge to an overhead view. A short rush into the calyx at the cut.
        a = curve(f, 696.0, 731.0)
        b = 0.0
        dist = 3.22 + 3.52 * a + 1.65 * u
        til = 0.82 * (1.0 - a) + 0.078 - 0.057 * u
        v = Vector((0.0, 0.042, 0.138 + 0.115 * (1 - a)))
        z = Vector((0.04 * cos(u * pi) - 0.04, -sin(til), cos(til))).normalized()
        cam.location = v + dist * z
        cam.rotation_euler = (
            Vector((0, 0, 1)).rotation_difference(z)
            @ Quaternion((0, 0, 1), 0.319 * (1.0 - a) - 0.043 * u)
        ).to_euler()
        cam.data.dof.aperture_fstop = 4.64 + 0.7 * a
        cam.data.dof.focus_distance = dist - 0.03
        cam.data.lens = 82.31
        for k in ["location", "rotation_euler"]:
            key(cam, k, f)
        for k in ["focus_distance", "aperture_fstop"]:
            key(cam.data.dof, k, f)
        lamp = s.objects["斜照"]
        lamp.location.x = -2.875 + 1.39 * u
        key(lamp, "location", f)
        lamp.data.energy = 336.0 + 44 * sin(pi * u)
        key(lamp.data, "energy", f)
    return t


def shoot(s, seq, d, w, samples):
    s.frame_start = 700
    s.frame_end = 731
    s.render.resolution_x = w
    s.render.resolution_y = w * 9 // 16
    s.cycles.samples = samples
    s.cycles.adaptive_min_samples = min(samples, 18)
    base = P / d
    base.mkdir(exist_ok=True)
    for f in seq:
        target = base / ("%04d.png" % f)
        if target.is_file():
            continue
        s.frame_set(f)
        print(f, "flower", flush=True)
        s.render.filepath = str(target)
        bpy.ops.render.render(write_still=True)
