from pathlib import Path
import sys, math
from mathutils import Vector, Quaternion

sys.path.insert(0, str(Path(__file__).resolve().parent))
import closeb as old, shutter
from closeb import st, short, shoot


def orig(s, k, cam):
    return next(o for o in s.objects if o.type == "CAMERA" and o != cam)


def find():
    for k, (a, b, m, n) in old.ranges.items():
        if k == "needle":
            continue
        s = shutter.start(k)
        for i in list(range(a, b, 5)) + [b - 1]:
            st(s, old.time_at(k, i))
            cam = s.camera
            print(
                "POS",
                k,
                i,
                short(cam.matrix_world.translation),
                short(cam.matrix_world.to_euler()),
                round(cam.data.lens, 4),
                round(cam.data.dof.focus_distance, 4),
                cam.data.dof.focus_object,
                round(cam.data.dof.aperture_fstop, 4),
                cam.constraints[:],
                flush=True,
            )
            if k != "paper":
                v = s.objects["撚轉 · 團扇" if k == "fan" else "紙剪"]
                print(
                    "OBJ",
                    v.name,
                    short(v.matrix_world.translation),
                    short(v.matrix_world.to_euler()),
                    flush=True,
                )
        if k == "paper":
            for ob in s.objects:
                if ob.type in ("EMPTY", "MESH", "CURVE") and not ob.hide_render:
                    print("FORM", ob.name, short(ob.matrix_world.translation), short(ob.dimensions))


if "find" in sys.argv:
    find()


def smooth(x):
    a = max(0.0, min(1.0, x))
    return a * a * (3 - 2 * a)


def lens(s, cam, k, n, v):
    t = old.time_at(k, n)
    if k == "paper":
        a = (n - 732) / 31
        t = 832 + 31 * (0.52 * a + 0.48 * a * a)
    st(s, t)
    before = orig(s, k, cam)
    b = before.matrix_world
    val = before.data
    rot = b.to_quaternion()
    ctr = b.translation
    dof = val.dof.focus_distance
    tar = ctr + rot @ Vector((0, 0, -dof))
    here = ctr.copy()
    target = tar.copy()
    lens = val.lens
    stop = val.dof.aperture_fstop
    ang = (0, 0, 1)
    if k == "fan":
        # The full face is still seen on the middle attack. Follow the handle up the paper, never back out.
        handle = s.objects["撚轉 · 團扇"]
        u = (n - 600) / 26.0
        p = smooth((u - 0.03) / 0.75)
        q = smooth((u - 0.42) / 0.64)
        j = max(0.0, (u - 0.54) / 0.46)
        a = handle.matrix_world.translation
        if v == 2:
            a += handle.matrix_world.to_quaternion() @ Vector((-0.198, 0.07, 0))
        else:
            a += Vector((-0.045, 0.04, 0.0))
        target = tar.lerp(a, 0.42 * p + 0.58 * q)
        here = ctr.lerp(Vector((0.03, -1.77, 3.92)), 0.24 * p + 0.70 * j**1.67)
        lens = 60.6 + 8.6 * p + 39.0 * j * j
        stop = 4.72 + 1.67 * j
    if k == "cut":
        # Follow the scissors. The last snip reveals the thread of vermilion between the blades.
        a = s.objects["紙剪"].matrix_world.translation
        u = (n - 684) / 15
        g = u**1.58
        target = tar.lerp(Vector((0, a.y + 0.398, 0.013)), smooth(u * 0.97) * 0.92)
        here = ctr.lerp(Vector((-0.62, -0.31, 2.83)), g)
        lens = 66.0 + 25.0 * g
        stop = 1.9 + 2.1 * g
    if k == "paper":
        # Start looking along the ridge, then open the view as the folds fall flat.
        u = (n - 732) / 31.0
        x = 1.0 - smooth((u + 0.05) / 0.923)
        here = ctr.lerp(Vector((-0.98, -2.29, 3.08)), x)
        target = tar.lerp(Vector((0, 0.058, 0.24)), x)
        lens = 81.5 - 7.44 * x
        stop = 1.68 + 2.25 * x
    cam.location = here
    cam.rotation_euler = Vector(ang).rotation_difference((here - target).normalized()).to_euler()
    if k == "fan":
        cam.rotation_euler.z += rot.to_euler().z * (1 - p)
    cam.data.dof.focus_object = None
    cam.data.dof.focus_distance = (target - here).length
    cam.data.dof.aperture_fstop = stop
    cam.data.lens = lens


old.lens = lens
if "probe" in sys.argv:
    shoot("fan", {1: [600, 605, 609, 614, 618, 621, 622, 624, 626]}, "pilot", 832, 16)
    shoot("cut", {1: [684, 688, 692, 695, 697, 699]}, "pilot", 832, 16)
    shoot("paper", {1: [732, 735, 738, 741, 744, 748, 752, 756, 760]}, "pilot", 832, 16)
if "main" in sys.argv:
    for k in ["fan", "cut", "paper"]:
        if k not in sys.argv:
            continue
        a, b, *_ = old.ranges[k]
        shoot(k, {1: range(a, b)}, "lenses", 2368, 83 if k == "fan" else 66)
