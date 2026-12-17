"""Shared Cycles stage. One scene per sequence, global frame numbers are the editing timebase."""

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from bench import *
from exposure import *

TAU = 2 * pi
VOLUME = ROOT / "volume"
VOLUME.mkdir(exist_ok=True)
sc.render.fps = FPS
sc.render.image_settings.compression = 11
sc.render.image_settings.color_depth = "16"
sc.render.resolution_y = 2160
sc.render.resolution_x = 3840
sc.cycles.max_bounces = 5
sc.cycles.use_light_tree = True
sc.cycles.sample_clamp_indirect = 4
sc.cycles.preview_samples = 18
sc.cycles.seed = 438
sc.render.dither_intensity = 0.46
sc.render.use_motion_blur = False
sc.world.node_tree.nodes["Background"].inputs[0].default_value = (0.23, 0.36, 0.48, 1.0)
sc.world.node_tree.nodes["Background"].inputs[1].default_value = 0.051
sc.view_settings.look = "AgX - Medium High Contrast"


def lo(f):
    return int(f)


def pose(o, f):
    key(o, "location", f)
    key(o, "rotation_euler", f)


def aim(o, pos, point):
    o.location = pos
    o.rotation_euler = (V(point) - V(pos)).to_track_quat("-Z", "Y").to_euler()


def shoot(c, f, pos, target, focus=None, lens=None, stop=None):
    aim(c, pos, target)
    pose(c, f)
    if lens:
        c.data.lens = lens
        key(c.data, "lens", f)
    if stop:
        c.data.dof.aperture_fstop = stop
        key(c.data.dof, "aperture_fstop", f)
    c.data.dof.focus_distance = (V(pos) - V(focus or target)).length
    key(c.data.dof, "focus_distance", f)


def drop(name, lo, hi, masterf=None, pack=False, ratio=9 / 16):
    argv = sys.argv[sys.argv.index("--") + 1 :]
    tag = argv[0]
    width = int(argv[1])
    ns = int(argv[2])
    frames = []
    for t in argv[3:]:
        if t[0].isdigit():
            if "-" in t:
                a, b = map(int, t.split("-"))
                frames.extend(range(a, b + 1))
            else:
                frames.append(int(t))
    sc.render.resolution_x = width
    sc.render.resolution_y = int(width * ratio)
    sc.cycles.samples = ns
    sc.cycles.use_adaptive_sampling = ns >= 24
    if ns >= 24:
        sc.cycles.adaptive_threshold = 0.019 if ns >= 64 else 0.023
        sc.cycles.adaptive_min_samples = 14
    sc.frame_start = lo
    sc.frame_end = hi
    sc.frame_set(masterf or lo)
    root = ROOT / "cache" / tag
    root.mkdir(exist_ok=True, parents=True)
    sc.render.filepath = "//../cache/manual/" + name + "_"
    if "save" in argv:
        if pack:
            bpy.ops.file.pack_all()
        bpy.ops.wm.save_as_mainfile(
            filepath=str(VOLUME / (name + ".blend")), compress=True, relative_remap=True
        )
    print("ready", len(bpy.data.objects), name, ns, flush=True)
    for fr in frames:
        out = root / ("%04d.png" % fr)
        if out.exists() and tag not in ("proof", "test") and "force" not in argv:
            continue
        t = time.time()
        sc.frame_set(fr)
        sc.render.filepath = str(out)
        bpy.ops.render.render(write_still=True)
        print("complete", fr, round(time.time() - t, 2), "s", flush=True)


def surface(name, c1, c2, scaling, freq, rough, relief=0.0008, met=0.0, detail=4):
    m = mat(name, c1, rough, met)
    v = vec(m, "MULTIPLY", at(m), scaling)
    n = noise(m, v, freq, detail, 0.63, 0.49)
    rgb(m, mix(m, n, c1, c2))
    if relief:
        bump(m, n, 0.39, relief)
    return m


def image_node(m, p, colorspace="sRGB", interpolation="Cubic", ext="EXTEND"):
    im = bpy.data.images.load(str(p), check_existing=True)
    im.colorspace_settings.name = colorspace
    n = node(m, "TexImage")
    n.image = im
    n.extension = ext
    n.interpolation = interpolation
    return n


def meshgrid(name, xy, z, s1, s2, ma, par=None, smooth=True):
    v = []
    uv = []
    faces = []
    for j in range(s2 + 1):
        for i in range(s1 + 1):
            u = i / s1
            t = j / s2
            p, q = xy(u, t)
            v.append((p, q, z(p, q)))
            uv.append((u, t))
            if i and j:
                k = len(v) - 1
                faces.append((k - s1 - 2, k - s1 - 1, k, k - 1))
    return shape(name, v, faces, ma, par, smooth, uv=uv)
