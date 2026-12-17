"""試剪03 | 一水間. Retain both voices. A single shared pulse, articulated by hand.
In this file f is a picture frame, duration is also in frames, n a sounding MIDI pitch.
The score is written first in film time. Each instrument keeps its own physical lead-in.
"""

from player16 import *
import silk16, chase16, sys
from inspect import signature
from dataclasses import dataclass
from scipy.interpolate import PchipInterpolator


class Sketch:
    def __init__(self, *args):
        self.setup = args
        self.parts = []

    def put(self, k, f, n, d, l, bend=0.0, pan=None, wet=None, alt=0, lag=0.0):
        self.parts.append((k, f, n, d, l, bend, pan, wet, alt, lag))

    seq = Score.seq


def lines(tag):
    m = silk16 if tag == "B" else chase16
    prev = m.Score
    try:
        m.Score = Sketch
        w = m.compose(tag)
    finally:
        m.Score = prev
    return w


def norm57(x):
    return x / max(1.0e-8, power(x, 0.055), peak(x) / 3.92)


def pull(n, p, f, g, voice):
    # Down-bearing changes both the rate and the strength of the initial pitch excursion.
    # A short, pitched impulse. Support the fundamental with real nail/string contact
    # and the more audible second/third modes. No drum loop or sample of a full performance.
    length = (0.235 + 0.105 * p) if f < 696 or f >= 920 else (0.203 + 0.06 * p)
    t = np.arange(round(S * length)) / S
    root = n - 12 if n >= 46 else n
    if root < 34:
        root += 12
    ff = pitch(root)
    # Lift the colour of the strike without moving a single pitched release.
    # The flex at the nail is 3–6 ms long, higher modes take the light.
    lift = np.interp(
        f,
        [71, 128, 220, 292, 504, 600, 764, 874, 930, 952],
        [0.53, 0.68, 0.78, 0.94, 0.70, 1.0, 0.95, 0.89, 0.94, 0.31],
    )
    w = 1.0 if voice == "B" else 0.913
    touch = 0.0034 + 0.0023 * (1.0 - p)

    def onset1(tau):
        return (1.0 - np.exp(-t / tau)) ** 1.54

    u = (
        t
        + (0.00102 + 0.00278 * p + 0.000276 * lift) * (1.0 - np.exp(-93.0 * t))
        + 0.00026 * (1.0 - np.exp(-19.0 * t))
    )
    phi = TAU * ff * u
    stack = (
        (1.13 * np.sin(phi - 0.028) + 0.105 * np.sin(phi * 1.009 + 0.207))
        * onset1(0.0061)
        * np.exp(-t * (19.45 - 5.2 * p))
    )
    stack += (
        (0.819 + 0.090 * lift)
        * np.sin(2.002 * phi + 0.248)
        * onset1(0.0031)
        * np.exp(-t * (24.8 - 4.4 * p))
    )
    stack += (
        (0.574 + 0.158 * lift)
        * np.sin(3.005 * phi - 0.58)
        * onset1(0.0025)
        * np.exp(-t * (28.93 - 3.6 * p))
    )
    stack += (
        (0.17 + 0.091 * lift)
        * np.sin(4.019 * phi - 0.09)
        * onset1(0.0018)
        * np.exp(-t * (27.3 - 5.6 * p))
    )
    stack += (0.174 + 0.043 * lift) * np.sin(5.027 * phi + 0.22) * onset1(0.0018) * np.exp(-t * 47.5)
    # Wider upper modes radiate briefly on impact, followed by the pitched bed.
    knock = 0.0
    for m, h, z in [
        (112, 0.57, 26.1),
        (173, 0.653, 33.0),
        (314, 0.49, 39.0),
        (399, 0.31, 54.0),
        (733, 0.192, 76.0),
        (1194, 0.162, 92.0),
        (2111, 0.081, 109.0),
    ]:
        src = (
            m
            * (1.0 + (0.032 if m <= 180 else 0.059) * lift)
            * (0.883 + 0.117 * ff / 85)
            * g.uniform(0.978, 1.016)
        )
        knock += (
            np.sin(
                TAU * src * (t + (0.00057 + 0.00033 * p) * (1.0 - np.exp(-192.0 * t)))
                + g.normal(0, 0.173)
            )
            * np.exp(-z * t)
            * h
        )
    knock *= onset1(0.00109)
    nail = body.thumb(n, min(0.984, p), g, True)
    nail = clean(nail, 227, 6405)[: len(t)]
    nail = np.pad(nail, (0, len(t) - len(nail))) * np.exp(-t * (19.0 - 3.0 * p))
    knuckle = body.board(n, 0.741 * p, g, False)
    knuckle = clean(knuckle, 163, 3048)[: len(t)]
    knuckle = np.pad(knuckle, (0, len(t) - len(knuckle))) * np.exp(-t * 3.9)
    # The pressure wave develops underneath the fingernail, giving a small rounded second lobe.
    x = (
        0.986 * norm57(stack)
        + (0.592 + 0.036 * lift) * norm57(knock)
        + w * (0.221 + 0.151 * p + 0.053 * lift) * norm57(nail)
        + 0.453 * norm57(knuckle)
    )
    x = clean(np.tanh(x * 0.529) + x * 0.237, 36.0, 6940)
    x *= adsr(t, 0.001, min(0.107, length * 0.43))
    return norm57(x)


def edge_weights(f):
    # Energy of the gesture, grouped in phrases. 0..72 stays a clear, unaccompanied melody.
    if f < 71:
        return 0.0
    return np.interp(
        f,
        [
            72,
            100,
            155,
            181,
            246,
            292,
            324,
            384,
            408,
            468,
            505,
            546,
            582,
            600,
            636,
            684,
            700,
            732,
            764,
            812,
            844,
            874,
            901,
            919,
            930,
            941,
            952,
            963,
        ],
        [
            0.713,
            0.707,
            0.758,
            0.782,
            0.842,
            0.839,
            0.836,
            0.811,
            0.843,
            0.82,
            0.69,
            0.881,
            0.91,
            0.969,
            0.855,
            0.844,
            0.851,
            0.937,
            0.997,
            0.911,
            0.95,
            0.936,
            0.966,
            0.84,
            1.02,
            0.71,
            0.538,
            0.0,
        ],
    )


def articulation(a, v, roots, factor=1.0):
    pad = a.tracks["pressure"]
    shift = 0.000465
    lift = np.zeros(len(pad))
    attack = np.zeros(len(pad))
    bodyenv = np.zeros(len(pad))
    # Match each pulse with the actual bass onset. Flip only the low resonance if it would
    # cancel the note. The transient and the nail retain a consistent characteristic edge.
    line = sum(
        a.tracks[k][:, 0] for k in ("low", "vc", "qin", "bow", "bowlong", "pl", "zheng") if k in a.tracks
    )
    bass = clean(line, 45.0, 168.0)
    for f, (n, w) in sorted(roots.items()):
        p = edge_weights(f) * (w / 65) ** 0.89
        if p <= 0:
            continue
        g = np.random.default_rng(int(884 + f * 331 + n))
        s0 = round((f + 0.107) * HOP)
        x = pull(n, p, f, g, v)
        head = x[: int(S * 0.114)]
        pedal = clean(head, 45.0, 168.0)
        acc = bass[s0 : s0 + len(head)]
        fn = np.dot(acc, pedal) / (1.0e-10 + np.linalg.norm(acc) * np.linalg.norm(pedal))
        if fn < -0.23:
            x *= -1.0
        m = min(len(pad) - s0, len(x))
        x = x[:m]
        v0 = (
            factor
            * (119 if v == "B" else 110)
            * shift
            * p
            * (
                1.0
                + 0.037
                * (f in (181, 220, 246, 259, 272, 348, 564, 600, 684, 700, 732, 764, 844, 854, 910, 930))
            )
        )
        if f in (
            72,
            128,
            181,
            246,
            324,
            372,
            396,
            444,
            546,
            564,
            582,
            600,
            636,
            684,
            700,
            732,
            764,
            804,
            844,
            874,
            910,
            930,
        ):
            v0 *= 1.167
        if f in (555, 573, 591, 609, 648, 723, 728, 740, 756, 772, 941, 952):
            v0 *= 0.894
        offset = round(0.00059 * S)
        ps = np.stack([x, x * 0.996 + np.pad(x, (offset, 0))[:m] * 0.004], 1) * (v0)
        pad[s0 : s0 + m] += ps
        a.wet[s0 : s0 + m] += ps * 0.049
        a.table.append(
            [f, "pressure", n, round(m / HOP, 4), round(v0 / shift, 3), 0.0, round(s0 / HOP, 3), 0.0]
        )
        first = max(0, s0 - int(S * 0.102))
        last = min(len(pad), s0 + int(S * 0.242))
        span = slice(first, last)
        t = (np.arange(first, last) - s0) / S
        lift[span] = np.maximum(
            lift[span], window(t, -0.072, -0.021) * window(t, 0.003, -0.008) * min(1.0, p * 1.16)
        )
        attack[span] = np.maximum(
            attack[span], window(t, -0.005, 0.001) * np.exp(-np.maximum(t - 0.004, 0) * 39.0) * p
        )
        bodyenv[span] = np.maximum(
            bodyenv[span], window(t, -0.003, 0.014) * np.exp(-np.maximum(t - 0.033, 0) * 16.8) * p
        )
    # Let go of the previous note before striking. Emphasise the upper partials of the very
    # same recorded note, rather than stacking frequent independent percussive clicks.
    for k, z in a.tracks.items():
        if k == "pressure":
            continue
        z *= 1.0 - (0.266 if k in ("low", "bowlong", "air", "reed") else 0.35) * lift[:, None]
        if k in ("vc", "bow", "zheng", "pl", "qin", "yang"):
            z += clean(z, 590, 5320) * (0.569 * attack[:, None])
            z += clean(z, 109, 621) * (0.269 * bodyenv[:, None])
    a.wet *= 1.0 - 0.271 * lift[:, None]
    for k in ("zheng", "pl", "bow", "vc", "bowlong", "air", "reed"):
        if k not in a.tracks:
            continue
        z = a.tracks[k]
        # Register and articulation follow the arc of the long shot. Release inside the last chord.
        tail = z[HOP * 824 :]
        t = np.arange(len(tail)) / HOP + 824.0
        if k in ("zheng", "reed"):
            tail -= clean(tail, 1874, 7840) * (0.41 * window(t, 844.0, 877.0))[:, None]
        if k == "bowlong":
            tail *= np.interp(
                t,
                [824, 914, 942, 953, 968, 986, 1004, 1020],
                [1.0, 1.0, 1.05, 1.14, 1.0, 0.59, 0.14, 0.0],
            )[:, None]
        if k in ("air", "reed"):
            tail *= np.interp(
                t,
                [824, 915, 947, 959, 971, 990, 1012, 1020],
                [1.0, 1.0, 1.0, 0.998, 0.804, 0.45, 0.071, 0.0],
            )[:, None]


def answerB(a, roots):
    # Re-enter the five notes of D. The long arc in the flute crosses the fast right hand.
    pulse = [854, 864, 874, 883, 892, 901, 910, 919, 930, 941, 952]
    for f, (n, w) in zip(
        pulse,
        [
            (50, 58),
            (41, 50),
            (43, 64),
            (45, 64),
            (41, 57),
            (48, 58),
            (46, 66),
            (48, 52),
            (50, 73),
            (45, 42),
            (50, 45),
        ],
    ):
        roots[f] = n, w
    # Do not change both hands into the high register together. Draw one step of the long
    # arch out of each of the preceding phrases. The melody passes between reed and zheng.
    a.seq(
        "zheng",
        [
            (854, 69, 11.8, 82),
            (859, 65, 6.86, 45),
            (864, 72, 11.6, 81),
            (869, 69, 7.6, 47),
            (874, 74, 11.3, 78),
            (878.5, 67, 6.7, 51),
            (883, 77, 11.38, 77),
            (887.5, 69, 6.2, 50),
            (892, 72, 10.1, 81),
            (896.5, 69, 6.22, 51),
            (901, 67, 10.3, 85),
            (905.5, 72, 7.2, 55),
            (910, 74, 11.3, 86),
            (914.5, 70, 6.84, 52),
            (919, 79, 10.61, 72),
            (922.54, 72, 7.01, 42),
            (926.4, 77, 6.98, 48),
            (930, 81, 15.4, 72),
            (935.5, 74, 10.1, 49),
            (941, 84, 14.8, 58),
            (946.5, 81, 9.11, 37),
            (952, 86, 47.1, 53),
            (963, 81, 36.41, 19),
        ],
        pan=0.099,
    )
    a.seq(
        "reed",
        [
            (854, 74, 10.75, 58),
            (864, 77, 11.9, 56),
            (874, 79, 10.6, 59),
            (883, 81, 17.82, 59),
            (901, 79, 10.2, 54),
            (910, 77, 10.8, 56),
            (919, 79, 12.7, 56),
            (930, 81, 13.1, 58),
            (941, 84, 12.72, 49),
            (952, 86, 41.89, 44),
        ],
    )
    a.seq(
        "yang",
        [
            (854, 65, 10.8, 37),
            (864, 69, 9.2, 36),
            (874, 62, 9.5, 41),
            (883, 65, 11.3, 41),
            (892, 60, 10.0, 35),
            (901, 64, 9.8, 39),
            (910, 62, 10.3, 37),
            (919, 67, 12.9, 33),
            (930, 69, 15.5, 42),
            (941, 69, 14.3, 32),
            (952, 74, 39.0, 34),
            (963, 81, 38.0, 16),
        ],
    )
    a.seq(
        "qin",
        [
            (854, 50, 11.7, 42),
            (864, 41, 12.0, 38),
            (874, 43, 10.9, 42),
            (883, 45, 11.6, 46),
            (892, 41, 10.84, 37),
            (901, 48, 12.0, 38),
            (910, 46, 12.4, 42),
            (919, 48, 13.0, 44),
            (930, 50, 23.0, 48),
            (941, 57, 18.0, 32),
            (952, 50, 35.0, 36),
        ],
    )
    a.seq(
        "low",
        [
            (854, 38, 11.0, 33),
            (864, 41, 9.0, 28),
            (874, 43, 10.0, 37),
            (883, 33, 10.0, 31),
            (892, 41, 10.0, 29),
            (901, 36, 10.0, 34),
            (910, 34, 11.0, 35),
            (919, 36, 11.1, 35),
            (930, 38, 27.5, 41),
            (952, 38, 25.6, 31),
        ],
    )
    a.seq(
        "bowlong",
        [
            (852.3, 50, 19.7, 39),
            (870, 43, 17.3, 38),
            (880, 45, 18.3, 42),
            (897, 48, 14.0, 42),
            (907, 46, 14.7, 38),
            (917, 48, 13.0, 40),
            (926.58, 38, 66, 51),
            (929.17, 57, 71.0, 32),
            (939.8, 62, 66.0, 36),
            (950.58, 69, 55.0, 29),
        ],
    )
    a.seq(
        "drop",
        [
            (874, 86, 15.0, 19),
            (901, 84, 12.0, 15),
            (930, 81, 21.0, 19),
            (952, 86, 35.0, 20),
            (963, 93, 32.0, 12),
        ],
    )
    a.seq("click", [(864, 62, 6.0, 12), (883, 57, 4.0, 13), (910, 62, 5.0, 11), (919, 60, 6.0, 10)])


def answerC(a, roots):
    # B–D–F#–A is answered by F#–A–B–D above it. The second flight exhausts itself on B.
    # f   ground  voice   dyad  plucked  pressure  bow  cello  pluck
    bars = [
        (854, 42, 78, 69, 66, 61, 60, 62, 45),
        (864, 45, 81, 64, 69, 54, 54, 54, 43),
        (874, 47, 83, 66, 71, 66, 59, 66, 49),
        (883, 50, 86, 69, 74, 62, 55, 57, 47),
        (892, 43, 83, 67, 71, 60, 57, 64, 45),
        (901, 40, 81, 64, 67, 58, 54, 56, 43),
        (910, 42, 78, 61, 66, 63, 60, 66, 45),
        (919, 45, 76, 64, 69, 56, 53, 57, 47),
        (930, 47, 78, 62, 66, 72, 60, 73, 52),
        (941, 47, 81, 66, 71, 44, 51, 55, 39),
        (952, 47, 83, 66, 71, 44, 47, 44, 42),
    ]
    for idx, (f, n, m, b, p, w, lb, lv, lp) in enumerate(bars):
        d = 10.67 if f < 874 else 9.8 if f < 919 else 12.72 if f < 952 else 20.6
        roots[f] = n, w
        a.put("bow", f, b, d, lb)
        a.put("pl", f, p, d + 0.61, lp)
        a.put("vc", f, n if f < 941 else 54 if f == 941 else 47, d + 0.43, lv)
        a.put("qin", f, n if f != 941 else 54, d + 2.6, 29 if f < 941 else 24)
        if f != 941:
            a.put("low", f, n - 12 if n > 42 else n, d if f < 930 else 23.6, lv * 0.723)
    a.seq(
        "fl",
        [
            (854, 78, 10.67, 76),
            (864, 81, 11.3, 76),
            (874, 83, 10.0, 77),
            (883, 86, 10.69, 71),
            (892, 83, 9.0, 74),
            (901, 81, 9.76, 72),
            (910, 78, 10.4, 75),
            (919, 76, 11.76, 71),
            (930, 78, 13.0, 78),
        ],
    )
    a.seq("air", [(941, 81, 11.6, 64), (952, 83, 46.6, 63)], pan=0.102)
    a.seq(
        "bow",
        [
            (859, 73, 6.2, 38),
            (869, 61, 6.4, 35),
            (878.5, 62, 6.8, 40),
            (887.5, 66, 6.8, 37),
            (896.5, 62, 6.5, 36),
            (905.5, 59, 6.6, 34),
            (914.5, 66, 6.3, 36),
            (924.5, 61, 7.7, 31),
            (935.5, 59, 8.1, 34),
            (944.62, 62, 6.95, 26),
            (948.23, 66, 6.87, 32),
        ],
    )
    a.seq(
        "bowlong",
        [
            (852.4, 61, 20.0, 32),
            (871, 59, 24.0, 34),
            (879, 66, 18.4, 29),
            (890, 55, 19.0, 36),
            (907.1, 54, 18.0, 37),
            (916.7, 57, 13.7, 31),
            (926.94, 47, 73.0, 42),
            (930.0, 66, 69.0, 34),
            (939.2, 71, 64.0, 29),
            (949.17, 74, 56.8, 33),
        ],
    )
    a.seq(
        "drop",
        [
            (874, 90, 16.0, 16),
            (892, 95, 13.0, 14),
            (910, 90, 12.0, 13),
            (930, 90, 23.0, 19),
            (952, 95, 37.0, 19),
            (963, 90, 37.0, 13),
        ],
    )
    a.seq("pl", [(963, 78, 31.2, 15)], pan=-0.083, wet=0.255)


def sit(a, v):
    # In the first verse there is only the breath or a single string. Shape the transients
    # of its own harmonics, including after the bar of silence. No extra percussion.
    for k in ("zheng",) if v == "B" else ("fl", "air"):
        if k not in a.tracks:
            continue
        z = a.tracks[k][: HOP * 72]
        t = np.arange(len(z)) / SR
        push = t * 0.0
        for f, wt in zip(first, (0.695, 0.254, 0.881, 0.382, 0.928, 0.512, 0.814)):
            r = t - f * 0.04 - 0.005
            push += wt * window(r, -0.009, 0.012) * np.exp(-np.maximum(0.0, r - 0.012) * 31)
        lo = clean(z, 251, 891)
        hi = clean(z, 1190, 4364)
        z += push[:, None] * (0.38 * lo + 0.36 * hi + 0.057 * z)
    # Wood and string lose tension with the last release. Let a small part of the direct
    # energy return from the opposite bank between the high note and the brush seal.
    for k in ("zheng", "yang", "reed") if v == "B" else ("fl", "air", "pl", "bow"):
        if not k in a.tracks:
            continue
        z = a.tracks[k][HOP * 880 :]
        t = np.arange(len(z)) / HOP + 880.0
        if k in ("zheng", "yang", "fl", "air"):
            z -= 0.111 * window(t, 930.0, 962.0)[:, None] * clean(z, 2247, 8204)
        if k in ("zheng", "air", "reed"):
            a.wet[HOP * 880 :] += z * window(t, 921.0, 963.0)[:, None] * 0.156


def make(v="B", suffix="", pressure=1.158, keep=False):
    b = lines(v)
    a = Score(v + suffix, *b.setup[1:])
    roots = {}
    for k, f, n, d, l, bend, pan, wet, alt, lag in b.parts:
        if f >= 852:
            continue
        if k in ("board", "hand"):
            if k == "board":
                roots[f] = (n, l)
            continue
        if k == "low":
            l *= 0.769
        if k == "click" and f >= 555:
            l *= 0.788
        if k == "zheng" and f == 612:
            f = 609
            d = 10.0
            l *= 1.23
        if k == "drop" and f == 612:
            if n == 83:
                continue
            f = 609
        if k in ("zheng", "vc", "qin", "bow", "pl", "yang") and f >= 72:
            lag -= 0.067
        if k in ("reed", "air", "fl") and f >= 72:
            lag -= 0.03
        a.put(k, f, n, d, l, bend, pan, wet, alt, lag)
    # Interstitial motions, quiet answers to the previous full beats.
    if v == "B":
        roots.update(
            {
                609: (50, 34),
                618: (45, 47),
                648: (48, 38),
                723: (45, 22),
                728: (48, 18),
                740: (41, 37),
                756: (48, 31),
                772: (45, 34),
            }
        )
        answerB(a, roots)
        gain = 0.941
        envelope = [
            (0, 1.122),
            (72, 1.063),
            (181, 1.03),
            (324, 1.04),
            (490, 0.996),
            (640, 1.03),
            (812, 1.03),
            (887, 1.016),
            (930, 1.0),
            (952, 0.972),
            (980, 1.02),
            (1019, 1.17),
        ]
    else:
        roots.update(
            {
                609: (40, 39),
                618: (50, 47),
                648: (45, 34),
                723: (42, 25),
                728: (40, 20),
                740: (43, 39),
                756: (45, 32),
                772: (42, 35),
            }
        )
        answerC(a, roots)
        gain = 1.11
        envelope = [
            (0, 1.096),
            (70, 1.083),
            (120, 1.035),
            (248, 1.038),
            (350, 1.023),
            (448, 1.019),
            (504, 1.0),
            (735, 1.022),
            (762, 0.996),
            (877, 1.0),
            (894, 1.016),
            (930, 1.01),
            (960, 1.005),
            (989, 1.08),
            (1019, 1.15),
        ]
    articulation(a, v, roots, pressure)
    sit(a, v)
    a.finish(gain, envelope, keep)
