"""Plucked silk, an end-blown flute, chamber bass and found percussion.
Times in seconds, pitches in MIDI semitones, output at 48 kHz.
No backing tracks. The right hand is sequenced on the film's frame grid.
"""

from pathlib import Path
import numpy as np, soundfile as sf, math, sys
from functools import lru_cache
from scipy import signal, ndimage
from scipy.signal import butter, sosfilt, fftconvolve
import soxr
from measure import take, freq, partial
from edit import END, FPS

S = 48000
PI = np.pi
TAU = PI * 2
T = END / FPS


def timing(span):
    return np.arange(int(round(S * span)), dtype=np.float64) / S


def window(t, x0, x1):
    r = np.clip((t - x0) / (x1 - x0), 0.0, 1.0)
    return r * r * (3 - 2 * r)


def adsr(t, attack=0.003, release=0.16):
    return window(t, 0, max(attack, 0.00025)) * window(
        t, t[-1], t[-1] - min(max(release, 0.0005), t[-1] * 0.72)
    )


def filt(x, band, mode="low", order=2):
    return sosfilt(butter(order, band, btype=mode, fs=S, output="sos"), x, axis=0)


def pk(x):
    return np.max(np.abs(x)) + 1e-10


def norm(x):
    return x / pk(x)


def rms(x):
    return math.sqrt(np.mean(x * x) + 1e-10)


def loud(x):
    # Approximate 70ms loudest RMS, keeping transients sharp.
    s = (np.mean(x, axis=1) if x.ndim == 2 else x) ** 2
    return np.sqrt(
        ndimage.uniform_filter1d(s, min(len(x), int(S * 0.068)), mode="constant").max() + 1e-11
    )


def unit(x, peak=1.45):
    return x * min(0.219 / loud(x), peak / pk(x))


def pitch(n):
    return 440.0 * 2.0 ** ((n - 69.0) / 12)


def ratio(n):
    return 2.0 ** (n / 12.0)


@lru_cache(None)
def waveform(src):
    a, r = take(src)
    if src == 161908:
        # Filter the offstage road bed from the separate recorded plucks before repitching.
        z0, f0, st = signal.stft(a[: r * 53], r, nperseg=2048, noverlap=1696)
        floor = np.median(np.abs(st[:, 8:146]) ** 2, axis=1, keepdims=True)
        gain = np.clip(1.0 - 2.15 * floor / (np.abs(st) ** 2 + 1e-15), 0.00012, 1.0) ** 0.64
        gain = ndimage.gaussian_filter(gain, (0.51, 1.30))
        _, a = signal.istft(st * gain, r, nperseg=2048, noverlap=1696)
    return soxr.resample(a, r, S, "VHQ") if r != S else a


def capture(src, pos=0, end=None, rate=1.0, span=None, transpose=None):
    q = waveform(src)
    start = max(0, int(pos * S))
    q = q[start : len(q) if end is None else round(S * end)]
    to = min((len(q) - 1) / rate / S, 1e4 if span is None else span)
    if to <= 0.001:
        return np.zeros(90)
    if transpose is None and abs(rate - 1) < 0.000001:
        return q[: int(to * S)].copy()
    if transpose is None:
        out = soxr.resample(q[: min(len(q), round(to * rate * S) + 80)], S * rate, S, "HQ")
        return out[: int(to * S)].astype(float)
    # A rising or descending stop bends only this string, never the room tail.
    t = timing(to)
    idx = np.cumsum(rate * ratio(transpose(t)))
    idx = idx[idx < len(q) - 2.0]
    return ndimage.map_coordinates(q, [idx], order=3, mode="nearest")


def hz(f):
    return 69 + 12 * np.log2(f / 440)


def lfo(g, t, grain=0.041, smooth=True):
    q = g.normal(size=int(max(t[-1], 0.1) / grain) + 4)
    xs = np.arange(len(q)) * grain
    return np.interp(t, xs, q)


def mono_ir(s, seed, decay, hp, lp):
    g = np.random.default_rng(seed)
    x = timing(s)
    a = g.normal(size=x.size) * np.exp(-x * 6.91 / decay)
    a = filt(filt(a, hp, "high"), lp) * window(x, 0.019, 0.06)
    a += filt(g.normal(size=x.size), 1800) * np.exp(-x * 6.25 / decay) * 0.52 * window(x, 0.055, 0.098)
    return a / (np.linalg.norm(a) + 1e-7)


def pre_echo(x, r=0.2):
    # Very short instrument-body reflections, before pan.
    y = x.copy()
    for a, g in [(0.0043, 0.097), (0.0087, -0.09), (0.0121, 0.14), (0.0161, 0.081), (0.0241, -0.059)]:
        i = round(S * a)
        if len(x) > i:
            y[i:] += x[:-i] * g * r
    return y


def pitchname(s):
    return (1 + int(s[-1])) * 12 + "C D EF G A B".index(s[0]) + (1 if len(s) == 3 else 0)


AC = {}
for inst in ("vn", "vc"):
    AC[inst] = {
        pitchname(p.stem.split("_")[1]) + 12: "live/" + p.name
        for p in Path("../版心/sound").glob(inst + "_*.wav")
    }
# One attack per string, tuned by ear after estimating the partials.
QINS = [
    (36.03, 176266, 0.115, 0.933),
    (36.03, 176266, 0.115, 0.933),
    (41.02, 176266, 1.871, 2.654),
    (42.95, 176266, 2.694, 3.587),
    (44.99, 161908, 33.564, 34.326),
    (47.91, 161908, 10.806, 12.85),
    (49.90, 161908, 1.492, 3.83),
    (52.13, 161908, 49.093, 51.39),
    (55.10, 161908, 46.724, 47.84),
    (49.99, 176266, 5.648, 7.104),
    (47.99, 176266, 4.57, 5.60),
]
ZHENG = [(47.93, "zheng", 7.428, 12.34), (56.93, "zheng", 0.055, 6.29)]


def string(g, mt, n, d, art="open", bend=0, roundrobin=0):
    qin = mt == "qin"
    if qin and art == "slide":
        # A clean sliding stop from C3 to D3.
        root, src, a, b = (49.94, 161908, 3.866, 5.40)
    elif qin and art == "hard" and n >= 47:
        root, src, a, b = QINS[9 + (1 if n < 49 else 0)]
    else:
        choices = QINS[:9] if qin else ZHENG
        root, src, a, b = min(choices, key=lambda e: abs(e[0] - n))
        if qin and 48.8 < n < 50.8 and roundrobin % 3 == 2:
            root, src, a, b = QINS[9]
    stretch = ratio(n - root + g.uniform(-0.021, 0.021))
    if art == "harmonic":
        stretch *= 0.5
    if art == "mute":
        d = min(d, 0.18)
    # Short after-vibrato and rounded left-hand portamento
    start = g.uniform(0.044, 0.069)
    end = g.uniform(0.157, 0.23)
    spin = g.uniform(4.9, 6.2)

    def mod(t):
        stop = window(t, start, end) * window(t, 0.65, 0.44)
        tap = window(t, 0.09, 0.015)
        return (
            0.048 * np.sin(TAU * spin * t + 0.21) * window(t, 0.138, 0.38)
            + bend * stop
            + g.uniform(-0.019, 0.033) * tap
        )

    y = capture(src, a - 0.0115, b, stretch, d, mod if bend != 0 else None)
    ti = np.arange(len(y)) / S
    y = filt(y, 82 if n >= 47 else 46, "high")
    y = filt(y, 9700 if not qin else (7450 if art != "hard" else 10800))
    if art == "harmonic":
        y = filt(y, pitch(n) * 0.68, "high", 4) * 0.47
        y += np.sin(TAU * pitch(n) * ti) * np.exp(-ti * 2.3) * window(ti, 0, 0.006) * pk(y) * 0.49
    if art == "mute":
        y *= np.exp(-ti * 18)
    release = 0.078 if art == "mute" else max(0.058, min(0.51, ti[-1] * 0.38))
    y = y * adsr(ti, 0.0012, release)
    return unit(pre_echo(y, 0.58 if not qin else 0.23))


# Estimate stationary spectra from single, isolated instrument tones. No pitched phrase is copied.
@lru_cache(None)
def spectrum(source, sec, dur, midi, count=32):
    x, r = take(source)
    q = x[int(sec * r) : int((sec + dur) * r)]
    n = 65536
    sp = np.abs(np.fft.rfft(q * np.hanning(len(q)), n))
    f = np.fft.rfftfreq(n, 1 / r)
    p0 = pitch(midi)
    levels = []
    for k in range(1, count + 1):
        flo = p0 * k
        lo = max(0, int((flo - p0 * 0.23) / r * n))
        hi = min(len(sp), int((flo + p0 * 0.23) / r * n))
        levels.append(float(np.max(sp[lo:hi])) if hi > lo else 0.0)
    return np.array(levels) / max(levels)


def xiao(g, n, d, slide=0, grace=0, fall=0, open_air=0.3, vibr=0.105, at=0.047):
    t = timing(d)
    phi = g.uniform(0, 6)
    # Octave vent gradually opens towards the brighter register
    a = spectrum(24, 3.51, 0.359, 62.2, 17)
    b = spectrum(24, 0.924, 0.247, 67.25, 17)
    c = spectrum(24, 5.277, 0.636, 74.21, 17)
    if n <= 68:
        spec = a + (b - a) * np.clip((n - 62) / 6, 0, 1)
    else:
        spec = b + (c - b) * np.clip((n - 68) / 6, 0, 1)
    spec[0] = max(spec[0], 0.76)
    spec[1:5] = np.maximum(spec[1:5], [0.157, 0.095, 0.068, 0.024])
    scalar = g.uniform(0.85, 1.15)
    mo = (
        vibr
        * window(t, d * 0.26, min(d * 0.79, d * 0.26 + 0.28))
        * np.sin((5.11 * t - 0.038 * np.sin(5 * t)) * TAU + phi)
        + 0.028 * lfo(g, t, 0.035)
        - 0.22 * np.exp(-t * 43)
        + slide * window(t, 0.126, 0.012)
        + fall * window(t, d - 0.126, d - 0.016)
    )
    if grace:
        mo += grace * window(t, 0.009, 0.026) * window(t, 0.086, 0.055)
    pp = np.cumsum(pitch(n + mo)) * TAU / S
    strength = (
        1.0 + 0.056 * lfo(g, t, 0.052) + 0.063 * np.sin(t * 4.93 * TAU + phi) * window(t, 0.08, 0.39)
    )
    y = np.zeros_like(t)
    for i, amp in enumerate(spec):
        if amp < 0.003 or (i + 1) * pitch(n) > 13240:
            continue
        gate = window(t, 0.001, min(d * 0.21, (0.013 + i * 0.006))) if i else 1.0
        y += (
            amp
            * gate
            * np.sin((i + 1) * pp + g.uniform(-3, 3) + lfo(g, t, 0.05) * 0.027 * (i + 1))
            * (1 + 0.084 * lfo(g, t, 0.025))
        )
    y *= strength * adsr(t, min(d * 0.24, at), min(d * 0.4, 0.154))
    breeze = filt(g.normal(size=len(t)), [800, 9300], "band")
    breath = filt(g.normal(size=len(t)), [480, 1240], "band")
    puff = (breeze * 0.236 + breath * 0.617) * (1 + 0.62 * np.exp(-t * 29)) * (1.0 + 0.27 * np.sin(pp))
    y += puff * open_air * adsr(t, min(0.023, d * 0.12), min(0.117, d * 0.43))
    return unit(pre_echo(filt(y, 10800), 0.41))


def plectrum(g, n, d, san=False, bend=0):
    # Sanxian and pipa-like treble stops, reconstructed from partials and a shaped noise burst.
    t = timing(d)
    if san:
        amps = spectrum(34, 0.271, 0.23, 43.16)
        base = 43
    else:
        amps = spectrum(27, 0.815, 0.232, 59.03) if n < 64 else spectrum(27, 1.827, 0.149, 62.09)
        base = 59
    f = pitch(n)
    a = g.uniform(0.97, 1.03)
    hz0 = (
        n
        + 0.136 * np.exp(-84 * t)
        + 0.024 * np.sin(32 * t + 0.9) * window(t, 0.101, 0.29)
        + bend * window(t, 0.022, 0.111) * window(t, 0.291, 0.152)
    )
    p = TAU / S * np.cumsum(pitch(hz0))
    out = np.zeros_like(t)
    for i, amp in enumerate(amps):
        h = i + 1
        if h * f > 14660:
            break
        if h == 1:
            amp = max(amp, 0.143)
        if h <= 3:
            amp = max(amp, 0.114)
        if amp < 0.009:
            continue
        decay = (2.9 + 0.32 * h**1.32) * (f / pitch(base)) ** 0.25
        out += (
            np.sin(h * p * (1 + h * h * 0.000024 * a) + g.uniform(-1, 1))
            * amp
            * g.uniform(0.84, 1.12)
            * np.exp(-t * decay)
        )
    out += 0.091 * np.sin(p * (1 + g.uniform(-0.005, 0.005))) * np.exp(-5.5 * t)
    click = filt(g.normal(size=len(t)), [1800, 14900], "band") * 0.31 * np.exp(-t * 119)
    y = (out + click) * adsr(t, 0.0014, 0.084)
    return unit(pre_echo(y, 0.52))


def bass(g, n, d, level=0.5):
    t = timing(d)
    f = pitch(n)
    y = np.sin(TAU * t * f) + 0.165 * np.sin(TAU * 2 * t * f) + 0.105 * np.sin(TAU * 3 * t * f)
    y *= np.exp(-t * 0.645) * (1 + 0.036 * lfo(g, t, 0.047))
    return unit(y * adsr(t, 0.031, min(d * 0.71, 0.467)))


def bowed(g, n, d, soft=False):
    # The bass is voiced far below the wind line, like a low sympathetic string.
    bank = AC["vc"] if n < 59 else AC["vn"]
    p = min(bank, key=lambda s: abs(s - n))
    y = capture(bank[p], 0.033, rate=ratio(n - p + g.uniform(-0.016, 0.016)), span=d)
    t = np.arange(len(y)) / S
    out = filt(y, (1910 if soft else 4110))
    if p < 49:
        out = filt(out, 54, "high")
    return unit(out * adsr(t, min(t[-1] * 0.34, 0.364 if soft else 0.14), min(t[-1] * 0.5, 0.612)))


def tuned(g, n, d, high=False):
    # Fleeting zheng harmonic, including the struck harmonic and a bridge transient.
    t = timing(d)
    f = pitch(n)
    taper = (f / 526) ** 0.41
    y = np.sin(TAU * f * t + 0.41) * np.exp(-t * 1.39 * taper)
    for h, l in [(2, 0.36), (3, 0.095), (5, 0.037), (7, 0.11)]:
        if h * f > 12000:
            break
        y += (
            l
            * np.sin(TAU * f * t * h * (1.0 + 0.000038 * h * h) + 0.18)
            * np.exp(-t * (3 + h * 0.54) * taper)
        )
    y += filt(g.normal(size=len(t)), [1070, 10420], "band") * 0.09 * np.exp(-t * 57)
    y += 0.16 * np.sin(TAU * (f - 1.49) * t) * np.exp(-t * 3.14)
    return unit(y * adsr(t, 0.0026, 0.20))


def hit(source, at, d, rate=1.0, bright=12000, rel=0.15):
    y = capture(source, max(0, at - 0.0037), rate=rate, span=d)
    y = filt(y, bright)
    return unit(y * adsr(np.arange(len(y)) / S, 0.00029, min(0.51 * d, rel)))


def impact(g, n, d, deep=False):
    x = timing(d)
    f = pitch(n)
    out = np.sin(TAU * (f * x - 1.06 * np.exp(-57 * x))) + 0.21 * np.sin(TAU * 1.465 * f * x + 0.43)
    out *= np.exp(-(4.2 if deep else 8.7) * x)
    out += 0.39 * filt(g.normal(size=len(x)), [184, 2105], "band") * np.exp(-x * 48)
    return unit(out * adsr(x, 0.004, 0.12))
