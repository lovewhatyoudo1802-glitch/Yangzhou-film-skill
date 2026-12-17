"""Inked pearwood. Physical relief constructed from readable strokes of the printed 州."""

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent))
import numpy as np
from studio import *


def pearwood():
    m = mat("梨木 ・ 反字", (0.031, 0.004, 0.002), 0.37, 0.07)
    v = at(m)
    grain = noise(m, vec(m, "MULTIPLY", v, (1.0, 14.0, 2.1)), 12, 5, 0.619, 0.86)
    g2 = noise(m, vec(m, "MULTIPLY", v, (1.4, 8.0, 4.0)), 67, 4, 0.512, 0.84)
    pulp = noise(m, v, 465, 3, 0.58, 0.63)
    vc = node(m, "SeparateXYZ")
    plug(m, v, vc.inputs[0])
    zp = vc.outputs[2]
    k = op(m, "DIVIDE", zp, 0.024)
    soot = lut(
        m,
        k,
        [
            (0.0, (0.012, 0.004, 0.0022)),
            (0.17, (0.079, 0.019, 0.0032)),
            (0.37, (0.112, 0.039, 0.0089)),
            (0.69, (0.172, 0.069, 0.0091)),
            (0.81, (0.064, 0.017, 0.0019)),
            (0.89, (0.012, 0.007, 0.003)),
            (0.98, (0.006, 0.004, 0.0031)),
        ],
    )
    wood = mix(m, grain, soot, (0.171, 0.114, 0.076), "MULTIPLY")
    rgb(m, mix(m, g2, wood, (0.69, 0.48, 0.19), "MULTIPLY"))
    rough = lut(
        m, k, [(0.0, (0.533,) * 3), (0.68, (0.51,) * 3), (0.81, (0.26,) * 3), (0.98, (0.173,) * 3)]
    )
    plug(m, op(m, "ADD", rough, op(m, "MULTIPLY", 0.142, grain)), bs(m).inputs["Roughness"])
    a = bump(m, grain, 0.72, 0.00167)
    a = bump(m, g2, 0.36, 0.00033, a)
    a = bump(m, pulp, 0.32, 0.00017, a)
    bs(m).inputs["Coat Weight"].default_value = 0.19
    bs(m).inputs["Coat Roughness"].default_value = 0.183
    plug(m, a, bs(m).inputs["Coat Normal"])
    return m


def matrix():
    h = np.load(ROOT / "cache/geom/form.npy")
    h = h[82:1122, 98:1428]
    ny, nx = h.shape
    px = np.linspace(-0.879, 0.894, nx, dtype="f")
    py = np.linspace(-0.679, 0.707, ny, dtype="f")
    y, x = np.meshgrid(py, px, indexing="ij")
    z = (
        h * 0.024
        + np.sin(x * 188 + y * 41 + 4.7 * np.sin(x * 31 + y * 4)) * 0.000026
        + np.sin(x * 73 + y * 72.9 + 8.0 * np.sin(x * 29.0 - y * 7.51)) * 0.000024
    )
    v = np.ascontiguousarray(np.stack([x, y, z], axis=-1).astype("f"))
    i = np.arange(nx * ny, dtype="int32").reshape(ny, nx)[:-1, :-1].flatten()
    quads = np.stack([i, i + 1, i + nx + 1, i + nx], axis=-1)
    a = bpy.data.meshes.new("梨木")
    a.vertices.add(nx * ny)
    a.vertices.foreach_set("co", v.ravel())
    a.loops.add(quads.size)
    a.loops.foreach_set("vertex_index", quads.ravel())
    a.polygons.add(len(quads))
    a.polygons.foreach_set("loop_start", np.arange(0, quads.size, 4, dtype="i"))
    a.polygons.foreach_set("use_smooth", np.full(len(quads), True, dtype="?"))
    a.update()
    o = link(bpy.data.objects.new("刻版", a))
    a.materials.append(pearwood())


def bench():
    matrix()
    # The reversed central seal glyph is exactly the same scale in the last two and the first two exposures.
    light(
        "窗縫",
        (-1.891, 0.142, 0.767),
        (-0.044, 0, 0.0),
        156,
        (1.0, 0.637, 0.279),
        width=0.17,
        height=1.16,
    )
    light(
        "筆架側光", (1.66, 0.11, 0.496), (0, -0.24, 0), 46, (0.529, 0.79, 1.0), width=0.528, height=1.57
    )
    fill = light(
        "天光", (0.03, 1.51, 1.43), (0, 0.0, 0), 14.3, (0.71, 0.831, 1.0), width=0.312, height=1.85
    )
    light(
        "金墨",
        (-0.34, 0.74, 0.56),
        (-0.1, -0.15, 0.03),
        7.5,
        (1.0, 0.808, 0.461),
        width=0.114,
        height=0.96,
    )
    cam = point_camera()
    sc.render.use_motion_blur = True
    sc.render.motion_blur_shutter = 0.24
    sc.view_settings.exposure = 0.218
    for f in range(94, 114):
        u = (f - 96) / 16
        shift = interp(u, -0.13, 1.2)
        d = -0.012 + 0.056 * shift
        offset = 0.005
        tilt = 1.292 - 0.986 * shift
        shoot(
            cam,
            f,
            (-0.053, d - tilt, 1.67 + 1.64 * shift),
            (-0.053, d, 0.018),
            lens=81.0,
            stop=1.261 + 0.2 * u,
        )
        fill.location = (-0.314 + 0.63 * u, 1.51, 0.86 + 1.68 * u)
        key(fill, "location", f)


bench()
drop("梨木反字", 96, 111, 102, True)
