"""One rising phrase. New notes at the centre break and the last page.
The bridge and the paper must be felt as a single upbeat to the skyline."""

import os, numpy as np
from edit import *


def session(t):
    # Find the exposure-sheet coordinate of an accent composed on the new clock.
    k = max(0, bisect_right([v[1] for v in BEAT], t) - 1)
    old, now, slope = BEAT[k]
    return old + (t - now) / slope


def silence(a):
    from orchestra import S, TAU, timing, filt, adsr

    # The carriages, breath and the rails are the only sounds that survive this caesura.
    for k, x in a.tracks.items():
        if k in ("fx", "wet_fx"):
            continue
        p0 = round(played(535) * 1920)
        p1 = round(played(550) * 1920)
        x[p0:p1] *= (np.cos(np.linspace(0, np.pi / 2, p1 - p0)) ** 1.55)[:, None]
        x[p1 : round(played(589) * 1920)] = 0.0
    # Drop the last soft reflection before the second tap.
    a.wood(562, 0.193, -0.21)
    a.beat(562, 2, 0.174, -0.31)
    a.beat(579.05, 0, 0.292, 0.11)
    a.wood(582.54, 0.163, 0.17)
    a.beat(592, 1, 0.252, 0.164)
    a.wood(596.7, 0.19, 0.08)
    a.q(593.79, 47, 0.447, 8, 0.203)
    a.violin(594, 59, 8, 0.0127, "p", 0.157)
    # Wheel pickup and resonating silk at the same speed as the track beneath us.
    a.iv(605.91, 50, 0.33, 10)
    a.violin(606.04, 57, 8, 0.0121, "b", 0.156)
    a.violin(618, 62, 9, 0.0132, "b", 0.12)
    a.violin(630, 64, 9, 0.0138, "b", 0.08)
    a.violin(642, 62, 9, 0.0132, "b", 0.04)
    a.violin(654, 59, 9, 0.0128, "b", 0.097)
    a.violin(666, 67, 11, 0.0164, "b", 0.129)


def horizon(a, style):
    # Write one seamless 68-frame anacrusis, over three bass notes. No repetition after the resolution.
    seat = cue("paper")
    strike = cue("dusk")
    assert strike - seat == 68
    t = lambda j: session(seat + j)
    I, Q, V, F, C = a.iv, a.q, a.violin, a.fl, a.cello

    def piano(j, n, amp, d):
        I(t(j), n, amp, d * (1 if j < 32 else 1.207 if j < 68 else 1.544))

    def wind(j, n, d, v, long=False, legato=False):
        F(
            t(j),
            n,
            d * (1 if j < 32 else 1.306 if j < 68 else 1.714),
            v,
            "w" if long else "s",
            -0.118 if long and not legato else 0.0,
            legato,
        )

    def strings(j, n, d, v, art="b"):
        V(
            t(j),
            n,
            d * (1 if j < 32 else 1.23 if j < 68 else 1.51),
            v,
            art,
            -0.195 if art == "c" else 0.243,
        )

    # The paper is still opening. Let the bass move first. A and D are predominant, not tonic.
    for i, (j, n, amp) in enumerate([(0, 36, 0.625), (16, 33, 0.582), (32, 38, 0.701), (50, 35, 0.596)]):
        piano(j, n, amp, 27 if j < 32 else 23)
        a.beat(t(j), i, 0.416 if j != 50 else 0.333)
        strings(j, n + 12, 14, 0.0235, "c")
        Q(t(j + 0.18), n + 12, 0.495, 14, 0.083)
    for j, n in [(8, 55), (24, 52), (41, 57), (59, 54)]:
        strings(j, n, 11, 0.0202, "c")
    for j in (8, 24, 41, 59):
        a.wood(t(j), 0.229, -0.141)
    if style == "l":
        notes = [
            (0, 86),
            (5, 83),
            (9, 81),
            (13, 79),
            (16, 76),
            (23, 79),
            (28, 81),
            (32, 83),
            (38, 79),
            (42, 81),
            (46, 83),
            (50, 86),
            (54, 83),
            (58, 86),
            (61, 88),
            (64.65, 91),
        ]
        steps = [
            (4, 55),
            (12, 62),
            (20, 57),
            (24, 64),
            (28, 67),
            (36, 57),
            (40, 62),
            (45, 64),
            (52, 59),
            (56, 62),
            (60, 66),
        ]
    elif style == "m":
        notes = [
            (0, 86),
            (8, 83),
            (13, 79),
            (16, 81),
            (22, 83),
            (27, 86),
            (32, 88),
            (40, 83),
            (45, 81),
            (50, 78),
            (54, 81),
            (58, 83),
            (61.5, 86),
            (64.8, 91),
        ]
        steps = [
            (4, 55),
            (12, 62),
            (19.8, 57),
            (24, 64),
            (28, 67),
            (36, 57),
            (40, 62),
            (45, 64),
            (52.5, 59),
            (56, 62),
            (60, 66),
        ]
    elif style in ("i", "n", "o", "p", "q", "r", "s", "t", "u", "v"):
        notes = [
            (0, 86),
            (8, 83),
            (16, 81),
            (22, 83),
            (27, 86),
            (32, 88),
            (41, 86),
            (46, 83),
            (50, 81),
            (54, 83),
            (58, 86),
            (61, 88),
            (64.5, 91),
        ]
        steps = [
            (4, 55),
            (12, 62),
            (19.8, 57),
            (24, 64),
            (28, 67),
            (36, 57),
            (40, 62),
            (45, 64),
            (52.5, 59),
            (56, 62),
            (60, 66),
        ]
    elif style == "j":
        notes = [
            (0, 83),
            (4, 81),
            (8, 79),
            (12, 76),
            (16, 81),
            (24, 86),
            (32, 88),
            (37, 91),
            (41, 88),
            (46, 86),
            (50, 83),
            (57, 86),
            (62, 88),
            (65, 86),
        ]
        steps = [
            (3.87, 60),
            (8, 55),
            (12, 52),
            (20, 57),
            (24, 60),
            (28, 64),
            (36, 57),
            (40, 62),
            (44.8, 64),
            (50, 59),
            (54, 62),
            (57.5, 66),
            (61, 69),
            (65, 71),
        ]
    else:
        notes = [
            (0, 83),
            (8, 81),
            (16, 76),
            (24, 79),
            (32, 81),
            (36.5, 83),
            (41, 86),
            (45, 88),
            (49.5, 91),
            (54, 88),
            (58, 86),
            (61.6, 83),
            (65, 86),
        ]
        steps = [
            (4, 55),
            (8, 59),
            (12, 64),
            (16, 60),
            (20, 64),
            (24, 67),
            (28, 69),
            (32, 62),
            (36, 64),
            (41, 67),
            (46, 69),
            (50, 66),
            (54, 62),
            (58, 59),
            (62, 66),
        ]
    if style == "p":
        notes = notes[:-3] + [(58, 86), (61.5, 88), (65.1, 91)]
    for j, n in steps:
        piano(j + 0.05, n, (0.306 if j < 30 else 0.354), 11)
        if j in (4, 12, 20, 28, 36, 54, 62):
            strings(j, n + 0, 8, 0.0117, "p")
    for i, (j, n) in enumerate(notes):
        d = (notes[i + 1][0] if i < len(notes) - 1 else 68) - j
        v = 0.0205 + 0.0051 * j / 68.0
        if n >= 86:
            v *= 0.868
        if n >= 91:
            v *= 0.82
        wind(j + 0.122, n, d + 2.62, v, d >= 7.4)
        piano(j + 0.237, n - 12, 0.532 if d >= 6 else 0.41, min(14, d + 4.4))
        if d > 5.2 or i % 2 == 0:
            strings(j, n - 12, min(13, d + 4.5), 0.016 + 0.0083 * j / 68)
    # The bow starts below the last six notes. Its release is part of the arrival.
    C(t(49.7), 47, 22, 0.0105)
    if style in ("q", "r", "s", "t", "u", "v"):
        # A single up-bow crosses the cut. The higher strings start under the
        # last plucked notes so the weight leaves the hand before the tower.
        C(t(59.06), 59, 52, 0.0086)
        C(t(63.28), 64, 63, 0.0129)
        C(t(68.51), 52, 50, 0.0131)
        piano(64.38, 71, 0.387, 36)
        if style == "q":
            piano(68.07, 81, 0.47, 22)
            strings(68, 81, 10, 0.017)
            wind(68.07, 93, 6.08, 0.0146, False, True)
            piano(68.31, 52, 0.467, 49)
            piano(69.51, 64, 0.325, 43)
            C(t(70.84), 83, 44, 0.0191)
            piano(72.74, 83, 0.641, 41)
            piano(73.35, 95, 0.323, 43)
            strings(72.64, 83, 18, 0.0184)
            wind(72.68, 95, 28, 0.0134, True, True)
            Q(t(73.44), 64, 0.384, 21, -0.042)
            C(t(75.72), 76, 42, 0.0109)
            piano(78.45, 76, 0.423, 42)
            piano(86.36, 88, 0.31, 28)
        elif style in ("r", "u", "v"):
            piano(68.05, 81, 0.46, 18)
            strings(68.11, 81, 11, 0.019)
            wind(68.1, 93, 5.16, 0.0166)
            piano(71.87, 83, 0.64, 24)
            wind(71.93, 95, 8.56, 0.0137)
            strings(72.0, 83, 12, 0.0228)
            C(t(78.1), 76, 43, 0.0165)
            C(t(78.7), 83, 39, 0.0145)
            piano(82.04, 52, 0.517 if style == "r" else 0.448, 44)
            piano(82.42, 71, 0.537 if style == "r" else 0.463, 41)
            piano(82.84, 83, 0.53, 34)
            piano(83.25, 88, 0.446 if style == "r" else 0.413, 37)
            wind(82.22, 88, 20, 0.0145, True, True)
            Q(t(83.1), 64, 0.349, 21, 0.013)
            if style == "u":
                piano(84.7, 100, 0.294, 27)
                piano(96.96, 95, 0.195, 19)
            if style == "v":
                piano(84.77, 95, 0.291, 29)
                piano(89.77, 100, 0.204, 25)
                C(t(80.31), 71, 36, 0.0094)
        else:
            # The two short gestures at the bridge expand into a single unbroken high note.
            piano(68.19, 76, 0.511, 38)
            strings(68.11, 76, 13, 0.0187)
            piano(68.42, 52, 0.46, 44)
            if style == "s":
                wind(68.26, 88, 11, 0.013, True, True)
            C(t(69.21), 76, 45, 0.0114)
            piano(72.23, 79, 0.464, 21)
            strings(72.3, 79, 11, 0.0176)
            C(t(73.68), 83, 44, 0.0165)
            piano(77.11, 83, 0.591, 45)
            piano(77.47, 64, 0.55, 39)
            strings(77.0, 83, 21, 0.0164)
            piano(78.4, 95, 0.304, 38)
            wind(76.88, 95, 26, 0.014, True, True)
            Q(t(78.96), 59, 0.35, 19, -0.063)
            piano(89.08, 88, 0.259, 28)
        return
    if style in ("n", "o", "p"):
        # A lifted hand. A prepared fifth and the top of the piano are
        # staggered so the bow passes straight through the skyline.
        C(t(59), 59, 51, 0.0093)
        C(t(63.13), 64, 70, 0.0104)
        C(t(68.47), 52, 53, 0.0128)
        piano(64.52, 71, 0.364, 35)
        if style == "n":
            # G A B. One bow, then the octave falls away beneath the high B.
            wind(68.03, 93, 5.32, 0.0134, False, True)
            piano(68.06, 81, 0.47, 28)
            strings(68, 81, 12, 0.0167)
            piano(68.38, 52, 0.453, 49)
            piano(69.1, 64, 0.456, 52)
            wind(72.4, 95, 23, 0.0114, True, True)
            strings(72.6, 83, 25, 0.0162)
            piano(72.33, 83, 0.534, 44)
            piano(73.32, 95, 0.314, 47)
            piano(76.5, 76, 0.397, 34)
            Q(t(76.91), 64, 0.309, 17, -0.056)
            piano(85.21, 88, 0.242, 38)
        elif style == "o":
            # A pickup into E. The right hand plays through the rest.
            piano(68.02, 76, 0.544, 43)
            strings(68.0, 76, 16, 0.016)
            piano(68.16, 52, 0.394, 39)
            wind(68.06, 88, 11, 0.014, True, True)
            piano(72.74, 79, 0.447, 23)
            strings(72.83, 79, 12, 0.0145)
            piano(77.1, 83, 0.51, 32)
            strings(77.0, 83, 21, 0.0172)
            piano(77.14, 64, 0.47, 40)
            piano(77.79, 71, 0.326, 37)
            wind(77.06, 95, 18, 0.0102, True, True)
            piano(78.57, 95, 0.25, 35)
            Q(t(81.48), 59, 0.252, 16, -0.114)
            piano(89.14, 88, 0.267, 25)
        else:
            # Open fifth. Arrival by small appoggiatura.
            piano(68.04, 83, 0.576, 46)
            piano(68.36, 59, 0.465, 54)
            piano(68.83, 71, 0.518, 42)
            piano(69.71, 95, 0.322, 43)
            wind(68.1, 95, 19, 0.0132, True, True)
            strings(68.0, 83, 23, 0.0174)
            C(t(69.27), 64, 51, 0.0087)
            piano(73.43, 76, 0.361, 29)
            Q(t(74.1), 64, 0.423, 27, -0.106)
            piano(79.6, 88, 0.371, 36)
            piano(90.1, 95, 0.21, 24)
        return
    # One sustained impact. Its instrumental voices are staggered within ~34 milliseconds.
    a.beat(t(68), 2, 0.561)
    strings(68, 52, 21, 0.029, "c")
    strings(68.18, 71, 16, 0.0208, "b")
    C(t(68), 40, 67, 0.0262)
    C(t(68.41), 47, 60, 0.0112)
    C(t(69.7), 59, 61, 0.0108)
    C(t(67.6), 64, 63, 0.0085)
    piano(68, 40, 0.783, 65)
    piano(68.31, 59, 0.485, 51)
    piano(68.63, 64, 0.651, 53)
    piano(68.91, 76, 0.552, 38)
    Q(t(68.18), 52, 0.714, 33, -0.114)
    wind(
        68.18,
        88 if style in ("i", "m", "l") else 76,
        25,
        0.0175 if style in ("i", "m", "l") else 0.022,
        True,
    )
    # A fingertip impression on the existing resonance, never another line.
    a.wood(t(98.12), 0.148, -0.21)
