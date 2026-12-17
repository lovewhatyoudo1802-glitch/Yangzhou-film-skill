"""Minimal Cycles stage for the paper canal sequence. Coordinates are in 100 mm units."""

from math import sin, cos, pi, exp, sqrt, atan2, radians
import os, sys, time, math, random
from pathlib import Path
import bpy, bmesh
from mathutils import Vector, Matrix, Quaternion, Euler

ROOT = Path(__file__).resolve().parent.parent
random.seed(3188)
rng = random.uniform
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = "CYCLES"
from cycles_device import configure

configure(sc)
sc.cycles.max_bounces = 6
sc.cycles.diffuse_bounces = 2
sc.cycles.glossy_bounces = 3
sc.cycles.transmission_bounces = 3
sc.cycles.transparent_max_bounces = 4
sc.cycles.use_denoising = True
sc.cycles.denoiser = "OPENIMAGEDENOISE"
sc.cycles.denoising_input_passes = "RGB_ALBEDO_NORMAL"
sc.cycles.use_adaptive_sampling = True
sc.cycles.adaptive_threshold = 0.024
sc.cycles.sample_clamp_indirect = 3
sc.cycles.preview_samples = 7
sc.render.film_transparent = False
sc.render.fps = 25
sc.render.resolution_percentage = 100
sc.render.image_settings.file_format = "PNG"
sc.render.image_settings.color_mode = "RGB"
sc.render.image_settings.color_depth = "8"
sc.render.image_settings.compression = 12
sc.render.use_persistent_data = True
sc.view_settings.view_transform = "AgX"
try:
    sc.view_settings.look = "AgX - Medium High Contrast"
except:
    pass
sc.view_settings.exposure = 0.15
sc.world = bpy.data.worlds.new("Sky through gauze")
sc.world.use_nodes = True
bg = sc.world.node_tree.nodes.get("Background")
bg.inputs[0].default_value = (0.49, 0.60, 0.82, 1)
bg.inputs[1].default_value = 0.265
V = Vector
X = V((1, 0, 0))
Y = V((0, 1, 0))
Z = V((0, 0, 1))


def link(ob, par=None):
    sc.collection.objects.link(ob)
    if par:
        ob.parent = par
    return ob


def parent(name, loc=(0, 0, 0), par=None):
    a = link(bpy.data.objects.new(name, None), par)
    a.location = loc
    return a


def shape(name, verts, faces, ma, par=None, smooth=False, bevel=0, uv=None, at=(0, 0, 0)):
    m = bpy.data.meshes.new(name)
    m.from_pydata(verts, [], faces)
    m.update()
    if uv is not None:
        tex = m.uv_layers.new(name="Image")
        tex.data.foreach_set("uv", [k for loop in m.loops for k in uv[loop.vertex_index]])
    if smooth:
        for p in m.polygons:
            p.use_smooth = True
    ob = link(bpy.data.objects.new(name, m), par)
    ob.location = at
    if ma:
        m.materials.append(ma)
    if bevel:
        mod = ob.modifiers.new("Worn rim", "BEVEL")
        mod.width = bevel
        mod.segments = 3
        mod.harden_normals = True
    return ob


def block(name, base, size, ma, par=None, bv=0):
    v = [
        (sign[0] * size[0] / 2, sign[1] * size[1] / 2, sign[2] * size[2] / 2)
        for sign in [
            (-1, -1, -1),
            (1, -1, -1),
            (1, 1, -1),
            (-1, 1, -1),
            (-1, -1, 1),
            (1, -1, 1),
            (1, 1, 1),
            (-1, 1, 1),
        ]
    ]
    return shape(
        name,
        v,
        [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)],
        ma,
        par,
        bevel=bv,
        at=base,
    )


def line(name, pts, r, ma, par=None, close=False, bz=False, res=2):
    cr = bpy.data.curves.new(name, "CURVE")
    cr.dimensions = "3D"
    cr.bevel_depth = r
    cr.bevel_resolution = res
    cr.resolution_u = 5
    cr.use_fill_caps = True
    spline = cr.splines.new("BEZIER" if bz else "POLY")
    if bz:
        spline.bezier_points.add(len(pts) - 1)
        for p, co in zip(spline.bezier_points, pts):
            p.co = co
            p.handle_left_type = "AUTO"
            p.handle_right_type = "AUTO"
    else:
        spline.points.add(len(pts) - 1)
        for p, co in zip(spline.points, pts):
            p.co = (*co, 1.0)
    spline.use_cyclic_u = close
    if ma:
        cr.materials.append(ma)
    return link(bpy.data.objects.new(name, cr), par)


def ball(name, c, r, ma, par=None, num=10):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=num, v_segments=8, radius=1)
    m = bpy.data.meshes.new(name)
    bm.to_mesh(m)
    bm.free()
    ob = link(bpy.data.objects.new(name, m), par)
    ob.location = c
    ob.scale = r if isinstance(r, (list, tuple)) else (r,) * 3
    m.materials.append(ma)
    for q in m.polygons:
        q.use_smooth = True
    return ob


def mat(name, rgb, rough=0.6, metal=0, spec=0.29):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes.get("Principled BSDF")
    b.inputs["Base Color"].default_value = (*rgb, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    b.inputs["Specular IOR Level"].default_value = spec
    return m


def bs(m):
    return m.node_tree.nodes.get("Principled BSDF")


def node(m, t):
    o = m.node_tree.nodes.new("ShaderNode" + t)
    return o


def plug(m, out, inp):
    if isinstance(out, bpy.types.NodeSocket):
        m.node_tree.links.new(out, inp)
    else:
        inp.default_value = out


def rgb(m, v):
    plug(m, v, bs(m).inputs["Base Color"])


def mix(m, fac, a, b, how="MIX"):
    n = node(m, "MixRGB")
    n.blend_type = how
    for i, x in enumerate([fac, a, b]):
        if isinstance(x, tuple) and len(x) == 3:
            x = (*x, 1.0)
        plug(m, x, n.inputs[i])
    return n.outputs[0]


def op(m, kind, a, b=0):
    n = node(m, "Math")
    n.operation = kind
    plug(m, a, n.inputs[0])
    plug(m, b, n.inputs[1])
    return n.outputs[0]


def vec(m, kind, a, b):
    n = node(m, "VectorMath")
    n.operation = kind
    plug(m, a, n.inputs[0])
    plug(m, b, n.inputs[1])
    return n.outputs[0]


def noise(m, v, scale, levels=3, rough=0.57, warp=0.08, color=False):
    n = node(m, "TexNoise")
    plug(m, v, n.inputs[0])
    n.inputs["Scale"].default_value = scale
    n.inputs["Detail"].default_value = levels
    n.inputs["Roughness"].default_value = rough
    n.inputs["Distortion"].default_value = warp
    return n.outputs["Color" if color else "Fac"]


def bump(m, v, strength=0.3, distance=0.0018, base=None):
    b = node(m, "Bump")
    b.inputs["Strength"].default_value = strength
    b.inputs["Distance"].default_value = distance
    plug(m, v, b.inputs["Height"])
    if base is not None:
        plug(m, base, b.inputs["Normal"])
    plug(m, b.outputs[0], bs(m).inputs["Normal"])
    return b.outputs[0]


def at(m):
    return node(m, "TexCoord").outputs["Object"]


def lut(m, v, p):
    n = node(m, "ValToRGB")
    elem = n.color_ramp.elements
    for i, (pos, col) in enumerate(p):
        e = elem[i] if i < 2 else elem.new(pos)
        e.position = pos
        e.color = (*col, 1)
    plug(m, v, n.inputs["Fac"])
    return n.outputs[0]


def light(name, pos, target, power, color, kind="AREA", width=1, height=None):
    l = bpy.data.lights.new(name, kind)
    l.energy = power
    l.color = color
    if kind == "AREA":
        l.shape = "RECTANGLE" if height else "DISK"
        l.size = width
        if height:
            l.size_y = height
    elif kind == "SUN":
        l.angle = width
    obj = link(bpy.data.objects.new(name, l))
    obj.location = pos
    obj.rotation_euler = (V(target) - V(pos)).to_track_quat("-Z", "Y").to_euler()
    return obj


def interp(q, a, b):
    x = max(0, min(1, (q - a) / (b - a)))
    return x * x * (3 - 2 * x)


def key(obj, path, frame):
    obj.keyframe_insert(data_path=path, frame=frame)


def point_camera(fps=25):
    cam = bpy.data.cameras.new("Anamorphic macro")
    obj = link(bpy.data.objects.new("Crane", cam))
    sc.camera = obj
    cam.lens = 48
    cam.sensor_width = 36
    cam.sensor_fit = "HORIZONTAL"
    cam.clip_start = 0.003
    cam.clip_end = 90
    cam.dof.use_dof = True
    cam.dof.aperture_blades = 9
    cam.dof.aperture_ratio = 1.16
    return obj
