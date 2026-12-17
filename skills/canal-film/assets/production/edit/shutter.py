"""Sample the existing keyed performances at the new cue times in Cycles.
Build in separate directories. Original .blends, camera curves and scene caches are read-only."""

import os, sys, time, math
from pathlib import Path
import bpy

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from edit import FAN_IN, original, KEY, position, rate, dailies

ROOT = HERE.parent
MODEL = {
    "qin": ("七弦", 68, 0.192),
    "block": ("梨木反字", 58, 0.153),
    "folio": ("禹貢雙欄", 66, 0.209),
    "needle": ("穿針引線", 60, 0.194),
    "fan": ("漆扇迴瀾", 56, 0.456),
}


def path(k, f):
    return (ROOT / "cache" if k == "fan" else ROOT / "cache" / "finale") / dailies(k, f)


def start(k):
    name, samples, shutter = MODEL[k]
    p = (ROOT if k in ("fan", "folio") else ROOT.parent / "一線") / "volume" / (name + ".blend")
    bpy.ops.wm.open_mainfile(filepath=str(p), load_ui=False, use_scripts=False)
    s = bpy.context.scene
    assert s.render.engine == "CYCLES"
    images = [
        im
        for im in bpy.data.images
        if im.source == "FILE"
        and im.users
        and not im.packed_file
        and not Path(bpy.path.abspath(im.filepath)).is_file()
    ]
    print(
        "load",
        k,
        name,
        "missing",
        [(im.name, im.filepath) for im in images],
        s.frame_start,
        s.frame_end,
        s.render.resolution_x,
        s.render.resolution_y,
        flush=True,
    )
    assert not images
    a = bpy.context.preferences.addons["cycles"].preferences
    from cycles_device import configure

    configure(s)
    s.cycles.samples = samples
    s.cycles.use_adaptive_sampling = True
    s.cycles.adaptive_threshold = 0.0181 if k in ("qin", "folio") else 0.021
    s.cycles.adaptive_min_samples = 14
    s.cycles.use_denoising = True
    s.cycles.denoiser = "OPENIMAGEDENOISE"
    s.render.use_motion_blur = True
    s.render.motion_blur_shutter = shutter if k == "fan" else shutter * rate(KEY[k].start)
    if k == "fan":
        s.cycles.adaptive_threshold = 0.023
    s.render.resolution_x = 3840
    s.render.resolution_y = 2160
    s.render.resolution_percentage = 100
    s.render.image_settings.file_format = "PNG"
    s.render.image_settings.color_depth = "16"
    s.render.image_settings.compression = 11
    return s


def new_take(k, s, f):
    dst = path(k, f)
    dst.parent.mkdir(exist_ok=True, parents=True)
    if dst.is_file():
        return
    cur = f if k == "fan" else original.KEY[k].take(position(f))
    if k == "folio":
        # Accelerate into the right leaf. The vertical edge passes the lens exactly on the high key.
        i = f - KEY[k].start
        frac = math.pi * i / (KEY[k].n - 1)
        cur -= 1.799 * rate(f) * math.sin(frac) ** 2
        s.render.motion_blur_shutter = (
            MODEL[k][2] * rate(f) * (1.0 - 1.799 * math.sin(2 * frac) * math.pi / (KEY[k].n - 1))
        )
    j = math.floor(cur)
    s.frame_set(j, subframe=cur - j)
    tmp = dst.with_suffix(".temp.png")
    s.render.filepath = str(tmp)
    start = time.monotonic()
    bpy.ops.render.render(write_still=True)
    tmp.replace(dst)
    print("exposed", k, f, round(cur, 4), round(time.monotonic() - start, 2), flush=True)
