"""Articulation uses contact depth, pluck position, early tension and the release of a damper.
Energy before and after each change is matched within the individual performance."""

import os
import numpy as np
from orchestra import S, filt, window, pitch, TAU, ratio, ndimage
import edit
from edit import played
from fingertips import force

WIDTH = float(os.getenv("YZ_TOUCH", "1.0"))
# Primary strokes, secondary strokes and the unaccented answer between them.
WEIGHT = {
    2: 0.51,
    5: 0.12,
    18: 0.63,
    21: 0.15,
    27: 0.37,
    30: 0.52,
    32: 0.13,
    45: 0.90,
    66: 0.83,
    79: 0.52,
    90: 0.82,
    102: 1.0,
    119: 0.49,
    129: 0.81,
    135: 0.17,
    142: 0.93,
    155: 0.93,
    175: 0.43,
    187: 0.90,
    198: 0.18,
    203: 0.65,
    209: 0.21,
    215: 0.97,
    222: 0.27,
    227: 1.0,
    236: 0.18,
    244: 0.43,
    250: 0.71,
    256: 0.78,
    266: 1.0,
    271: 0.16,
    276: 1.0,
    288: 0.71,
    299: 0.31,
    310: 0.86,
    322: 0.33,
    334: 0.74,
    356: 0.82,
    368: 0.68,
    377: 0.33,
    386: 0.67,
    394: 0.56,
    414: 0.96,
    426: 0.12,
    436: 0.82,
    450: 0.72,
    499: 0.26,
    515: 0.94,
    530: 0.82,
    548: 0.73,
    566: 1.0,
    579: 0.21,
    593: 0.67,
    601: 0.84,
    624: 0.8,
    638: 0.92,
    656: 0.54,
    672: 0.88,
    684: 0.48,
    695: 0.86,
    711: 0.45,
    724: 0.82,
    734: 0.79,
    742: 0.36,
    750: 0.97,
    759: 0.56,
    767: 0.64,
    773: 0.63,
    778: 0.53,
    782: 0.88,
    790: 0.31,
    798: 0.89,
    804: 0.47,
    809: 0.44,
    814: 0.95,
    818: 0.27,
    823: 0.49,
    828: 0.76,
    832: 0.47,
    836: 0.83,
    840: 0.47,
    843: 0.32,
    846: 0.42,
    850: 0.75,
    854: 0.36,
    859: 0.64,
    866: 0.86,
    876: 0.39,
    887: 0.41,
    899: 0.13,
}


def weight(f):
    n = played(f)
    j = round(n)
    if abs(n - j) > 0.405 and j - 1 in WEIGHT and n - j < 0:
        return min(1.0, WIDTH * force(j - 1) * 0.34 * WEIGHT[j - 1])
    return min(1.0, WIDTH * force(j) * WEIGHT.get(j, 0.0))


def equal(a, b):
    # Keep the energy of the entire note and its stereo position. Do not drive the master.
    return b * np.sqrt((np.sum(a * a) + 1.0e-10) / (np.sum(b * b) + 1.0e-10))


def press(a, n, w):
    if w <= 0.0:
        return a
    t = np.arange(len(a)) / S
    # The string goes momentarily sharp at the nail, with a single, shallow release.
    rate = ratio((0.132 * w) * np.exp(-t / 0.034) - 0.021 * w * np.exp(-t / 0.13))
    src = np.cumsum(rate) - 1.0
    y = np.interp(src, np.arange(len(a)), a)
    # Moving the two contact points relative to the bridge changes the upper partials.
    line = np.arange(len(a))
    delay = (0.224 - 0.096 * w) * S / pitch(n)
    comb = y - np.interp(line - delay, line, y, left=0.0)
    body = filt(y, (126, 611), "band", 2)
    front = window(t, 0.147, 0.008)
    stops = window(t, t[-1] * 0.33, t[-1] * 0.85)
    bend = filt(comb, (440.0, 5940.0), "band", 1)
    v = y + w * ((0.67 * front + 0.044) * bend + 0.58 * body * window(t, 0.183, 0.013))
    v -= w * 0.558 * stops * filt(v, 1702.0, "high", 1)
    v *= 1.0 - 0.41 * w * stops * stops
    return equal(a, v)


def hammer(a, b, n, w):
    if w <= 0.0:
        return a
    if len(b) < len(a):
        b = np.pad(b, ((0, len(a) - len(b)), (0, 0)))
    b = equal(a, b[: len(a)])
    t = np.arange(len(a)) / S
    b0 = 0.23 + 0.22 * int(n > 57)
    # A single take of a less soft hammer has a different attack. Low notes keep
    # their original bass through the hammer noise. The two lifts do not click.
    loss = window(t, 0.018, 0.153)
    b1 = filt(b, (210 if n < 49 else 307, 5440.0), "band", 1)
    initial = window(t, 0.148, 0.011)
    press = w * initial * (0.735 if n < 68 else 0.617)
    y = a * (1.0 - press[:, None]) + b * press[:, None]
    y += b1 * (w * 0.243 * initial)[:, None]
    y += filt(y, [152, 741], "band", 2) * (0.386 * w * initial)[:, None]
    y *= (1.0 - 0.14 * w * loss * window(t, 0.017, 0.245))[:, None]
    return equal(a, y)


def strike(a, n, w):
    if w <= 0.0:
        return a
    t = np.arange(len(a)) / S
    v = a + 0.712 * w * window(t, 0.084, 0.004) * filt(a, (116, 772), "band", 1)
    v += 0.267 * w * window(t, 0.105, 0.017) * filt(a, 1281, "high", 1)
    return equal(a, v)
