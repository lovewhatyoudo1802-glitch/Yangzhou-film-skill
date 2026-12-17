"""照我還 — score by the water. A common fall of a tone followed by a tone, and a lower answer.
Felt and stopped guqin share a single tune. Four-beat groups breathe in the absence of a drum kit."""

from orchestra import *
from chamber import Chamber
from coda import silence
from closing import horizon
import touch
from edit import END, FPS, played, duration, cue, mark
from coda import session
import edit
from exposure import BARS, ACCENTS, END as ROLL_LENGTH
import os, sys
import csv, collections
import pyloudnorm as pyln

D = Path(os.environ.get("YZ_MIX", "cache/mix"))
D.mkdir(exist_ok=True, parents=True)


def normnote(x):
    a = x.mean(axis=1) if x.ndim > 1 else x
    v = np.sqrt(
        np.maximum(
            0,
            ndimage.uniform_filter1d(
                a[: min(len(a), int(S * 0.35))] ** 2, min(int(0.091 * S), len(a) // 2)
            ),
        )
    )
    k = max(np.percentile(v, 96), 1e-8)
    return x / k


def onenote(x, lo, hi):
    if x.ndim == 2:
        return np.column_stack([onenote(a, lo, hi) for a in x.T])
    return filt(filt(x, lo, "high", 2), hi, "low", 2)


def env(x, d, a, r, fall=0):
    t = np.arange(len(x)) / S
    h = adsr(t, max(0.0005, a), min(t[-1] * 0.73, r)) * np.exp(-t * fall)
    return x * (h if x.ndim == 1 else h[:, None])


@lru_cache(None)
def sample(root, level):
    stem = ["C", "D#", "F#", "A"][int(root % 12) // 3] + str(int(root) // 12 - 1) + "v" + str(level)
    f = Path("sources/piano/" + stem + ".flac")
    a, sr = sf.read(str(f), frames=4 * S)
    assert sr == S and a.ndim == 2 and len(a) > S
    start = round(0.015 * S) if root <= 48 else round(0.011 * S)
    a = a[max(0, start - round(0.011 * S)) :]
    a -= np.mean(a[:240], 0)
    return a


def soft_key(n, d, force, fixed=None):
    root = round(n / 3) * 3
    layer = 7 if force >= 0.555 and 45 <= root <= 78 else (4 if 36 <= root <= 96 else 1)
    if fixed is not None:
        layer = fixed
    a = sample(root, layer)
    ratio0 = ratio(n - root)
    y = soxr.resample(a[: int((d + 0.026) * ratio0 * S)], S * ratio0, S, "HQ")[: round(S * d)]
    # Felt voicing. Low-pass the hammer but retain the air above each note.
    cutoff = (5200 + force * 4710) if n >= 58 else (2740 + force * 3660)
    y = onenote(y, 36 if n <= 40 else 61, cutoff)
    mid = y.mean(1, keepdims=True)
    y = mid + (y - mid) * 0.74
    if n >= 53:
        y = 0.916 * y + 0.367 * onenote(y, 1230, 7860)
    y = env(y, d, 0.0031, min(0.78, d * 0.49), (0.87 if n < 46 else 0.98) / (1 + 0.34 * d))
    return normnote(y)


def normfield(x):
    v = np.sqrt(np.maximum(0, ndimage.uniform_filter1d(x * x, min(int(0.091 * S), len(x) // 2))))
    return x / max(np.percentile(v, 97.7), pk(x) / 5.6, 1e-8)


def stopped(g, n, d, b, choice):
    # Low positions on the five strings. The moving stop and the resonance end independently.
    p, src, x0, x1 = min((q for q in QINS if q[1] == 176266), key=lambda v: abs(v[0] - n))

    def port(t):
        return g.uniform(-0.02, 0.03) * window(t, 0.078, 0) + (
            0.023 * np.sin(t * TAU * 4.76) + b
        ) * window(t, 0.077, 0.235) * window(t, 0.854, 0.503)

    y = capture(src, x0 - 0.012, x1, ratio(n - p + g.uniform(-0.017, 0.017)), d, port)
    f0 = pitch(n)
    y = onenote(y, 47 if n < 43 else 81, 3010 + n * 5)
    y = 0.464 * y + 0.775 * filt(y, 884 if n >= 48 else 657, "low", 2)
    y = env(y, d, 0.0096, min(0.21, d * 0.392), 0.6)
    return normnote(y)


def sustain(n, d):
    # Unstruck string colours the decay while the damper is open.
    y = soft_key(n, min(3.15, max(2.86, d + 0.36)), 0.41)
    a = y[round(0.272 * S) : round(1.972 * S)]
    t = timing(d)
    u = 0.48 + 0.338 * np.sin(2 * np.pi * t / 2.22 - 1.74)
    # Use overlapped, forward-time segments. A reverse playback would invert the partials at the splice.
    w = np.zeros((len(t), 2))
    v = 0
    for i in range(5):
        k = round(0.436 * S * i)
        b = min(len(t) - k, round(0.94 * S))
        if b < 50:
            break
        z = round(S * (0.27 - 0.052 * i))
        w[k : k + b] += a[z : z + b] * np.sin(np.linspace(0, np.pi, b))[:, None] ** 2
    w = onenote(w, 65, 979)
    return w * adsr(t, 0.302, min(d * 0.544, 1.17))[:, None] / max(1e-5, np.sqrt(np.mean(w * w)) * 1.426)


def field(name, start, stop, rate=1.0, low=98, high=6500):
    x = capture("live/" + name + ".field", start, rate=rate, span=stop)
    return onenote(x, low, high)


class Arrangement(Chamber):
    def __init__(self):
        self.frames = END * 1920
        self.tracks = collections.defaultdict(lambda: np.zeros((self.frames, 2), dtype="f4"))
        self.events = []
        self.rng = np.random.default_rng(403)
        self.number = 0

    def insert(self, k, f, x, vol, pan=0, name="", recv=0.0, onset=None):
        if not len(x) or vol < 0.00001:
            return
        # Keep the original hammer, plectrum and breath in real time when the pulse changes.
        u = f if onset is None else onset
        t = played(u)
        f = t + (f - u)
        onset = t
        # Start the dry attack in the first exposed frame. The bow and flute may
        # breathe into it, then the audible hammer supplies the timing edge.
        trim = os.environ.get("YZ_ATTACK", "ink")
        if trim != "flat":
            j = round(t)
            marked = j in edit.starts or j in (
                18,
                27,
                30,
                36,
                66,
                90,
                119,
                135,
                148,
                175,
                209,
                215,
                222,
                244,
                249,
                253,
                256,
                266,
                276,
                282,
                321,
                345,
                407,
                515,
                551,
                575,
                625,
                631,
                647,
                664,
                680,
                703,
                729,
                742,
                790,
                798,
                804,
                809,
                818,
                823,
                828,
                832,
                836,
                840,
                843,
                846,
                850,
                854,
                864,
            )
            shift = 0.186 if k in ("felt", "qin", "pulse", "strings") and marked and t >= 42 else 0.0
            if k == "fx" and name in ("shell", "scissors"):
                shift = 0.145
            if t >= 600 and marked and k in ("air", "strings"):
                shift += 0.125
            if 850 < t < 852:
                shift = 0.046
            if t > 855:
                shift = 0.103 if k in ("felt", "qin") else 0.0
            f += shift
            onset += shift
            if k in ("felt", "qin", "air", "strings", "pulse") and t > 38:
                # Hold off the lower parts immediately before a cut. One legible attack
                # at each landmark, even when two upbeats intervene.
                main = 1.12 if k in ("air", "felt", "strings") else 1.062
                if min(abs(t - b) for b in edit.starts) < 1.035:
                    vol *= main if t < 782 else (1.173 if t < 852 else 1.0)
                elif not marked and 515 < t < 782:
                    vol *= 0.793 if k in ("qin", "pulse") else 0.897
                if t < 601 and k == "pulse" and not marked:
                    vol *= 0.838
        idx = int(round(f * 1920))
        if idx < 0:
            x = x[-idx:]
            idx = 0
        last = min(idx + len(x), self.frames)
        if last <= idx:
            return
        zone = slice(idx, last)
        gain = np.sqrt(np.array([1.0 - pan, 1.0 + pan]))
        if x.ndim == 1:
            x = x[:, None]
        v = x[: last - idx] * gain * vol
        self.tracks[k][zone] += v
        self.tracks["wet_" + ("fx" if k == "fx" else "music")][zone] += v * recv
        self.events.append(
            (round(max(0, onset), 2), round(max(0, onset) / FPS, 5), k, name, round(vol, 5))
        )

    def iv(self, f, n, level, d, pan=None):
        d = duration(f, d, 0.28)
        if pan is None:
            pan = np.clip((n - 53) / 92, -0.22, 0.22) + self.rng.uniform(-0.029, 0.029)
        t = f + self.rng.uniform(-0.08, 0.09) if f else f
        y = soft_key(n, d / FPS, level)
        w = touch.weight(f)
        if w and n < 94:
            root = round(n / 3) * 3
            if 36 <= root <= 93:
                hand = (12 if w > 0.833 and n < 69 else 10 if w > 0.535 else 7) if played(f) < 850 else 7
                y = touch.hammer(y, soft_key(n, d / FPS, level, hand), n, w)
        loudness = level * (0.064 if n < 46 else 0.063 if n < 59 else 0.064 if n < 70 else 0.047)
        self.insert("felt", t - 0.26, y, loudness, pan, "p" + str(n), 0.36 if n < 48 else 0.386, t)
        if n < 48 or n >= 69 or d > 35:
            rt = d / FPS + 0.757
            a = sustain(n, rt)
            self.insert(
                "felt",
                t - 0.17,
                a,
                loudness * (0.114 if n <= 48 else 0.133),
                -pan,
                "pedal" + str(n),
                0.62,
                t,
            )

    def q(self, f, n, l, d, b=0.0, k="open"):
        self.number += 1
        d = duration(f, d, 0.21)
        y = stopped(self.rng, n, d / FPS, b, self.number)
        y = touch.press(y, n, touch.weight(f))
        t = f + self.rng.uniform(-0.093, 0.098)
        self.insert("qin", t - 0.28, y, l * 0.0299, -0.135 + (n - 46) * 0.004, "q" + str(n), 0.267, t)

    def fl(self, f, n, d, v, *args):
        return super().fl(f, n, duration(f, d, 0.104), v, *args)

    def violin(self, f, n, d, v, *args):
        return super().violin(f, n, duration(f, d, 0.34), v, *args)

    def beat(self, f, n=0, vol=0.2, pan=0):
        # Body percussion. An almost pitchless fingertip on the underside of the instrument.
        se = self.rng
        freq = [78.2, 81.8, 74.4][n % 3]
        d = 0.312
        t = timing(d)
        acc = t * freq + (2.31 + se.random() * 0.07) * (1.0 - np.exp(-44 * t)) * 0.29
        m = np.sin(TAU * acc) * np.exp(-16.5 * t)
        m += 0.27 * np.sin(TAU * acc * 2.136) * np.exp(-26 * t)
        tap = filt(se.normal(size=len(t)), [212, 820], "band", 2) * 1.05 * np.exp(-59.0 * t)
        skin = filt(se.normal(size=len(t)), 4000) * np.exp(-101.0 * t)
        m += tap * 0.291 + skin * 0.089
        m = touch.strike(env(m, d, 0.0033, 0.12), n, touch.weight(f))
        self.insert("pulse", f - 0.063, normnote(m), vol * 0.105, pan, "body", 0.119, f)

    def wood(self, f, vol=0.24, pan=0.11):
        # A dry and slightly muffled click. Let its resonator ring for just one sixth of a second.
        t = timing(0.181)
        r = self.rng
        wave = filt(r.normal(size=len(t)), [558, 2410], "band") * np.exp(-t * 107) * 0.56
        for x, h, g in [(471, 45, 0.629), (729, 77, 0.268), (1353, 103, 0.296), (2271, 147, 0.192)]:
            wave += np.sin(TAU * x * r.uniform(0.968, 1.02) * t) * np.exp(-t * h) * g
        self.insert(
            "pulse", f, env(normnote(wave), 0.18, 0.0011, 0.035), vol * 0.043, pan, "wood", 0.127, f
        )


def score(a):
    # Strong notes form the same B A G E question on both sides of the turn.
    # The first motive has a gap on the third count. At the window, the gap is the entire measure.
    I = a.iv
    Q = a.q

    def play(k, rows):
        for v in rows:
            k(*v)

    # FIRST LEAF / boat, gates, green bamboo, fingers on wood
    play(
        I,
        [
            (1.54, 40, 0.51, 57),
            (1.63, 71, 0.64, 33),
            (16, 69, 0.475, 17),
            (28.1, 67, 0.43, 21),
            (48, 64, 0.633, 19),
            (64, 38, 0.384, 36),
            (80.08, 59, 0.41, 36),
            (96, 62, 0.53, 34),
            (112.08, 64, 0.53, 16),
            (128, 36, 0.435, 54),
            (136, 55, 0.26, 24),
            (152, 59, 0.48, 27),
            (160, 62, 0.54, 23),
            (192, 35, 0.424, 45),
            (207.86, 57, 0.46, 24),
            (224, 59, 0.465, 20),
            (239.88, 64, 0.621, 37),
        ],
    )
    play(
        Q,
        [
            (31.87, 52, 0.376, 16, 0.315),
            (48, 40, 0.455, 12),
            (71.8, 47, 0.53, 17, 0.3),
            (96, 43, 0.55, 14),
            (112, 52, 0.803, 15, -0.36),
            (136, 47, 0.492, 14),
            (159.8, 40, 0.64, 18),
            (176, 43, 0.425, 10, 0.19),
            (191.98, 47, 0.52, 23, -0.114),
            (223.87, 47, 0.52, 16, -0.14),
            (249.04, 50, 0.387, 9),
        ],
    )
    # SECOND LEAF / a channel opens. Space around the high note. Bar 8 stops to hear the shell.
    play(
        I,
        [
            (256, 40, 0.657, 62),
            (256.12, 71, 0.75, 25),
            (270, 69, 0.53, 22),
            (280.44, 67, 0.474, 28),
            (298, 64, 0.636, 36),
            (311.95, 36, 0.58, 54),
            (319, 55, 0.26, 21),
            (332.92, 59, 0.452, 17),
            (340, 62, 0.64, 28),
            (354, 64, 0.598, 29),
            (367.96, 38, 0.58, 41),
            (368.9, 69, 0.655, 27),
            (388.9, 67, 0.54, 23),
            (396, 64, 0.576, 24),
            (409.9, 62, 0.469, 17),
            (424, 33, 0.475, 36),
            (430.95, 57, 0.364, 19),
            (438, 59, 0.451, 15),
            (452, 64, 0.53, 20),
        ],
    )
    play(
        Q,
        [
            (277, 52, 0.396, 13),
            (291, 55, 0.487, 13),
            (312, 43, 0.675, 15),
            (326, 47, 0.535, 11),
            (340, 52, 0.53, 16, 0.15),
            (360.95, 50, 0.445, 12),
            (375, 45, 0.51, 9),
            (395.9, 47, 0.525, 12),
            (416.89, 50, 0.385, 10),
            (424, 45, 0.588, 14, -0.114),
            (445.04, 50, 0.424, 10),
            (455.5, 47, 0.36, 10),
        ],
    )
    # THIRD LEAF / home, then a departure. A small answer from a lower octave.
    play(
        I,
        [
            (480.21, 40, 0.555, 48),
            (481, 67, 0.696, 23),
            (497.94, 64, 0.45, 22),
            (504, 62, 0.47, 21),
            (515.95, 59, 0.51, 26),
            (528, 36, 0.495, 26),
            (528.47, 64, 0.519, 19),
            (600, 38, 0.55, 48),
            (612, 57, 0.38, 14),
            (623.91, 59, 0.62, 18),
            (636, 62, 0.54, 16),
            (648, 64, 0.665, 22),
            (660.05, 67, 0.46, 17),
        ],
    )
    play(
        Q,
        [
            (480, 52, 0.69, 15, 0.12),
            (492.1, 50, 0.567, 12),
            (504, 47, 0.454, 15),
            (528, 43, 0.598, 17, -0.163),
            (599.84, 47, 0.53, 10),
            (618, 50, 0.47, 11),
            (630, 45, 0.44, 11),
            (642, 47, 0.42, 11),
            (654, 52, 0.515, 12),
            (666, 55, 0.476, 13),
        ],
    )
    # FOURTH LEAF / the same figure contracts with the movement. No extra voices enter.
    play(
        I,
        [
            (672, 40, 0.68, 44),
            (672.08, 71, 0.763, 19),
            (687.05, 69, 0.551, 16),
            (697.01, 67, 0.49, 17),
            (702.2, 64, 0.63, 25),
            (712, 36, 0.54, 23),
            (732, 64, 0.598, 19),
            (747, 67, 0.526, 18),
        ],
    )
    play(
        Q,
        [
            (682, 47, 0.48, 11),
            (692, 52, 0.42, 12),
            (707, 50, 0.344, 10),
            (712.02, 43, 0.58, 14),
            (741.97, 52, 0.552, 12),
        ],
    )
    # Air enters in only three places before the run. It shares a note with the right hand.
    F = a.fl
    V = a.violin
    C = a.cello
    play(
        F,
        [
            (1.54, 83, 18, 0.0156, "w", -0.18),
            (16, 81, 12, 0.0127, "s"),
            (28.0, 79, 17, 0.0117, "w", -0.16),
            (256.38, 83, 16, 0.0179, "w", -0.126),
            (270, 81, 10, 0.013),
            (280.46, 79, 16, 0.0116, "w", -0.23),
            (298, 76, 24, 0.0198, "w", 0.0, True),
            (340, 74, 11, 0.012),
            (354, 76, 16, 0.0164, "w", -0.32),
            (368.76, 81, 15, 0.0138),
            (388.85, 79, 9, 0.0111),
            (396, 76, 16, 0.0108, "w"),
            (480.94, 79, 13, 0.014),
            (498, 76, 10, 0.0099),
        ],
    )
    # One staccato player takes the empty upbeats as the camera starts to speed up.
    play(
        V,
        [
            (48, 52, 17, 0.012, "c"),
            (96, 55, 14, 0.0125, "c"),
            (160, 52, 11, 0.011, "c"),
            (176, 55, 12, 0.0089, "c"),
            (256, 52, 16, 0.0168, "c"),
            (312, 48, 19, 0.0134, "c"),
            (368, 50, 14, 0.0134, "c"),
            (396, 55, 13, 0.0117, "c"),
            (480, 52, 13, 0.0155, "c"),
            (528, 48, 19, 0.0124, "c"),
            (600, 50, 16, 0.014, "c"),
            (624, 59, 9, 0.0114, "p"),
            (648, 52, 12, 0.0142, "c"),
            (660.11, 59, 9, 0.013, "p"),
        ],
    )
    # A long arc of unbroken steps. Durations contract from 10 to 4 frames.
    play(
        F,
        [
            (672, 83, 16, 0.022, "w", -0.094),
            (687, 81, 10, 0.0188),
            (697, 79, 11, 0.0164),
            (702, 76, 17, 0.019, "w", 0.12),
            (732, 76, 14, 0.0192, "w", -0.093),
            (746.9, 79, 9, 0.014),
        ],
    )
    play(
        V,
        [
            (672, 52, 17, 0.024, "c"),
            (682, 64, 12, 0.016),
            (692, 67, 11, 0.014),
            (702, 64, 14, 0.016),
            (712, 48, 17, 0.024, "c"),
            (732, 60, 13, 0.016),
            (742, 64, 13, 0.017),
        ],
    )
    play(
        I,
        [
            (752, 38, 0.636, 35),
            (752.75, 69, 0.692, 19),
            (770, 67, 0.56, 15),
            (786, 35, 0.519, 30),
            (786.11, 64, 0.563, 16),
            (800, 62, 0.556, 15),
            (814, 36, 0.571, 23),
            (814.16, 64, 0.547, 13),
            (826, 67, 0.552, 14),
            (838, 38, 0.582, 23),
            (838.1, 69, 0.628, 11),
            (848, 71, 0.662, 12),
            (856, 69, 0.568, 11),
            (864, 40, 0.597, 23),
            (864.08, 67, 0.519, 13),
            (873, 69, 0.59, 9),
            (881, 71, 0.53, 9),
            (887, 74, 0.556, 7),
            (892, 76, 0.525, 7),
        ],
    )
    play(
        Q,
        [
            (761, 45, 0.549, 11),
            (778, 50, 0.393, 11),
            (793, 47, 0.51, 13),
            (807, 50, 0.39, 11),
            (820, 43, 0.481, 11),
            (832, 47, 0.415, 10),
            (843, 50, 0.463, 10),
            (856, 47, 0.408, 9),
            (873, 52, 0.468, 9),
        ],
    )
    notes = [
        (752, 81),
        (770, 79),
        (786, 76),
        (800, 74),
        (814, 76),
        (826, 79),
        (838, 81),
        (848, 83),
        (856, 81),
        (864, 79),
        (873, 81),
        (881, 83),
        (887, 86),
        (892, 88),
    ]
    for i, (f, n) in enumerate(notes):
        dt = notes[i + 1][0] - f if i + 1 < len(notes) else 4
        vol = 0.0183 + 0.00038 * i
        if n > 83:
            vol *= 0.754
        F(f + 0.17, n, dt + 3, vol, "w" if dt > 14 else "s", -0.078 if dt > 14 else 0.0)
        V(f, n - 12, min(15, dt + 6), 0.016 + 0.00048 * i, "b", 0.273)
    for f, n in [
        (752, 50),
        (770, 57),
        (786, 47),
        (800, 54),
        (814, 48),
        (826, 55),
        (838, 50),
        (848, 57),
        (864, 52),
        (873, 59),
        (881, 52),
        (892, 59),
    ]:
        V(f, n, 14 if f < 840 else 11, 0.021 if f < 864 else 0.026, "c", -0.293)
    for i, (f, t, count) in enumerate(BARS):
        for j in range(count * 4):
            at = f + t * j
            if at < 46 or at in (64, 112, 722) or (452 < at < 480) or (528 < at < 600):
                continue
            u = at / ROLL_LENGTH
            if j % 4 in [0, 2]:
                a.beat(at, j % 3, (0.308 if j % 4 == 0 else 0.185) * (0.62 + 0.91 * u))
            elif at >= 642 or at in [112, 208, 298, 382, 438, 600]:
                a.wood(at, 0.17 + 0.074 * u)
            if at in [104, 160, 312, 480, 600, 672]:
                a.wood(at + t * 0.74, 0.135, -0.21)
    for f, g in [
        (48, 0.21),
        (128, 0.175),
        (256, 0.19),
        (340, 0.168),
        (396, 0.14),
        (624, 0.23),
        (702, 0.169),
    ]:
        a.wood(f, g, -0.09)
    for j, f in enumerate(ACCENTS[:20]):
        if j % 2 == 0:
            a.beat(f, j % 3, 0.319 if j % 4 else 0.423)
        else:
            a.wood(f, 0.196, -0.123)
    horizon(a, os.environ.get("YZ_CODA", "mist"))


def flow(a):
    """Early counterpoint. Re-articulate existing notes in the gaps between left and right hand."""
    old = a.rng
    a.rng = np.random.default_rng(4774)
    V, I, Q = a.violin, a.iv, a.q
    for t, n, d, v in [
        (48, 64, 9, 0.0075),
        (80, 59, 9, 0.0103),
        (96, 62, 10, 0.0117),
        (128, 48, 14, 0.0145),
        (143.95, 55, 10, 0.0169),
        (159.95, 59, 10, 0.0133),
        (175.96, 62, 8, 0.0137),
        (192.0, 47, 13, 0.0165),
        (208, 54, 10, 0.0116),
        (223.97, 59, 11, 0.0138),
        (240, 64, 12, 0.0122),
    ]:
        V(t, n, d, v, "c" if n < 56 else "p", 0.14)
    I(87.93, 62, 0.279, 11)
    Q(126.69, 47, 0.264, 7)
    I(143.93, 57, 0.485, 12)
    Q(168, 47, 0.266, 8)
    I(199.87, 55, 0.241, 10)
    Q(232, 52, 0.404, 10)
    for t, n in [
        (270, 59),
        (284, 64),
        (298, 67),
        (312, 60),
        (326, 55),
        (340, 59),
        (354, 64),
        (368, 62),
        (382, 57),
        (396, 59),
        (410, 62),
        (424, 57),
        (438, 59),
        (452, 64),
    ]:
        V(t, n, 11, 0.0108 + (t - 270) * 0.000025, "b", 0.17)
    Q(263.1, 47, 0.31, 10)
    I(305.0, 59, 0.381, 14)
    I(347, 67, 0.294, 11)
    Q(382, 50, 0.385, 10)
    for t, n in [(492, 59), (504, 55), (516, 50), (600, 62), (612, 57), (636, 62)]:
        V(t, n, 10, 0.0132, "p" if n >= 55 else "c", 0.22)
    a.rng = old


def inflections(a):
    # Several breaths on different scales, before the complete caesura in the carriage.
    # The pedal and space are left live when the player raises the hands.
    phrases = [
        (51.5, 59.2, 63.6, 64.1, 0.138),
        (114.6, 122.1, 125.4, 126.4, 0.214),
        (177.4, 184.0, 189.5, 191.5, 0.076),
    ]
    for start, low, hold, back, base in phrases:
        l, r = [round(played(t) * 1920) for t in (start, back)]
        v = np.arange(r - l) / 1920 + played(start)
        h = 1.0 - window(v, played(start), played(low)) + window(v, played(hold), played(back))
        for k, x in a.tracks.items():
            if k in ("fx", "wet_fx"):
                continue
            amt = 0.34 if k == "wet_music" else 0.84 if k == "qin" else 1.0
            x[l:r] *= (1.0 - (1.0 - h) * (1.0 - base) * amt)[:, None]
    # One legato breath at the doorway. A dry echo between the qin and the block.
    a.iv(37.9, 71, 0.273, 10)
    a.fl(48.07, 76, 16, 0.0137, "w", -0.075, True)
    a.iv(75.72, 55, 0.237, 8)
    a.iv(135.89, 64, 0.281, 9)
    a.iv(149.9, 62, 0.241, 8)
    a.iv(175.89, 71, 0.405, 13)
    a.iv(193.0, 59, 0.387, 20)
    a.q(204.0, 50, 0.325, 10, 0.027)
    import blossom

    blossom.relay(a)


def soundmarks(a):
    if os.environ.get("YZ_ATTACK", "ink") == "flat":
        return
    # The word groups almost form a song. Each second character carries a lighter touch.
    for j, n, vol, d in [(4.79, 59, 0.292, 8), (20.86, 57, 0.272, 7), (32.52, 55, 0.263, 7)]:
        a.violin(session(j), n, d, vol * 0.036, "p", -0.176)
    a.iv(session(4.81), 76, 0.184, 11)
    a.q(session(20.81), 57, 0.238, 8, 0.039)
    a.iv(session(32.47), 64, 0.218, 11)
    # Links inside the held shots. The overtones are quieter than the edit.
    a.iv(session(72.55), 62, 0.293, 12)
    a.iv(session(96.3), 71, 0.271, 10)
    a.q(session(135.52), 52, 0.321, 8, -0.047)
    a.iv(session(197.61), 64, 0.294, 13)
    a.iv(session(209.04), 67, 0.284, 10)
    a.iv(session(222.15), 59, 0.349, 10)
    a.violin(session(244.1), 69, 9, 0.015, "b", 0.12)
    # The move from the character to the shore is one extension of the question.
    a.iv(session(256.06), 50, 0.446, 28)
    a.iv(session(256.18), 71, 0.432, 14)
    a.violin(session(256.0), 62, 10, 0.0117, "b", 0.11)
    a.iv(session(265.98), 74, 0.537, 12)
    a.fl(session(266.04), 86, 9, 0.0116, "w", -0.064, True)
    a.violin(session(266.0), 74, 9, 0.0125, "b", -0.247)
    a.iv(session(271.1), 71, 0.276, 9)
    # A reflection on the peel as the paper lifts. Do not fill the silence at the window.
    a.iv(session(456.24), 76, 0.242, 14)
    a.q(session(560.96), 57, 0.336, 6, 0.021)
    a.iv(session(575.0), 76, 0.337, 8)
    a.iv(session(631.0), 67, 0.312, 9)
    a.iv(session(647.0), 64, 0.316, 10)
    a.iv(session(818.0), 79, 0.343, 8)
    # A small impression on the dry wood, held under the sustaining upper voice.
    # A restrained weight in the strong hand. Silence after these plucks
    # lets the finger press the string down as the pictures pass it.
    for j, n, l, d, b in [
        (66.0, 38, 0.326, 10, 0.061),
        (129.0, 45, 0.322, 8, 0.075),
        (187.0, 45, 0.47, 12, -0.054),
        (215.0, 52, 0.443, 11, 0.043),
        (227.0, 40, 0.443, 13, 0.07),
        (249.9, 55, 0.314, 7, -0.09),
        (276.0, 52, 0.453, 12, 0.058),
        (368.0, 50, 0.297, 9, 0.071),
        (530.0, 47, 0.306, 7, 0.054),
        (566.0, 52, 0.448, 10, -0.118),
        (638.0, 50, 0.349, 9, 0.054),
        (695.0, 48, 0.38, 8, -0.027),
        (750.0, 52, 0.437, 7, 0.091),
        (828.0, 47, 0.357, 6, 0.05),
        (836.0, 47, 0.341, 7, 0.09),
    ]:
        a.q(session(j), n, l, d, b)


def objects(a):
    def lay(t0, n, start, span, l, rate, pan=0.0, lp=5600, fb=0.08, tail=0.19):
        span = duration(t0, span * FPS, 0.077) / FPS
        y = field(n, start, span, rate, 144, lp)
        y = env(y, span, fb, tail)
        a.insert(
            "fx",
            t0,
            normfield(y),
            l * (0.202 if n == "river" else 0.462 if n == "pour" else 0.572),
            pan,
            n,
            0.114,
        )

    # One sound in the foreground per gesture.
    lay(0, "river", 2.26, 2.32, 0.0108, 0.876, -0.27, 3500, 0.11, 0.714)
    lay(20, "river", 14.61, 1.89, 0.0042, 0.947, 0.51, 3740, 0.551, 0.58)
    lay(44.87, "pages", 4.48, 0.71, 0.0037, 0.627, 0.32, 2350, 0.046, 0.34)
    lay(141.0, "pages", 0.933, 0.415, 0.0051, 0.644, -0.245, 4500, 0.032, 0.17)
    lay(session(250.14), "pages", 4.306, 1.03, 0.0056, 0.884, -0.19, 6420, 0.108, 0.328)
    lay(session(264.76), "pages", 2.502, 0.644, 0.0047, 0.951, 0.24, 4403, 0.031, 0.283)
    lay(session(201.3), "river", 8.075, 3.13, 0.0109, 0.92, 0.29, 3568, 0.344, 0.776)
    lay(session(301.0), "river", 31.92, 2.9, 0.0077, 0.953, -0.51, 5260, 0.47, 0.64)
    lay(408.94, "pour", 0.281, 1.127, 0.0109, 1.18, 0.107, 6340, 0.014, 0.241)
    # The shell ticks twice. The second sound is a cascade of tiny fractures, not a cymbal.
    r = a.rng

    def effect(f, w, v, tag, pan=-0.1):
        a.insert("fx", f, normfield(w), v, pan, tag, 0.141)

    t = timing(0.32)
    eq = 0.641 * np.sin(TAU * 392 * t) * np.exp(-26 * t) + 0.242 * np.sin(TAU * 461.6 * t) * np.exp(
        -20 * t
    )
    eq += 0.48 * np.sin(TAU * 1731 * t) * np.exp(-18 * t)
    effect(466.62, eq * adsr(t, 0.00165, 0.081), 0.0088, "porcelain")
    t = timing(0.287)
    x = np.zeros_like(t)
    for u, vol in [(0, 1.0), (0.032, 0.34), (0.036, 0.53), (0.079, 0.31), (0.103, 0.234), (0.171, 0.095)]:
        tw = timing(0.094)
        crack = (
            (
                filt(r.normal(size=len(tw)), [710, 6901], "band") * 0.95
                + 0.36 * np.sin(TAU * r.uniform(512, 2103) * tw)
            )
            * np.exp(-tw * 113.0)
            * adsr(tw, 0.00028, 0.054)
        )
        i = int(u * S)
        x[i : i + len(tw)] += crack * vol
    effect(472.08, x, 0.0127, "shell", 0.051)
    t = timing(0.22)
    y = np.sin(TAU * (374.0 * t + 346 * t * t + 0.382 * np.exp(-64 * t))) * np.exp(-20 * t)
    effect(478, y * adsr(t, 0.005, 0.084), 0.0058, "oil")
    lay(522, "pages", 6.685, 0.63, 0.0049, 1.017, 0.27, 4310, 0.071, 0.166)
    # Train wheels and the movement of the letter. Pitch of steel lies well below the melody.
    t = timing(duration(549.6, 2.928 * FPS) / FPS)
    n = filt(r.normal(size=len(t)), [143, 370], "band")
    n += 0.013 * np.sin(TAU * 164.81 * t * (1.02 - 0.00727 * t))
    effect(549.6, n * adsr(t, 0.421, 1.017), 0.00311, "depart", 0.23)
    t = timing(0.184)
    for j, f in enumerate([562, 579, 592, 600]):
        for off, amp in [(0.0, 0.0072), (3.06, 0.00318)]:
            h = 133 + j * 1.32 + off * 26
            y = (
                np.sin(TAU * t * h) * 0.582
                + 0.181 * np.sin(TAU * t * h * 2.031)
                + 0.58 * filt(r.normal(size=len(t)), [237, 1910], "band")
            )
            effect(f + off, y * np.exp(-27 * t) * adsr(t, 0.003, 0.056), amp, "wheels", -0.31 + j * 0.14)
    lay(669.1, "pages", 0.94, 0.53, 0.0085, 1.25, 0.13, 7670, 0.054, 0.18)
    t = timing(0.162)
    for f in (849, 857.4):
        snip = filt(r.normal(size=len(t)), [581, 5070], "band") + 0.39 * np.sin(TAU * t * 1793) * np.exp(
            -67 * t
        )
        effect(
            f,
            snip * adsr(t, 0.0031, 0.07) * np.exp(-24 * t),
            0.0082 if f == 849 else 0.0052,
            "scissors",
            -0.137,
        )
    lay(893.78, "pages", 4.53, 0.78, 0.00644, 1.136, -0.3, 5421, 0.046, 0.307)
    lay(919, "river", 24.16, 5.95, 0.0107, 0.974, -0.31, 4810, 0.57, 0.315)
    lay(session(832.0), "river", 11.964, 5.27, 0.0049, 0.907, 0.39, 4061, 0.76, 0.72)
    lay(session(862.0), "river", 3.693, 3.94, 0.00291, 0.964, -0.23, 3931, 0.447, 0.881)
    # Keep the diffuse lap from both ends of the canal in the last pedal.
    # No loop. Tame the nearest crests so that they cannot act as a new accent.
    tail = END - 72
    for pos, rate, side in [(9.067, 0.852, -0.656), (18.14, 0.879, 0.673)]:
        bed = field("river", pos, 3.237, rate, 207, 3910)
        t = np.arange(len(bed)) / S
        w = np.sqrt(ndimage.uniform_filter1d(bed**2, 10367).clip(min=1.0e-10))
        bed = np.tanh(0.56 * bed / np.maximum(w, np.percentile(w, 47)))
        bed *= window(t, 0.02, 1.37) * window(t, 3.229, 2.584)
        a.insert("fx", session(tail), bed, 0.00169, side, "shore", 0.21)


def afterimage(a):
    # The two strings that ring after the last lift. Excite only the strings in
    # tune with the note at the bridge, without applying a fade to the whole mix.
    rng = np.random.default_rng(48721)
    end = os.environ.get("YZ_CODA", "bow")
    f = 886.83
    for n, c, p in [
        (76, 0.00522, -0.097),
        (83, 0.00386, 0.17),
        (88, 0.00277, 0.13),
        (95, 0.00215, -0.14),
    ]:
        dur = 3.7
        y = soft_key(n, dur, 0.405, 4)
        # Let the existing soundboard radiate into the upper register. Slow pedal
        # release and the short high string have different decay rates.
        src = onenote(y, 360, 5320)
        dry = src[int(0.073 * S) : int(3.07 * S)]
        t = np.arange(len(dry)) / S
        wet = np.copy(dry)
        for ch in range(2):
            wet[:, ch] += (
                np.interp(
                    np.arange(len(dry)) * ratio(0.031 if not ch else -0.028),
                    np.arange(len(dry)),
                    dry[:, ch],
                )
                * 0.412
            )
        wet *= window(t, 0.0, 0.57)[:, None]
        breathe = np.sqrt(ndimage.uniform_filter1d(wet.mean(1) ** 2, 7119).clip(min=1e-9))
        wet = wet / np.maximum(breathe, np.max(breathe) * 0.177)[:, None]
        env0 = (
            window(t, 0.0, 0.607)
            * np.exp(-0.262 * t)
            * (1.0 - 0.522 * window(t, 1.48, 3.19))
            * window(t, 3.325, 2.245)
        )
        wet *= env0[:, None]
        a.insert("felt", session(f), wet, c, p, "open" + str(n), 0.659)


def flat(z):
    return np.max(abs(z), axis=1)


def space(x, seconds, vol, pre=0.012):
    room = np.empty_like(x)
    for i in range(2):
        ir = mono_ir(seconds + 0.18, 311 + i, seconds, 186, 4880)
        ir *= 0.871
        for t, v in [(0.017, 0.142), (0.029, -0.113), (0.055, 0.061), (0.086, 0.076)]:
            ir[round(S * (t + pre + i * 0.0031))] += v
        ir = np.pad(ir, (round(S * pre), 0))
        room[:, i] = (
            vol
            * fftconvolve(x[:, i] * 0.857 + x[:, 1 - i] * 0.143, ir.astype("f"), mode="full")[: len(x)]
        )
    return room


def master(x, name, target=-16.4):
    s = pyln.Meter(S)
    y = onenote(x, 31, 15400)
    y -= onenote(x, 118, 311) * 0.028
    y += onenote(x, 1610, 7890) * 0.219
    t = np.arange(len(y)) / S
    y *= adsr(t, 0.014, 0.075)[:, None]
    # Leave unoccupied intervals alone; the quietest moments are part of the music.
    peak = flat(y).reshape(-1, 48).max(1)
    comp = ndimage.maximum_filter1d(peak, 171, origin=25)
    comp = ndimage.gaussian_filter1d(np.maximum(comp, 0.224), 25)
    gain = (0.224 / comp) ** 0.356
    y *= np.interp(t, np.arange(len(gain)) * 0.001, gain)[:, None]
    l = s.integrated_loudness(y)
    g = 10 ** ((target - l) / 20)
    for j in range(4):
        x = y * g
        pk0 = flat(x).reshape(-1, 48).max(1)
        r0 = ndimage.gaussian_filter1d(
            np.minimum(1.0, 0.78 / np.maximum(ndimage.maximum_filter1d(pk0, 60, origin=11), 1e-9)), 8.56
        )
        x *= np.interp(t, np.arange(len(r0)) * 0.001, r0)[:, None]
        x = 0.951 * np.tanh(x / 0.951)
        l = s.integrated_loudness(x)
        g *= 10 ** ((target - l) / 20)
        if abs(l - target) < 0.031:
            break
    tp = 20 * np.log10(pk(soxr.resample(x, S, 4 * S, "VHQ")))
    print(name, round(l, 3), "LUFS", round(tp, 3), "dBTP", round(np.corrcoef(x.T)[1, 0], 3), flush=True)
    print(
        "1s",
        np.round([20 * np.log10(rms(a)) for a in np.array_split(x, 36)]).astype(int).tolist(),
        flush=True,
    )
    sf.write(D / (name + ".wav"), x, S, subtype="PCM_24")


def mix(a):
    for z in ["felt", "qin", "pulse", "fx", "air", "strings"]:
        t = a.tracks[z]
        print(z, sum(e[2] == z for e in a.events), round(20 * np.log10(rms(t)), 2), round(pk(t), 3))
    tails = space(a.tracks["wet_music"], 2.21, 0.763, 0.012)
    far = space(a.tracks["wet_fx"], 0.973, 0.61)
    tracks = a.tracks
    # Retain the recorded reverb separately, leaving the score available without foley.
    z = tracks["felt"] + tracks["qin"] + tracks["pulse"] + tracks["air"] + tracks["strings"] + tails
    f = tracks["fx"] + far
    master(z, "music", -16.35)
    master(z + f, "film", -16.23)
    for k, y in list(tracks.items()) + [("hall", tails), ("room", far)]:
        if not k.startswith("wet_"):
            sf.write(D / (k + ".wav"), y, S, subtype="FLOAT")
    with (D / "events.csv").open("w", encoding="utf-8", newline="") as h:
        w = csv.writer(h)
        w.writerow(["frame", "time_s", "part", "note", "volume"])
        w.writerows(sorted(a.events))
