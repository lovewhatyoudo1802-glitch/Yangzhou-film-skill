from moves import *
import os
import edit
from bisect import bisect_right

HOME = os.getenv("YZ_FINAL", "side")
TYPE = 1 if HOME == "side" else 2 if HOME == "small" else 0
GAIN = dict(
    willow=-0.14,
    ginkgo=-0.21,
    lotus=-0.151,
    qiong=-0.203,
    peony=-0.159,
    prologue=-0.08,
    press=0.16,
    sails=0.008,
    cross=-0.213,
    door=0.097,
    sky=-0.092,
    bamboo=0.071,
    qin=0.171,
    block=0.172,
    zhou=-0.09,
    wang=0.052,
    folio=0.286,
    page=-0.083,
    roof=-0.061,
    wake=0.012,
    leaf=-0.039,
    tea=0.041,
    steam=-0.081,
    bao=-0.097,
    shell=0.061,
    egg=-0.067,
    peel=-0.12,
    citrus=-0.097,
    orange=0.032,
    rail=0.083,
    needle=0.051,
    silk=0.052,
    fan=0.054,
    lacquer=0.114,
    cherry=-0.169,
    lamp=0.016,
    tassel=0.126,
    white=-0.142,
    qiling=-0.204,
    sun=-0.103,
    wen=-0.111,
    avenue=-0.034,
    night=-0.087,
    cut=0.035,
    paper=-0.089,
    arch=0.082,
    canopy=-0.061,
    spire=-0.139,
    ledge=0.056,
    dusk=0.163,
)
# key, first stroke, length, stop, seal timing, tail
NOTES = {
    "prologue": ("between", -0.45, 14.1, 48, 17.35, 3.5),
    "cross": ("return", 2.6, 13.1, 48, 16.8, 3.6),
    "arch": ("return", 0.0, 13.1, 48, 16.8, 3.6),
    "canopy": ("return", 0.0, 13.1, 48, 16.8, 3.6),
    "qin": ("strings", 63.0, 9.8, 96, 83.0, 2.7),
    "wang": ("wang", 140.0, 5.6, 160, 144.7, 0.94),
    "shell": ("oil", 403.0, 12.7, 440, 417.0, 2.62),
    "egg": ("oil", 403.0, 12.7, 440, 417.0, 2.62),
    "orange": ("seat", 487.6, 15.7, 536, 502.18, 3),
    "dusk": (HOME, 864, 46.0, 990, 920, 0),
}
from dec16 import K as DKEY, reply as LETTERS, on as ON


def cues(f, k):
    if k == "wang":
        return None, (0.0, 0.0, 0.0, 0.0)
    if k == "prologue":
        t = (f - KEY[k].v) * (DKEY[k].n - 1) / (KEY[k].n - 1)
        return "between", (t, ease(71.94, 68.7, t), ease(62.98, 65.72, t), 1.0)
    if k in LETTERS and k in KEY:
        t = ON(k) - ON("cross") + (f - KEY[k].v) * (DKEY[k].n - 1) / (KEY[k].n - 1)
        return "return", (t, ease(89.96, 84.0, t), ease(78.0, 80.0, t), 1.0)
    opacity = 1.0
    if k not in NOTES:
        return None, (0.0, 0.0, 0.0, 0.0)
    name, a, b, e, s, r = NOTES[k]
    opacity = ease(a - 0.67, a + 3.71, f)
    if r:
        opacity *= ease(e, e - r, f)
    p = (f - a) / b
    t = (f - KEY[k].v) * ((DKEY if k == "dusk" else edit.KEY)[k].n - 1) / (KEY[k].n - 1)
    if k in ("prologue", "cross", "arch", "canopy"):
        length = edit.cue("spire") - edit.cue("cross") if k != "prologue" else edit.cue("door")
        if k != "prologue":
            t += edit.cue(k) - edit.cue("cross")
        # Individual glyphs are exposed on the score's attacks in the fragment shader.
        # Leave the stamp legible through the last complete beat.
        close = 35.7 if k == "prologue" else 29.17
        return name, (t, ease(length - 0.17, length - 3.27, t), ease(close - 1.22, close + 0.76, t), 1.0)
    if k == "dusk":
        # A single gilded downstroke on each of 930, 941, 952. The last sympathetic string is the seal.
        a = [
            -0.42,
            0.0,
            1.12,
            5.36,
            8.62,
            10.0,
            11.0,
            12.83,
            17.9,
            20.16,
            21.0,
            22.0,
            23.53,
            26.5,
            28.45,
            29.45,
        ]
        b = [
            -0.064,
            0.078,
            0.112,
            0.178,
            0.227,
            0.312,
            0.431,
            0.505,
            0.618,
            0.636,
            0.645,
            0.748,
            0.821,
            0.917,
            0.998,
            1.079,
        ]
        j = min(len(a) - 2, max(0, bisect_right(a, t) - 1))
        r = sat((t - a[j]) / (a[j + 1] - a[j]))
        p = mix(b[j], b[j + 1], 0.67 * r + 0.33 * ease(0.0, 1.0, r))
        return name, (p, ease(-0.66, 0.20, t), ease(32.06, 33.43, t), 1.0)
    if k == "wang":
        return name, (
            0.033 + 0.724 * ease(-0.35, 7.9, t),
            ease(-0.54, 1.21, t) * ease(18.5, 15.0, t),
            ease(10.0, 11.4, t),
            1.0,
        )
    if k == "orange":
        p = (
            0.029
            + 0.328 * ease(-0.5, 5.17, t)
            + 0.29 * ease(6.98, 10.63, t)
            + 0.347 * ease(10.8, 14.17, t)
        )
        return name, (p, ease(-0.52, 2.81, t) * ease(38.92, 36.36, t), ease(14.21, 15.6, t), 1.0)
    return name, (p, opacity, ease(s, s + 2.3, f), 1.0)
