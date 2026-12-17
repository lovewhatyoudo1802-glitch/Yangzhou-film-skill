"""Pressure through a plucked string, then the damping finger on the board.
The accents occupy the spaces inside a note. The moving part and body share an onset.
"""

import os
import numpy as np
from orchestra import S, TAU, timing, capture, filt, QINS, ratio, pitch, window, adsr, ndimage
from coda import session
from fingertips import pressure as touchcurve, stroke

# Sounding notes under the right hand on projected frames. Grip is independent
# of the velocity of the singing voice. No strokes during the railway pause.
PROX = {
    2: (40, 0.33),
    18: (45, 0.43),
    27: (43, 0.24),
    30: (52, 0.25),
    45: (40, 1.0),
    66: (38, 0.83),
    79: (47, 0.54),
    90: (43, 0.774),
    102: (52, 1.03),
    119: (36, 0.49),
    129: (45, 0.82),
    142: (40, 0.94),
    155: (43, 0.98),
    175: (47, 0.32),
    187: (45, 0.96),
    203: (47, 0.57),
    215: (52, 0.824),
    227: (40, 1.09),
    244: (45, 0.34),
    250: (43, 0.44),
    256: (50, 0.736),
    266: (50, 0.762),
    276: (52, 1.0),
    288: (43, 0.593),
    310: (52, 0.974),
    322: (52, 0.33),
    334: (38, 0.74),
    356: (47, 0.883),
    368: (50, 0.58),
    386: (47, 0.683),
    394: (52, 0.47),
    414: (40, 0.991),
    436: (47, 0.759),
    450: (43, 0.80),
    515: (47, 1.0),
    530: (47, 0.78),
    548: (52, 0.811),
    566: (40, 1.06),
    593: (52, 0.57),
    601: (43, 0.839),
    624: (52, 0.786),
    638: (50, 1.0),
    656: (43, 0.59),
    672: (47, 0.88),
    684: (50, 0.481),
    695: (48, 0.894),
    711: (43, 0.516),
    724: (50, 0.897),
    734: (47, 0.832),
    750: (40, 1.046),
    759: (52, 0.49),
    767: (47, 0.641),
    773: (50, 0.469),
    778: (52, 0.375),
    782: (48, 1.0),
    790: (43, 0.345),
    798: (45, 0.84),
    804: (47, 0.383),
    809: (50, 0.34),
    814: (50, 1.08),
    823: (50, 0.363),
    828: (47, 0.665),
    836: (47, 0.87),
    840: (50, 0.29),
    846: (45, 0.24),
    850: (43, 0.677),
}


def normal(x, ms=23):
    g = np.sqrt(ndimage.uniform_filter1d(x**2, int(0.001 * ms * S), mode="constant").max() + 1.0e-12)
    return x / max(g, np.abs(x).max() * 0.239)


def thumb(n, w, r, short):
    # A fretless string pulled towards the palm, followed by contact with the soundboard.
    note, src, x, b = min([q for q in QINS if q[1] == 176266], key=lambda y: abs(n - y[0]))
    x -= 0.0016 if note < 39 else 0.0028
    length = 0.278 if short else 0.34
    raw = capture(src, x, b, ratio(n - note + r.uniform(-0.028, 0.028)), length + 0.018)
    t = timing(length)
    raw = raw[: len(t)]
    detune = 0.278 * w * np.exp(-t / 0.023) - 0.056 * w * np.exp(-t / 0.069)
    a = np.interp(np.cumsum(ratio(detune)) - 1, np.arange(len(raw)), raw)
    a = filt(a, [95, 7830], "band")
    line = np.arange(len(a))
    hammer = a - 0.67 * np.interp(line - S * (0.209 - 0.087 * w) / pitch(n), line, a, left=0.0)
    nail = filt(hammer, [1300, 6310], "band") * np.exp(-41 * t)
    string = filt(a, [139, 1284], "band") * np.exp(-11.3 * t)
    sound = normal(nail) * 0.253 + normal(string) * 0.86 + normal(hammer * np.exp(-20 * t)) * 0.33
    return normal(
        sound * adsr(t, 0.0015, 0.106) * window(t, 0.129 + (0.058 if not short else 0.0), 0.045)
    )


def board(n, w, r, short):
    # Two broad air modes and the diminishing resonances of wood; little sustained bass.
    # A small change of finger placement on each attack spreads the overtones.
    t = timing(0.205 if short else 0.279)
    flow = r.normal(size=len(t))
    h = 0.0
    scale = r.uniform(0.968, 1.027)
    for freq, decay, amt in [
        (91.0, 18.0, 1.0),
        (152.0, 25.0, 0.732),
        (234.0, 32.0, 0.44),
        (373.0, 41.0, 0.47),
        (529.0, 62.0, 0.28),
        (809.0, 79.0, 0.235),
        (1178.0, 103.0, 0.171),
        (2161.0, 119.0, 0.098),
    ]:
        f = freq * scale * r.uniform(0.973, 1.024)
        if freq < 163:
            f = float(f * 0.787 + pitch(n + 12 if n < 42 and freq > 130 else n) * 0.213)
        pos = (0.177 if freq < 240 else 0.059) * w
        phase = TAU * (f * t + pos * (1.0 - np.exp(-95 * t))) + r.uniform(-0.246, 0.246)
        a = amt * r.uniform(0.88, 1.16)
        h = h + a * np.sin(phase) * np.exp(-t * decay * (1.15 if short else 0.971))
    knuckle = filt(flow, [217, 1300], "band", 1) * np.exp(-85 * t)
    air = filt(flow, [1122, 5220], "band") * np.exp(-219 * t)
    y = h + 0.281 * normal(knuckle) + 0.108 * normal(air)
    y = np.tanh(y * 0.845) + 0.213 * y
    return normal(filt(y, 47, "high", 2) * adsr(t, 0.00161, 0.094))


def strikes(s):
    pressure = float(os.environ.get("YZ_PRESS", "1.03"))
    if pressure < 0.001:
        return
    for j, (n, w) in PROX.items():
        seed = np.random.default_rng(5123 + j)
        short = j >= 734 or w < 0.691
        # Clear old harmonics for a few milliseconds while touching the string.
        a = max(0, j * 1920 - 3100)
        b = j * 1920 + 3400
        t = np.arange(a, b) / S - j / 25.0
        gq, gb, gh = touchcurve(j)
        if gq + gb <= 0.0:
            continue
        dip = window(t, -0.061, -0.016) * window(t, 0.011, -0.01) * gb
        for k, g in [
            ("strings", 0.259),
            ("felt", 0.239),
            ("qin", 0.317),
            ("pulse", 0.297),
            ("wet_music", 0.186),
        ]:
            s.tracks[k][a:b] *= (1 - dip * g * w)[:, None]
        # Contact the board just after the nail catches. End both sounds with a damper.
        grip = pressure * w * (0.94 if j < 608 else 1.0)
        f = session(j)
        s.insert(
            "qin",
            f - 0.071,
            stroke(thumb(n, w, seed, short), j),
            0.044 * grip * gq,
            -0.101,
            "grip" + str(n),
            0.169,
            f,
        )
        s.insert(
            "pulse",
            f + 0.014,
            stroke(board(n, w, seed, short), j, True),
            0.074 * grip * gb,
            0.016,
            "board" + str(n),
            0.103,
            f,
        )
