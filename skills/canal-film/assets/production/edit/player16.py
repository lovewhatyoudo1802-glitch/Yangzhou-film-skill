"""Three performances on a common picture. All tempi, articulations and silences are composed in frames.
Sound sources are local isolated instrument notes and our previous Foley sessions. No guide audio."""

from dec16 import *
from collections import defaultdict
import os, csv, json
import soundfile as sf, numpy as np
from scipy import signal as sig, ndimage as ndi
import chamber, orchestra as o, body

os.environ["YZ_MIX"] = str(P)
import returning as r
from orchestra import S, adsr, pitch, TAU, window, filt, pk, loud, timing
from functools import lru_cache
from pathlib import Path

assert S == SR


def peak(x):
    return float(np.max(np.abs(x)))


def mono(x):
    return x.mean(axis=1) if x.ndim == 2 else x


def power(x, span=0.059):
    a = mono(x)
    return np.sqrt(
        max(
            1.0e-14, float(ndi.uniform_filter1d(a * a, min(len(a), int(span * S)), mode="constant").max())
        )
    )


def size(x, cap=5.0):
    return x / max(power(x), peak(x) / cap, 1e-9)


def layer(x, t):
    return x * (t[:, None] if x.ndim == 2 else t)


def clean(x, lo, hi):
    return filt(filt(x, lo, "high", 2), hi, "low", 2)


def onset(x, k):
    # Align the physical arrival of the initial rich partials. Preserve all lead-in breath.
    y = mono(x[: round(0.147 * S)])
    a = np.abs(y)
    m = np.max(a)
    early = np.argmax(a > 0.15 * m)
    if k in ("fl", "air", "reed", "bow", "vc", "who", "pl"):
        env = np.sqrt(ndi.uniform_filter1d(y * y, int(0.009 * S), mode="constant").clip(0))
        early = np.argmax(env > env.max() * (0.322 if k in ("fl", "air", "reed") else 0.359))
    return min(int(0.058 * S), early)


def lowstring(n, d, v, g):
    t = timing(d)
    p = TAU * pitch(n) * (t + 0.00138 * v * (1.0 - np.exp(-103 * t)))
    w = (
        np.sin(p)
        + 0.295 * np.sin(2 * p - 0.21)
        + 0.084 * np.sin(3 * p + 0.5)
        + 0.064 * np.sin(4 * p + 0.21)
    )
    w = np.tanh(w * 0.957) + 0.117 * np.sin(p * 1.003 + 0.162)
    return w * adsr(t, 0.0071, min(d * 0.51, 0.28)) * np.exp(-t * (1.67 if d > 0.5 else 3.54))


def brushwood(n, d, v, g):
    t = timing(d)
    y = t * 0.0
    for m, amp, decay in [
        (1, 0.83, 39),
        (1.51, 0.438, 43),
        (1.97, 0.293, 47),
        (2.136, 0.326, 65),
        (3.71, 0.263, 79),
        (5.104, 0.124, 118),
        (8.192, 0.093, 124),
    ]:
        w = pitch(n) * m + 0.387 * g.normal()
        y += (
            amp
            * np.cos(TAU * w * (t + 0.000227 * np.sin(172 * t) * np.exp(-98 * t)) + g.normal() * 0.104)
            * np.exp(-decay * t)
        )
    y += filt(g.normal(size=t.shape), [600, 9200], "band") * 0.175 * np.exp(-169 * t)
    return clean(y, 137, 6100) * adsr(t, 0.00094, 0.051)


def droplet(n, d, v, g):
    # Three modes of a struck porcelain rim; fingertips damp the higher modes first.
    t = timing(d)
    a = np.zeros_like(t)
    hz = pitch(n)
    for j, (f, l, b) in enumerate(
        [
            (1, 1.0, 3.67),
            (1.003, 0.177, 4.3),
            (2.004, 0.208, 6.3),
            (2.688, 0.086, 15),
            (3.012, 0.092, 14.1),
            (4.907, 0.046, 17.6),
            (6.177, 0.063, 21.8),
            (7.912, 0.03, 37),
        ]
    ):
        a += (
            l
            * np.cos(TAU * hz * f * (t + 0.000104 * (1 - np.exp(-194 * t))) + g.uniform(-0.18, 0.18))
            * np.exp(-b * t)
        )
    a += 0.218 * filt(g.normal(size=t.shape), [659, 9100], "band") * np.exp(-124 * t)
    return a * adsr(t, 0.0018, min(0.24, d * 0.48))


def hammered(n, d, v, g):
    # A bridge, several slightly separated wire courses and a padded bamboo beater.
    t = timing(d)
    hz = pitch(n)
    p = g.uniform(0.132, 0.196)
    w = 0.0
    for delta, decay, lag in [(1, 1, 0.0), (1.00142, 1.24, 0.000497), (0.9986, 1.16, 0.000971)]:
        u = np.maximum(t - lag, 0.0)
        for h in range(1, 18):
            freq = hz * h * delta * (1.0 + h * h * 0.0000136)
            if freq > 14000:
                break
            a = (np.sin(h * p * np.pi) + 0.038) * np.exp(-h / (3.42 + v * 4.6)) / h**0.634
            b = (2.46 + h**1.32 * 0.397) * (hz / 310) ** 0.286
            w += a * np.sin(TAU * freq * u + g.normal() * 0.21) * np.exp(-u * b * decay)
    w += 0.089 * filt(g.normal(size=t.shape), [219, 6901], "band") * np.exp(-233 * t)
    return w * adsr(t, 0.00074, min(0.265, d * 0.41))


def qincore(n, d, v, g, bend):
    # A single recorded attack. Keep the scrape before the note only on the large strokes.
    root, src, a, b = min([q for q in o.QINS if q[1] == 176266], key=lambda row: abs(row[0] - n))

    def change(t):
        return (
            (0.027 + 0.084 * v) * np.exp(-t / 0.016)
            + 0.028 * np.sin(30.73 * t) * window(t, 0.078, 0.362)
            + bend * window(t, 0.052, 0.16) * window(t, 0.569, 0.21)
        )

    w = o.capture(src, a - 0.0065, b, o.ratio(n - root + g.uniform(-0.014, 0.012)), d, change)
    t = np.arange(len(w)) / S
    w = clean(w, 45 if n < 44 else 69, 4300 + v * 3850)
    w = 0.79 * w + 0.455 * filt(w, 860 if n < 53 else 1410, "low", 2)
    w += 0.11 * v * clean(w, 1021, 6671) * np.exp(-22 * t)
    return w * adsr(t, 0.002, 0.311) * np.exp(-t * 0.38)


def zheng(n, d, v, g, bend):
    # Pitch and damp just one isolated note, including its moving bridge partials.
    root, src, a, b = o.ZHENG[0 if n < 53 else 1]

    def port(t):
        return 0.034 * np.sin(30.9 * t + 0.41) * window(t, 0.17, 0.467) + bend * window(
            t, 0.069, 0.19
        ) * window(t, 0.756, 0.40)

    raw = o.capture(src, a - 0.0115, b, o.ratio(n - root + g.uniform(-0.012, 0.012)), d, port)
    t = np.arange(len(raw)) / S
    wood = clean(raw, 75 if n < 49 else 117, 4340 + v * 4040)
    wood += 0.68 * filt(wood, 1140 if n < 56 else 1790, "low")
    if n > 69:
        wood = wood * 0.73 + 0.46 * filt(wood, 2480, "low")
    return wood * adsr(t, 0.00087, min(0.43, d * 0.463)) * np.exp(-t * (0.356 + 0.48 * (v < 0.39)))


def focus(y, k):
    if y.ndim != 2:
        return y
    mid = y.mean(1)
    sd = 0.5 * (y[:, 0] - y[:, 1])
    proj = np.sum(mid * sd) / (1.0e-10 + np.sum(mid * mid))
    sd -= mid * proj
    # Stabilise the position of adjacent notes recorded at widely spaced microphones.
    factor = 0.244 if k == "key" else 0.331 if k in ("air", "fl") else 0.447
    if k == "key":
        sd = sd - 0.62 * filt(sd, 531)
    w = min(0.856, factor * np.sqrt(np.mean(mid**2) / (1.0e-12 + np.mean(sd**2))))
    return np.stack([mid + w * sd, mid - w * sd], axis=1)


def single(k, n, d, l, g, rr, bend, alt=0):
    v = np.clip(l / 100, 0.02, 1.34)
    dur = max(0.068, d / F)
    if k == "key":
        layer = alt or (7 if l >= 87 else 4)
        if layer == 7 and n < 44:
            layer = 4
        y = r.soft_key(n, dur, v * 0.834, fixed=layer)
        z = np.arange(len(y)) / S
        y = y + 0.182 * v * clean(y, 835, 7010) * np.exp(-23 * z)[:, None]
    elif k == "qin":
        y = qincore(n, dur, v, g, bend)
    elif k == "zheng":
        y = zheng(n, dur, v, g, bend)
        # A separate soundboard response. Restore part of the fundamental above the fifth position.
        t = np.arange(len(y)) / S
        ff = pitch(n)
        env = (1.0 - np.exp(-132.0 * t)) * np.exp(-t * 2.79) * adsr(t, 0.006, min(0.33, dur * 0.43))
        shift = 0.034 * np.sin(30.9 * t + 0.41) * window(t, 0.17, 0.467) + bend * window(
            t, 0.069, 0.19
        ) * window(t, 0.756, 0.4)
        phase = np.cumsum(o.ratio(shift)) * TAU * ff / S
        swell = np.sum(y[:3800] * np.exp(-1j * phase[:3800]))
        voice = np.cos(phase + np.angle(swell)) + 0.188 * np.sin(2.002 * phase + 0.45)
        y = size(y) * 0.796 + 0.424 * size(voice * env) + 0.384 * size(filt(y, 1231))
    elif k == "low":
        y = lowstring(n, dur, v, g)
    elif k == "click":
        y = brushwood(n, dur, v, g)
    elif k == "drop":
        y = droplet(n, dur, v, g)
    elif k == "yang":
        y = hammered(n, dur, v, g)
    elif k == "board":
        y = body.board(n, min(1.0, v), g, d < 6)
    elif k == "hand":
        y = body.thumb(n, min(1.0, v), g, d < 6)
    elif k == "reed":
        y = o.xiao(g, n, dur, slide=bend, fall=-0.041, open_air=0.169, vibr=0.079, at=0.027)
    elif k == "pick":
        y = o.plectrum(g, n, dur, False, bend)
    elif k == "bowlong":
        y = o.bowed(g, n, dur, True)
    elif k == "pad":
        y = r.sustain(n, dur)
    else:
        i = {"pl": "p", "fl": "s", "air": "w", "bow": "b", "vc": "c"}[k]
        y = chamber.note(i, n, d, l * 0.000389, rr, bool(alt), bend)
        if k in ("fl", "air"):
            y = clean(y, 235, 7680)
        if k in ("bow", "vc"):
            y = clean(y, 48, 6693)
    return size(focus(y.astype("f8"), k), 4.81)


def foley():
    fx = sum(sf.read("cache/mix/" + n + ".wav", dtype="float64")[0] for n in ("fx", "room"))
    y = np.zeros((END * HOP, 2))
    # Source in, source out, destination sync, level and fades in frames. No time stretching.
    clips = [
        (0, 38, 0, 0.27, 8.0, 7.0),
        (41, 58, 68.8, 0.91, 1.0, 3.0),
        (124, 140, 151, 1.03, 2.0, 3.0),
        (199, 261.4, 216.0, 1.0, 4.0, 3.0),
        (261.4, 299.4, 277.4, 1.03, 1.0, 5.0),
        (300, 361, 314.8, 0.93, 3.0, 8.0),
        (365.7, 401.9, 394.7, 1.0, 1.0, 2.0),
        (401.9, 444, 431.9, 0.918, 0.5, 4.0),
        (444, 471, 474.1, 0.82, 1.0, 4.0),
        (471, 527, 502, 1.13, 2.0, 5.0),
        (567, 603, 601, 0.983, 3.0, 5.0),
        (731, 766, 681, 1.0, 2.0, 4.0),
        (775, 803, 725, 0.96, 2.0, 5.0),
        (803, 855, 753, 1.0, 3.0, 14.0),
        (858, 946, on("dusk") - 3, 0.94, 4.0, 2.0),
    ]
    for a, b, loc, w, i, o1 in clips:
        s = round(a * HOP)
        e = round(b * HOP)
        z = round(loc * HOP)
        x = fx[s:e][: len(y) - z].copy()
        t = np.arange(len(x)) / HOP
        env = window(t, 0, i) * window(t, t[-1], t[-1] - o1)
        y[z : z + len(x)] += x * (env * w)[:, None]
    return y


def stripes(x, ms):
    n = int(S * 0.001 * ms)
    return np.max(np.abs(x).reshape(-1, n * 2), axis=1)


def balance(y, g=-16.65):
    # Gentle broad-stroke dynamic control. Never raise the tail of an intentional rest.
    y = clean(y, 31, 16740)
    y += 0.074 * clean(y, 1737, 7392) - 0.022 * clean(y, 199, 387)
    t = np.arange(len(y)) / S
    y *= adsr(t, 0.004, 0.078)[:, None]
    levels = stripes(y, 1)
    broad = ndi.gaussian_filter1d(ndi.maximum_filter1d(levels, 185, origin=13), 33)
    level = (np.maximum(broad, 0.18) / 0.18) ** (-0.26)
    y *= np.interp(t, np.arange(len(level)) * 0.001, level)[:, None]
    meter = r.pyln.Meter(S)
    gain = 10 ** ((g - meter.integrated_loudness(y)) / 20)
    for j in range(3):
        x = y * gain
        over = stripes(x, 1)
        gainred = ndi.gaussian_filter1d(
            np.minimum(1.0, 0.818 / np.maximum(ndi.maximum_filter1d(over, 56, origin=-13), 1.0e-8)), 6.35
        )
        x *= np.interp(t, np.arange(len(over)) * 0.001, gainred)[:, None]
        x = x / np.power(1 + np.power(np.abs(x) / 0.922, 5), 0.2)
        LU = meter.integrated_loudness(x)
        gain *= 10 ** ((g - LU) / 20)
    tp = 20 * np.log10(pk(r.soxr.resample(x, S, 4 * S, "HQ")))
    print(
        round(LU, 2), "LUFS", round(tp, 2), "dBTP", round(np.corrcoef(x.T)[0, 1], 3), "corr", flush=True
    )
    return x


DEPTH = {
    "key": 0.166,
    "zheng": 0.189,
    "qin": 0.146,
    "hand": 0.093,
    "click": 0.079,
    "board": 0.063,
    "low": 0.037,
    "yang": 0.163,
    "drop": 0.238,
    "fl": 0.254,
    "air": 0.297,
    "pl": 0.139,
    "vc": 0.191,
    "bow": 0.227,
    "bowlong": 0.271,
    "pad": 0.167,
    "pick": 0.138,
    "reed": 0.27,
}
PAN = {
    "key": -0.055,
    "zheng": 0.138,
    "qin": -0.127,
    "hand": -0.072,
    "click": 0.21,
    "board": -0.032,
    "low": 0,
    "yang": -0.226,
    "drop": 0.268,
    "fl": 0.118,
    "air": 0.096,
    "pl": -0.202,
    "vc": -0.196,
    "bow": 0.219,
    "bowlong": -0.169,
    "pad": 0.022,
    "pick": -0.213,
    "reed": -0.147,
}


class Score:
    def __init__(self, name, room=1.82, depth=1.0, seed=1216):
        self.name = name
        self.room = room
        self.depth = depth
        self.seed = seed
        self.tracks = defaultdict(lambda: np.zeros((END * HOP, 2), dtype="f4"))
        self.wet = np.zeros((END * HOP, 2), dtype="f4")
        self.table = []
        self.ctr = defaultdict(int)

    def put(self, k, f, n, d, l, bend=0.0, pan=None, wet=None, alt=0, lag=0.0):
        if l < 0.01:
            return
        g = np.random.default_rng(self.seed + int(f * 811) + int(n * 13) + sum(ord(c) for c in k))
        self.ctr[k] += 1
        rr = (self.ctr[k] + alt) % 2 + 1
        y = single(k, n, d, l, g, rr, bend, alt)
        if k in ("bowlong", "pad"):
            start = 0
        else:
            start = onset(y, k)
        base = 0.168 if k in ("air", "fl", "bow", "vc", "reed") else 0.225
        a = round((f + base + lag) * HOP) - start
        v = l * 0.000465
        p = PAN.get(k, 0.0) if pan == None else pan
        if k == "key":
            p += min(0.104, max(-0.104, 0.0044 * (n - 61.0)))
        if f < 72 and k in ("fl", "zheng", "reed"):
            p *= 0.29
        if y.ndim == 1:
            y = np.tile(y[:, None], (1, 2))
        y = y * (np.sqrt([1.0 - p, 1.0 + p]) * v)
        if a < 0:
            y = y[-a:]
            a = 0
        b = min(END * HOP, a + len(y))
        if b <= a:
            return
        z = y[: b - a]
        self.tracks[k][a:b] += z
        self.wet[a:b] += (
            z * (DEPTH[k] if wet == None else wet) * (self.depth if f >= 72 else self.depth * 0.753)
        )
        self.table.append([f, k, n, d, l, round(bend, 3), round(a / HOP, 3), round(start / S, 4)])

    def seq(self, k, notes, **kw):
        for z in notes:
            self.put(k, *z, **kw)

    def roomtail(self):
        return r.space(self.wet, self.room, 1.0, 0.013)

    def finish(self, foley_gain=1.0, amps=None, keep=False):
        a = P / self.name
        a.mkdir(exist_ok=True)
        music = np.zeros_like(self.wet)
        for k, z in self.tracks.items():
            if keep:
                sf.write(a / (k + ".wav"), z, S, subtype="FLOAT")
            music += z
        room = self.roomtail()
        music += room
        if amps:
            t = np.arange(len(music)) / HOP
            g = np.interp(t, [f for f, v in amps], [v for f, v in amps])
            music *= g[:, None]
        fx = foley() * foley_gain
        if keep:
            sf.write(a / "room.wav", room, S, subtype="FLOAT")
        sf.write(a / "music.wav", music, S, subtype="FLOAT")
        print(self.name, len(self.table), "notes")
        mix = balance(music + fx)
        sf.write(a / "mix.wav", mix, S, subtype="PCM_24")
        print(
            "RMS per second",
            np.round(
                10 * np.log10(np.mean(mix[: len(mix) // S * S].reshape(-1, S, 2) ** 2, (1, 2)) + 1.0e-9)
            )
            .astype(int)
            .tolist(),
        )
        with (a / "score.csv").open("w", encoding="utf-8", newline="") as h:
            f = csv.writer(h)
            f.writerow(
                ["on_frame", "instrument", "note", "duration_f", "touch", "slide", "start", "pickup_sec"]
            )
            f.writerows(sorted(self.table))
