"""Auditioning and indexing recorded timbres; 12-tone labels below are measurements, not the score."""

from pathlib import Path
import numpy as np, soundfile as sf, sys
from functools import lru_cache
from scipy.signal import find_peaks, correlate
import mic


@lru_cache(100)
def take(s):
    if isinstance(s, int) and s < 40:
        x, r = mic.load(s)
    elif isinstance(s, str) and s.startswith("live/"):
        x, r = sf.read("../版心/sound/" + s[5:])
    else:
        x, r = sf.read("../行舟/音色/" + str(s) + ".mp3")
    return (x.mean(axis=1) if x.ndim > 1 else x).astype("float64"), r


def freq(n):
    return 440 * 2 ** ((n - 69) / 12)


def midi(f):
    return 69 + 12 * np.log2(np.maximum(5, f) / 440)


def partial(q, r, top=8, fmin=36):
    n = 2 ** int(np.ceil(np.log2(max(1, len(q)) * 4)))
    sp = np.abs(np.fft.rfft(np.hanning(len(q)) * q, n))
    k, _ = find_peaks(sp, prominence=sp.max() * 0.01, distance=max(1, n / r * 20))
    k = np.array([v for v in k if v * r / n > fmin], int)
    k = k[np.argsort(-sp[k])][:top]
    return [(i * r / n, sp[i] / sp.max()) for i in k]


def pitch(x, r, lo=53.0, hi=1400.0):
    x = x - x.mean()
    c = correlate(x, x, "full", method="fft")[len(x) - 1 :]
    if len(c) < 5:
        return 0
    c = c / (c[0] + 1e-20)
    i, _ = find_peaks(c, prominence=0.15)
    i = i[(i > r / hi) & (i < r / lo)]
    if len(i) == 0 or c[i].max() < 0.125:
        return 0
    m = i[np.flatnonzero(c[i] >= c[i].max() * 0.87)[0]]
    m = m + (c[m - 1] - c[m + 1]) / (2 * (c[m - 1] + c[m + 1] - 2 * c[m]) + 1e-20)
    return r / m


def onsets(x, r, sep=0.118, th=0.03):
    hop = round(0.005 * r)
    db = np.lib.stride_tricks.sliding_window_view(np.pad(x, (4 * hop, 2 * hop)), hop * 6)[::hop]
    f = np.log1p(np.abs(np.fft.rfft(db * np.hanning(db.shape[1]), axis=1)) * 4)
    d = np.mean(np.maximum(0, f[1:] - f[:-1]), axis=1)
    p, _ = find_peaks(d, prominence=max(d) * th, distance=round(sep / 0.005))
    return p * hop / r
