from pathlib import Path
import sys, bpy, math
from mathutils import Vector
from math import sin, cos

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import shutter

ROOT = shutter.ROOT = HERE.parents[2]
P = HERE.parent
shutter.MODEL.update(cut=("一剪春風", 57, 0.209), paper=("花窗", 60, 0.181))
ranges = {
    "needle": (564, 582, 560, 583),
    "fan": (600, 627, 566, 592),
    "cut": (684, 700, 816, 831),
    "paper": (732, 764, 832, 863),
}


def time_at(key, f):
    a, b, m, n = ranges[key]
    return (f - a) * (n - m) / (b - a - 1) + m


def st(s, t):
    s.frame_set(int(t), subframe=t - int(t))


def short(v):
    return tuple(round(k, 4) for k in v)


def explore():
    for k, (a, b, m, n) in ranges.items():
        s = shutter.start(k)
        st(s, (m + n) * 0.5)
        cam = s.camera
        print(
            "TEST cam",
            k,
            short(cam.matrix_world.translation),
            short(cam.matrix_world.to_euler()),
            cam.data.lens,
            cam.data.dof.focus_distance,
            cam.data.dof.focus_object,
            cam.data.dof.aperture_fstop,
            flush=True,
        )
        print("TEST count", len(s.objects), flush=True)
        for x in list(o for o in s.objects if o.type in ("EMPTY", "MESH", "CURVE") and not o.hide_render)[
            :18
        ]:
            print("TEST", x.name, short(x.matrix_world.translation), short(x.dimensions), flush=True)


def lens(s, cam, key, n, ver):
    st(s, time_at(key, n))
    ramp = lambda u: 1 - (1 - u) ** 2.1
    if key == "needle":
        u = (n - 573) / 8
        # Follow the filament across the oval of the eye.
        x, y, z = (0.82 - 0.39 * u, 0.28 - 0.05 * u, 3.23 - 0.49 * ramp(u))
        a, b, c = (0, 0.178 - 0.048 * u, 0.032)
        focal, stop = 98.0, 2.12
        if ver == 2:
            x, y, z = (-1.23 - 0.30 * u, -0.28, 3.30 - 0.27 * u)
            a, b, c = (0, 0.164 - 0.048 * u, 0.041)
            focal, stop = 117.0, 3.38
    elif key == "fan":
        u = (n - 609) / 8
        v = s.objects["撚轉 · 團扇"].matrix_world.translation
        # Track the lower edge.  Angle reveals the wet rim then swings to the lacquer.
        if ver == 1:
            x, y, z = 3.19 - u * 0.68, -3.37 + 0.36 * u, 2.59 + 1.61 * u
            a, b, c = v.x - 0.06, v.y - 0.341 + 0.17 * u, v.z + 0.01
            focal, stop = 97.0, 4.28
        elif ver == 2:
            x, y, z = -2.96 + 1.73 * u, -3.8, 1.57 + 1.92 * u
            a, b, c = v.x - 0.05, v.y - 0.14, v.z - 0.03
            focal, stop = 83.0, 4.68
        else:
            x, y, z = 0.18 - 0.17 * u, -2.6, 4.46 - 0.88 * u
            a, b, c = v.x - 0.02, v.y - 0.15, v.z - 0.02
            focal, stop = 99.0 + 5.0 * u, 5.83
    elif key == "cut":
        u = (n - 692) / 7
        v = s.objects["紙剪"].matrix_world.translation
        a, b, c = (0, v.y + 0.338 + 0.082 * u, 0.012)
        x, y, z = (-0.97 + 0.22 * u, -0.39, 3.39 - 0.38 * ramp(u))
        focal, stop = 94.0, 2.95
        if ver == 2:
            x, y, z = (0.71 - 0.15 * u, 0.18, 2.42 - 0.16 * ramp(u))
            focal, stop = 102.0, 4.25
    elif key == "paper":
        u = (n - 732) / 7
        x, y, z = (1.84 - 1.15 * u, -3.41, 1.54 + 1.26 * u)
        a, b, c = (0, 0.008 + 0.07 * u, 0.247)
        focal, stop = 75.0, 2.48
        if ver == 2:
            u = (n - 740) / 7
            x, y, z = (-1.38 + 0.62 * u, -2.52, 2.55 + 0.79 * u)
            a, b, c = (0, 0.10 + 0.08 * u, 0.137)
            focal, stop = 69.0, 2.24
        if ver == 3:
            u = (n - 732) / 7
            x, y, z = (-0.49 + 0.29 * u, -0.86, 3.67 + 0.92 * u)
            a, b, c = (0, 0.13, 0.23)
            focal, stop = 88.0, 2.68
    start = Vector((x, y, z))
    end = Vector((a, b, c))
    cam.location = start
    cam.rotation_euler = Vector((0, 0, 1)).rotation_difference((start - end).normalized()).to_euler()
    cam.data.dof.focus_object = None
    cam.data.dof.focus_distance = (end - start).length
    cam.data.dof.aperture_fstop = stop
    cam.data.lens = focal


def shoot(k, seq, spec="look", w=768, ns=13):
    s = shutter.start(k)
    cam = s.camera.copy()
    cam.data = s.camera.data.copy()
    cam.animation_data_clear()
    cam.data.animation_data_clear()
    s.collection.objects.link(cam)
    s.camera = cam
    s.render.resolution_x = w
    s.render.resolution_y = w * 9 // 16
    s.cycles.samples = ns
    s.cycles.adaptive_min_samples = min(ns, 18)
    s.cycles.adaptive_threshold = 0.015
    s.render.use_persistent_data = True
    if k == "needle":
        s.render.motion_blur_shutter = 0.159
    s.render.image_settings.color_mode = "RGB"
    dest = P / spec
    dest.mkdir(exist_ok=True)
    for v, arr in seq.items():
        for n in arr:
            path = dest / (("%02d_" % v if spec != "lenses" else "") + "%04d.png" % n)
            if path.is_file():
                continue
            lens(s, cam, k, n, v)
            s.render.filepath = str(path)
            print("LENS", k, n, v, flush=True)
            bpy.ops.render.render(write_still=True)


def probe():
    shoot("needle", {1: [573, 577, 581], 2: [573, 577, 581]})
    shoot("cut", {1: [692, 695, 699], 2: [692, 695, 699]})
    shoot("paper", {1: [732, 736, 739], 2: [740, 743, 747], 3: [732, 736, 739]})
    shoot("fan", {1: [609, 613, 617], 2: [609, 613, 617], 3: [609, 613, 617]})


def perform():
    shoot("needle", {2: range(573, 582)}, "lenses", 2368, 71)
    shoot("cut", {1: range(692, 700)}, "lenses", 2304, 64)
    shoot("paper", {3: range(732, 740), 2: range(740, 748)}, "lenses", 2400, 61)
    shoot("fan", {3: range(609, 618)}, "lenses", 2400, 84)
