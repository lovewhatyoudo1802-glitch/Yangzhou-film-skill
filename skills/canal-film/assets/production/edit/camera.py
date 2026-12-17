"""Offscreen projection and temporal supersampling. Texture coordinates increase
from top to bottom throughout. No window is created. No source files are modified."""

from pathlib import Path
import os, sys, time
import numpy as np
import moderngl as gl
import cv2
from PIL import Image
from functools import lru_cache
from collections import OrderedDict
from moves import *
import beatlens
from ripples import Swell
from trace import fracture
from finishing import cues, GAIN, TYPE
from flight import initflight, expose
from exposure import frame, END, KEY

DIR = Path(__file__).resolve().parent
cv2.setNumThreads(5)


def source(f):
    return (DIR / (f if "." in f else f + ".glsl")).read_text("utf-8")


BASE = Path("../一線")


def asset(file):
    p = Path(file)
    return p if p.is_file() else BASE / p


def read(file, unchanged=False):
    file = asset(file)
    img = cv2.imdecode(
        np.fromfile(file, np.uint8), cv2.IMREAD_UNCHANGED if unchanged else cv2.IMREAD_COLOR
    )
    return cv2.cvtColor(img, cv2.COLOR_BGRA2RGBA if img.shape[2] == 4 else cv2.COLOR_BGR2RGB)


def source_path(f):
    s = frame(f)
    if s.key in LIVE:
        return Path("cache/takes") / s.key / ("%04d.npy" % (f - s.start))
    p = Path("cache/neg/%04d.png" % round(s.take(f)))
    if s.key in BOTANY:
        return Path("cache/neg/%04d.png" % f)
    if s.key == "fan":
        import edit

        return Path("cache") / edit.dailies("fan", edit.project(round(f)))
    return BASE / p


def take(f):
    p = source_path(f)
    return np.load(p) if p.suffix == ".npy" else read(p, True)


def send(p, **kw):
    for k, v in kw.items():
        if k in p:
            p[k].value = v


def geometry(countX, countY):
    u, v = np.meshgrid(
        np.linspace(0, 1, countX + 1, dtype="f4"), np.linspace(0, 1, countY + 1, dtype="f4")
    )
    st = np.stack((u, v), axis=-1)
    grid = np.arange(st.shape[0] * st.shape[1], dtype="i4").reshape(st.shape[:2])
    a = grid[:-1, :-1]
    b = grid[1:, :-1]
    d = grid[:-1, 1:]
    e = grid[1:, 1:]
    tri = np.stack((a, d, b, d, b, e), axis=-1)
    return st, tri


def texture(c, x, mips=6, typ=None):
    h, w = x.shape[:2]
    t = c.texture(
        (w, h),
        x.shape[2] if x.ndim > 2 else 1,
        np.ascontiguousarray(x),
        dtype=typ
        or {np.dtype(np.uint8): "f1", np.dtype(np.float16): "f2", np.dtype(np.float32): "f4"}[x.dtype],
        alignment=1,
    )
    t.repeat_x = t.repeat_y = False
    if mips:
        t.build_mipmaps(0, min(mips, int(log2(min(w, h)))))
        t.filter = (gl.LINEAR_MIPMAP_LINEAR, gl.LINEAR)
    else:
        t.filter = (gl.LINEAR, gl.LINEAR)
    return t


class Deck:
    def __init__(self, width=1280, deep=False, taps=1):
        self.ctx = c = gl.create_standalone_context(require=430)
        self.size = (width, round(width * 9 / 16))
        self.deep = deep
        self.taps = taps
        self.w, self.h = self.size
        print(
            "dimensions",
            *self.size,
            "precision",
            16 if deep else 8,
            "shutter samples",
            taps,
            c.info["GL_RENDERER"],
            flush=True,
        )
        self.maps = OrderedDict()
        self.dummy = texture(c, np.zeros((4, 4, 4), np.uint8), 0)
        self.nega = None
        self.barge = None
        self.titles = {}
        self.folds = {}
        names = (
            "plate zmap detail boat rawTex overTex shine letter slope0 slope1 surfaces splitMap".split()
        )
        self.swell = None
        self.ocean = OrderedDict()
        self.holes = {key: i for i, key in enumerate(names)}
        header = (
            "#version 430\n"
            + "".join(f"#define {k.upper()} {i}\n" for k, i in CODES.items())
            + source("palette")
            + "\n"
        )
        self.shaders = {}
        self.quads = {}
        st, index = geometry(504, 288)
        self.pos = c.buffer(st)
        self.ix = c.buffer(index)
        for k, files in [
            ("lens", ["lens"]),
            ("project", ["river", "lake", "stage", "project"]),
            ("resolve", ["resolve"]),
            ("finish", ["duplex", "finish"]),
        ]:
            vs = source("camera.vert" if k == "lens" else "screen.vert")
            fs = "\n".join(source(f) for f in files)
            if k == "finish" and deep:
                fs = fs.replace("out vec4 color;", "out uvec4 color;").replace(
                    "color=vec4(clamp(c,0.,1.),1.);", "color=uvec4(vec4(clamp(c,0.,1.),1.)*65535.+.5);"
                )
            try:
                p = c.program(vertex_shader=header + vs, fragment_shader=header + fs)
            except Exception:
                Path("cache/debug.vert").write_text(header + vs, "utf-8")
                Path("cache/debug.frag").write_text(header + fs, "utf-8")
                raise
            self.shaders[k] = p
            send(p, res=self.size, **self.holes)
            self.quads[k] = (
                c.vertex_array(p, [(self.pos, "2f", "grid")], self.ix)
                if k == "lens"
                else c.vertex_array(p, [])
            )
        initflight(self, source, header)
        for i in self.holes.values():
            self.dummy.use(location=i)
        self.bufs = {}
        self.tex = {}
        self.depth = c.depth_renderbuffer(self.size)
        self.uvmap = c.texture(self.size, 2, dtype="f4")
        self.uvmap.repeat_x = self.uvmap.repeat_y = False
        self.path = texture(c, fracture(), 0)
        self.bind("splitMap", self.path)
        for k in ["negative", "layer", "sum", "out"]:
            m = "f2" if k != "out" else "u2" if deep else "f1"
            b = c.texture(self.size, 4, dtype=m)
            b.repeat_x = b.repeat_y = False
            if k in ("negative", "sum"):
                b.build_mipmaps(0, 8)
            else:
                b.filter = (gl.NEAREST, gl.NEAREST)
            self.tex[k] = b
            self.bufs[k] = c.framebuffer(
                [b, self.uvmap] if k == "negative" else [b], self.depth if k == "negative" else None
            )
        self.io = c.buffer(reserve=self.w * self.h * 4 * (2 if deep else 1))

    def bind(self, k, v):
        v.use(location=self.holes[k])

    def assets(self, k):
        name = ID.get(k, k)
        if name in self.maps:
            self.maps.move_to_end(name)
            return self.maps[name]
        if k in SCAN:
            a = read("sources/pages/" + name + ".jpg")
            z = None
        else:
            a = np.load(asset("cache/surfaces/" + name + ".npy"), mmap_mode="r")
            z = np.load(asset("cache/surfaces/" + name + "_z.npy"))
        plate = texture(self.ctx, a)
        relief = texture(self.ctx, z) if z is not None else self.dummy
        self.maps[name] = out = (plate, relief)
        if len(self.maps) > 6:
            for obj in self.maps.popitem(last=False)[1]:
                if obj is not self.dummy:
                    obj.release()
        return out

    def dolly(self, k, t):
        if k in CYCLES + LIVE:
            tex = self.nega
            depth = self.dummy
        else:
            tex, depth = self.assets(k)
        n = getattr(self, "review_frame", 0)
        if k == "cherry" and n >= 648:
            tex, depth = self.nega, self.dummy
        if 804 <= n < 814:
            if "truss" not in self.folds:
                self.folds["truss"] = texture(self.ctx, np.load(beatlens.P / "live/depth.npy"))
            depth = self.folds["truss"]
        view, rig, knobs = beatlens.pick(n, k, t) or plan(k, t)
        ratio = tex.width / tex.height * 9.0 / 16.0
        u = KEY[k].local(t)
        opts = dict(scene=CODES[k], fr=t, u=u, crop=(*view, ratio), knobs=knobs, rig=rig, hull=(0.0,) * 4)
        return tex, depth, opts

    def backdrop(self, k, t, draw=True):
        c = self.ctx
        tex, depth, opt = self.dolly(k, t)
        self.bind("plate", tex)
        self.bind("zmap", depth)
        if k == "page":
            if "closeText" not in self.folds:
                self.folds["closeText"] = texture(c, read("sources/pages/yangzhou.jpg"), 6)
            self.bind("detail", self.folds["closeText"])
        if draw:
            prog = self.shaders["lens"]
            send(prog, **opt)
            parts = (-1, 1) if k in ["door", "silk", "shell", "steam"] else (1,)
            for side in parts:
                send(prog, mode=side)
                self.quads["lens"].render()
        return opt

    def draw(self, k, t, wt, over=-1.0):
        c = self.ctx
        self.bufs["negative"].use()
        clear = {"shell": (-1.0, -1.0, -1.0), "silk": (-1.0, -1.0, -1.0), "steam": (0.104, 0.057, 0.021)}
        self.bufs["negative"].clear(*clear.get(k, (0.006, 0.006, 0.006)), 1.0)
        c.enable_only(gl.DEPTH_TEST)
        c.depth_func = "<="
        if k == "door":
            self.backdrop("sky", t)
            c.disable(gl.DEPTH_TEST)
        opt = self.backdrop(k, t)
        c.disable(gl.DEPTH_TEST)
        self.bufs["layer"].use()
        self.bind("rawTex", self.tex["negative"])
        self.bind("surfaces", self.uvmap)
        if k == "shell":
            self.bind("detail", self.assets("egg")[0])
        if k == "silk":
            from edit import FAN_ROLL, FAN_IN

            times = getattr(self, "cadence", 1)
            roll = "twice" if times == 2 else FAN_ROLL
            i = int(
                max(FAN_IN * times, min(566 * times - 1, times * (548 + (t - 584.0) * 17 / 23) + 0.5))
            )
            if i not in self.folds:
                texdata = read(Path("cache") / roll / ("%04d.png" % i), True).astype("f4") / 65535.0
                self.folds[i] = texture(c, texdata)
            self.bind("detail", self.folds[i])
        if k in ("cross", "roof"):
            if self.swell is None:
                self.swell = Swell()
            j = floor(t)
            for i, name in zip([j, j + 1], ["slope0", "slope1"]):
                if i not in self.ocean:
                    surf = texture(c, self.swell.step(i), 7)
                    surf.repeat_x = surf.repeat_y = True
                    self.ocean[i] = surf
                    if len(self.ocean) > 4:
                        self.ocean.popitem(last=False)[1].release()
                self.bind(name, self.ocean[i])
        if k == "wang":
            self.bind("detail", self.assets("roof")[0])
        if k == "roof":
            if "landing" not in self.folds:
                import edit

                leaf = read(Path("cache/finale") / edit.dailies("folio", edit.cue("folio")), True)
                self.folds["landing"] = texture(c, (leaf.astype("f4") / 65535.0).astype("f2"))
            self.bind("detail", self.folds["landing"])
        if k in ("wang", "roof"):
            if self.barge is None:
                self.barge = texture(
                    c, (read("cache/marine/0248.png", True).astype("f4") / 65535.0).astype("f2"), 9
                )
            self.bind("boat", self.barge)
        if k == "paper" and t >= 849.0:
            self.bind("detail", self.assets("cross")[0])
        if k == "cross" and t < 22.0:
            if "cutpaper" not in self.folds:
                self.folds["cutpaper"] = texture(
                    c,
                    (read(beatlens.P / "lenses" / "0763.png", True).astype("f4") / 65535.0).astype("f2"),
                )
            self.bind("detail", self.folds["cutpaper"])
        if k == "tea":
            self.bind("detail", self.assets("tea_clean")[0])
        if k in ["tea", "orange", "cross", "wen", "zhou", "wang", "citrus", "page", "roof", "cherry"]:
            self.tex["negative"].build_mipmaps(0, 8)
        send(self.shaders["project"], **opt)
        self.quads["project"].render(vertices=3)
        expose(self, k, t, opt, send)
        self.bufs["sum"].use()
        self.bind("rawTex", self.tex["layer"])
        c.enable_only(gl.BLEND)
        c.blend_func = (gl.ONE, gl.ONE)
        send(self.shaders["resolve"], weight=wt, doubleTime=over, inner=float(k == "orange"))
        self.quads["resolve"].render(vertices=3)
        c.disable(gl.BLEND)
        return opt

    def capture(self, f, neg=None, speed=1.0):
        k = frame(f).key
        local = frame(f).take(f)
        if k in CYCLES + LIVE or neg is not None:
            data = take(f) if neg is None else neg
            img = (
                (data.astype(np.float32) / 65535.0).astype("f2")
                if data.dtype == np.uint16
                else (data.astype("f4") / 255.0).astype("f2")
            )
            if self.nega is None or self.nega.size != (img.shape[1], img.shape[0]):
                if self.nega:
                    self.nega.release()
                self.nega = texture(self.ctx, img, 4)
            else:
                self.nega.write(img, alignment=1)
                self.nega.build_mipmaps(0, 4)
        n = 1 if k in CYCLES + LIVE else self.taps
        if k == "paper":
            n = 6 if self.deep else 3
        if k == "cross":
            n = max(n, 17 if self.deep else 8)
        if k == "silk" and local >= 601:
            n = max(n, (14 if not self.deep else 32) if local >= 605 else 13)
        if k in ("qiling", "sun", "white"):
            n = max(n, 12 if self.deep else 6)
        if k in ("cherry", "door", "tea", "rail", "page", "wang", "roof"):
            n = max(n, 10 if self.deep else 4)
        self.bufs["sum"].clear(0, 0, 0, 0)
        for j in range(n):
            shutter = {
                "qiling": 0.237,
                "sun": 0.237,
                "white": 0.237,
                "silk": 0.351,
                "cherry": 0.327,
                "cross": 0.239,
            }.get(k, 0.514 if k in ["roof", "rail", "wake", "dusk", "door", "tea"] else 0.407)
            if k == "roof":
                shutter = 0.336 - 0.143 * ease(251.0, 257.0, local)
            if k == "silk":
                shutter += 0.29 * ease(601.0, 607.0, local)
            at = local + ((j + 0.5) / n - 0.5) * shutter * speed
            if k == "citrus" and at >= 478.0:
                over = (at - 478.0) / 9.55
                self.draw("orange", at, 1.0 / n, over)
                opt = self.draw(k, at, 1.0 / n, over)
            else:
                opt = self.draw(k, at, 1.0 / n)
        self.bufs["out"].use()
        self.tex["sum"].build_mipmaps(0, 8)
        self.bind("rawTex", self.tex["sum"])
        opt.update(fr=local, u=frame(f).progress(f), at=float(f))
        ix = getattr(self, "review_frame", 0)
        if 764 <= ix < 854:
            clk = ix - 764.0
            name, write = "return", (clk, ease(89.96, 84.0, clk), ease(78.0, 80.0, clk), 1.0)
        else:
            name, write = cues(local, k)
        if name:
            if name not in self.titles:
                if len(self.titles) > 2:
                    self.titles.pop(next(iter(self.titles))).release()
                self.titles[name] = texture(self.ctx, read("cache/titles/" + name + ".png", True), 7)
            self.bind("letter", self.titles[name])
        gain = mix(GAIN[k], GAIN["orange"], ease(479.0, 486.0, local)) if k == "citrus" else GAIN[k]
        gain = beatlens.exposure(getattr(self, "review_frame", 0), k, gain)
        if k == "wang":
            gain = mix(GAIN["zhou"] + 0.021, GAIN["roof"], ease(152.4, 159.0, local))
        if k == "roof":
            gain = mix(GAIN["roof"], GAIN["folio"], ease(264.0, 275.94, local))
        send(
            self.shaders["finish"],
            **opt,
            ev=gain,
            printAmount=float(os.getenv("YZ_PRINT", "1")),
            toning=1.0,
            write=write,
            titleMode=float(TYPE),
        )
        self.quads["finish"].render(vertices=3)
        self.bufs["out"].read_into(self.io, components=4, dtype="u2" if self.deep else "f1", alignment=1)
        return self.io.read()

    def still(self, f):
        a = np.frombuffer(self.capture(f), dtype=np.uint16 if self.deep else np.uint8).reshape(
            self.h, self.w, 4
        )
        return Image.fromarray((a >> 8).astype(np.uint8) if self.deep else a).convert("RGB")


def frames(argv):
    for a in argv:
        if "-" in a:
            x, y, *rest = map(int, a.split("-"))
            yield from range(x, y + 1, *rest)
        elif a in KEY:
            yield (KEY[a].start + KEY[a].end) // 2
        elif a == "all":
            yield from [(q.start + q.end) // 2 for q in SHOTS]
        else:
            yield int(a)
