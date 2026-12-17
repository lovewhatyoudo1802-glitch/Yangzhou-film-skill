"""Two rules and fishtails printed onto three separate leaves with their own paper texture.
Operate on a new copy of the bound book. The light, shadows and page turn remain physical."""

from pathlib import Path
import bpy, sys

root = Path(__file__).resolve().parents[1]


def impress(obj, lowX):
    g = obj.active_material.node_tree
    target = next(n for n in g.nodes if n.type == "BSDF_PRINCIPLED").inputs["Base Color"]
    paper = target.links[0].from_socket
    frame = g.nodes.new("NodeFrame")
    frame.label = "廣陵 · 版心魚尾"
    count = [0]

    def shader(kind):
        nd = g.nodes.new("ShaderNode" + kind)
        nd.parent = frame
        k = count[0]
        count[0] += 1
        nd.location = (-3710 + (k // 6) * 206, 1100 - (k % 6) * 241)
        return nd

    def plug(x, socket):
        if isinstance(x, (int, float)):
            socket.default_value = float(x)
        else:
            g.links.new(x, socket)

    def op(kind, x, y=0):
        n = shader("Math")
        n.operation = kind
        plug(x, n.inputs[0])
        plug(y, n.inputs[1])
        return n.outputs[0]

    def join(a, b):
        return op("MAXIMUM", a, b)

    def mul(a, b):
        return op("MULTIPLY", a, b)

    def add(a, b):
        return op("ADD", a, b)

    def dif(a, b):
        return op("SUBTRACT", a, b)

    def abs0(a):
        return op("ABSOLUTE", a)

    def under(a, b):
        return op("LESS_THAN", a, b)

    def band(d, c, w):
        return under(abs0(dif(d, c)), w)

    uv = shader("TexCoord").outputs["UV"]
    xy = shader("SeparateXYZ")
    plug(uv, xy.inputs[0])
    x = abs0(dif(xy.outputs[0], lowX))
    y = xy.outputs[1]
    # These lengths live on the leaf, so foreshortening and intrinsic wrinkles affect the print.
    k = shader("TexNoise")
    plug(uv, k.inputs[0])
    k.inputs["Scale"].default_value = 1051.0
    dx = add(x, mul(dif(k.outputs[0], 0.5), 0.00068))
    d = abs0(dif(y, 0.565))
    pos = dif(d, 0.201)
    mark = mul(under(mul(dx, 0.679), add(pos, 0.0038)), under(pos, 0.0061))
    bar = band(pos, 0.00867, 0.00082)
    stem = mul(under(x, 0.00093), under(0.0116, pos))
    dart = mul(join(join(mark, bar), stem), under(x, 0.00729))
    rule1 = band(dx, 0.00814, 0.00066)
    rule2 = band(dx, 0.01007, 0.00044)
    ink = join(mul(0.887, join(rule1, rule2)), mul(0.968, dart))
    # Keep the original fibres within the black. A skylight falls across the outer decks.
    alpha = mul(ink, add(0.817, mul(0.286, k.outputs[0])))
    window = op("DIVIDE", abs0(dx), 0.01294)
    tint = add(1.0, mul(0.087, op("MAXIMUM", 0, dif(1.0, window))))
    scaler = shader("VectorMath")
    scaler.operation = "SCALE"
    plug(paper, scaler.inputs[0])
    plug(tint, scaler.inputs["Scale"])
    mix = shader("MixRGB")
    mix.blend_type = "MIX"
    plug(alpha, mix.inputs[0])
    plug(scaler.outputs[0], mix.inputs[1])
    mix.inputs[2].default_value = (0.0064, 0.0041, 0.0027, 1.0)
    g.links.new(mix.outputs[0], target)


if __name__ == "__main__":
    assert bpy.context.scene.render.engine == "CYCLES"
    for key, centre in [("第九幅左半", 0.501), ("第八幅右半", 0.502), ("第八幅左半與第九幅右半", 0.501)]:
        impress(bpy.data.objects[key], centre)
    path = root / "volume/禹貢雙欄.blend"
    bpy.ops.wm.save_as_mainfile(filepath=str(path), compress=True, relative_remap=True)
    s = bpy.context.scene
