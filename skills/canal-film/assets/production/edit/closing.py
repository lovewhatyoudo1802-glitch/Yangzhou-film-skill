"""Three ways of laying down the bow. Preserve the pickup to the bridge across takes."""

from coda import session, horizon as inherited
from edit import cue, played, duration, END
import numpy as np


def horizon(a, style):
    # The arch, overhead crossing and flight over the tower have independent inner beats.
    assert [cue(k) for k in ("paper", "cross", "arch", "canopy", "spire", "ledge", "dusk")] == [
        782,
        814,
        828,
        836,
        850,
        859,
        866,
    ]

    def dur(pos, d, hold):
        at = session(pos)
        # performance length measured in projected frames, even on the tempo changes.
        lo = 0.0
        hi = 3 * d
        for _ in range(15):
            mid = (lo + hi) * 0.5
            if duration(at, mid, hold) < d:
                lo = mid
            else:
                hi = mid
        return hi

    def piano(f, n, l, d):
        a.iv(session(f), n, l, dur(f, d, 0.28))

    def silk(f, n, l, d, r=0.0):
        a.q(session(f), n, l, dur(f, d, 0.21), r)

    def wood(f, n, l, d):
        a.violin(session(f), n, dur(f, d, 0.34), l, "c" if n <= 59 else "b", -0.195 if n <= 59 else 0.243)

    def flute(f, n, v, d, sl=False, long=False):
        a.fl(
            session(f),
            n,
            dur(f, d, 0.104),
            v,
            "w" if long or d >= 9.5 else "s",
            -0.118 if d >= 9.5 and not sl else 0.0,
            sl,
        )

    def bow(f, n, v, d):
        a.cello(session(f), n, d, v)

    # The previous eight bars accelerate to a breath. At the bridge they give the
    # seven words to the second pulse and keep the fast line running underneath.
    for i, (j, n, amp) in enumerate(
        [(782, 36, 0.625), (798, 33, 0.582), (814, 38, 0.701), (832, 35, 0.589)]
    ):
        piano(j, n, amp, 24 if j < 814 else 21)
        a.beat(session(j), i, 0.416 if j != 832 else 0.333)
        wood(j, n + 12, 0.0235, 14)
        silk(j + 0.18, n + 12, 0.495, 14, 0.083)
    for f, n in [(790, 55), (806, 52), (823, 57), (841, 54)]:
        wood(f, n, 0.0202, 11)
        a.wood(session(f), 0.215, -0.141)
    for j, n in [
        (786, 55),
        (794, 62),
        (801.8, 57),
        (806, 64),
        (810, 67),
        (818, 57),
        (822, 62),
        (827, 64),
        (834.5, 59),
        (838, 62),
        (842, 66),
    ]:
        piano(j + 0.05, n, (0.306 if j < 812 else 0.35), 10)
        if j in (786, 794, 810, 818):
            a.violin(session(j), n, 8, 0.0117, "p", 0.292)
    # Breath resolves in the upper register without dropping a low piano chord
    # on the decay. The tempo broadens from four to five to seven to ten frames.
    a0 = [(782, 86), (790, 83), (798, 81), (804, 83), (809, 86), (814, 88), (823, 86), (828, 83)]
    import rising

    if style in rising.TAKES:
        return rising.rise(a, style, a0, piano, silk, wood, flute, bow)
    if style in ("lift", "light", "reach"):
        lead = a0 + [
            (832, 81),
            (836, 79),
            (840, 81),
            (843, 83),
            (846, 86),
            (850, 88),
            (854, 91),
            (859, 93),
        ]
    elif style in ("wing", "soar"):
        lead = a0 + [
            (832, 81),
            (836, 79),
            (840, 76),
            (843, 79),
            (846, 81),
            (850, 83),
            (854, 86),
            (859, 88),
            (866, 91),
            (876, 93),
        ]
    elif style == "arc":
        lead = a0 + [
            (832, 81),
            (836, 79),
            (840, 76),
            (843, 79),
            (846, 81),
            (850, 83),
            (854, 86),
            (859, 88),
            (866, 91),
            (876, 93),
        ]
    elif style in ("dewdrop", "tide"):
        lead = a0 + [
            (832, 81),
            (836, 83),
            (840, 86),
            (843, 83),
            (846, 81),
            (850, 79),
            (854, 81),
            (859, 83),
            (866, 86),
        ]
    elif style == "orioles":
        lead = a0 + [
            (832, 81),
            (836, 83),
            (840, 79),
            (843, 76),
            (846, 79),
            (850, 81),
            (854, 83),
            (859, 86),
        ]
    elif style in ("bow", "spring"):
        lead = a0 + [(832, 81), (836, 83), (840, 86), (843, 88), (846, 91), (850, 93), (854, 95)]
    elif style in ("jade", "glaze"):
        lead = a0 + [
            (832, 81),
            (836, 78),
            (840, 81),
            (843, 83),
            (846, 86),
            (850, 88),
            (854, 91),
            (859, 93),
        ]
    else:
        lead = a0 + [
            (832, 81),
            (836, 83),
            (840, 86),
            (843, 88),
            (846, 91),
            (850, 88),
            (854, 86),
            (859, 83),
        ]
    for i, (j, n) in enumerate(lead):
        d = (
            lead[i + 1][0]
            if i < len(lead) - 1
            else (887 if j == 876 else 876 if j == 866 else 859 if j == 854 else 866)
        ) - j
        v = 0.0205 + 0.0051 * (j - 782.0) / 68.0
        if n >= 86:
            v *= 0.868
        if n >= 91:
            v *= 0.82
        if j >= 850:
            v *= 0.841
        if j >= 866:
            v *= 0.87
        if style in ("bow", "spring") and j == 854:
            flute(j + 0.04, n, 0.0143, 29.0, True, True)
        else:
            hold = 4.53 if j >= 854 and style in ("lift", "light", "reach", "wing", "soar") else 2.62
            flute(
                j + 0.066,
                n,
                v,
                d + hold,
                j >= 859 and style in ("lift", "light", "wing", "soar"),
                d >= 7.4 or (j >= 859 and style in ("lift", "light", "reach", "wing", "soar")),
            )
        piano(j + 0.094, n - 12, 0.473 if d >= 6 else 0.419, min(18, d + 4.4))
        if d > 5.2 or i % 2 == 0 or j >= 850:
            wood(
                j,
                n - 12,
                (0.016 + 0.0078 * (j - 782.0) / 68) * (0.77 if j > 854 else 1.0),
                min(18, d + 4.5),
            )
    bow(831.7, 47, 0.0105, 22)
    bow(841.06, 59, 0.0086, 48)
    bow(845.28, 64, 0.0126, 63)
    piano(846.29, 71, 0.371, 29)
    # Bowing through the turn, not a new bass attack on the last note.
    bow(850.44, 52, 0.0129, 65)
    bow(854.61, 76, 0.0124, 67)
    bow(858.17, 83, 0.0146, 53)
    # The reflections have less defined fronts than the moving phrase.
    if style in ("lift", "light", "wing", "reach", "soar"):
        late = style in ("wing", "soar")
        pivot = 887 if late else 866
        piano(850.23, 52, 0.34, 34)
        silk(850.08, 52, 0.329, 14, -0.031)
        piano(854.11, 59, 0.332, 17)
        wood(859, 59, 0.0149, 15)
        piano(859.34, 64, 0.341, 34)
        if late:
            piano(866.26, 47, 0.461, 34)
            silk(866.03, 59, 0.322, 24, 0.066)
            piano(876.22, 67, 0.327, 35)
            piano(881.68, 71, 0.184, 20)
        bow(pivot - 3.14, 40, 0.0109, 67 if not late else 54)
        bow(pivot - 2.56, 71, 0.0104, 64 if not late else 57)
        # The top of the line does not re-attack the bass. Bring the old air
        # across the join and breathe out under the struck harmonic.
        flute(pivot - 0.04, 95, 0.0138, 36 if late else 42, True, True)
        piano(pivot + 0.04, 83, 0.488 if late else 0.537, 44 if late else 59)
        piano(pivot + 0.61, 64, 0.375, 48)
        piano(pivot + 1.35, 71, 0.322, 42)
        if late:
            bow(882.7, 83, 0.0119, 46)
            if style == "soar":
                piano(887.74, 95, 0.297, 32)
                piano(899.12, 100, 0.148, 33)
            else:
                piano(887.84, 76, 0.333, 45)
                piano(899.32, 95, 0.24, 37)
        else:
            bow(869.1, 83, 0.0093, 55)
            piano(876.08, 76, 0.379, 49)
            if style == "light":
                piano(876.39, 88, 0.371, 55)
                piano(887.0, 95, 0.263, 41)
                piano(899.0, 100, 0.143, 36)
            else:
                flute(876.12, 88, 0.0108, 42, True, True)
                silk(876.22, 64, 0.274, 19, -0.031)
                piano(887.03, 88, 0.319, 45)
                piano(899.0, 95, 0.219, 38)
        return
    if style in ("dewdrop", "tide", "orioles", "arc"):
        # Hand the highest note to the plucked instruments. Let the harmonics
        # ring across the remaining intervals of the calligraphic motion.
        piano(850.34, 52, 0.324, 36)
        silk(850.01, 52, 0.343, 13, -0.027)
        if style == "arc":
            piano(854.17, 59, 0.317, 17)
            wood(859, 59, 0.0192, 14)
            piano(859.28, 64, 0.425, 24)
            piano(866.43, 47, 0.493, 34)
            silk(866.12, 59, 0.326, 25, 0.026)
            piano(876.41, 67, 0.325, 35)
            piano(881.9, 71, 0.26, 22)
            bow(876.26, 40, 0.0118, 59)
            bow(879.14, 71, 0.0118, 50)
            piano(886.94, 83, 0.5, 46)
            piano(887.19, 64, 0.372, 45)
            piano(887.75, 76, 0.32, 44)
            flute(887.07, 95, 0.0113, 33, True, True)
            piano(899.5, 95, 0.216, 38)
        elif style == "orioles":
            piano(854.17, 59, 0.304, 18)
            wood(859, 59, 0.0178, 16)
            piano(859.27, 64, 0.317, 31)
            bow(864.71, 40, 0.0106, 66)
            bow(866.07, 71, 0.0126, 66)
            flute(866.0, 88, 0.0166, 47, False, True)
            piano(866.05, 76, 0.508, 58)
            piano(866.64, 64, 0.44, 49)
            piano(867.76, 71, 0.342, 50)
            silk(867.0, 52, 0.358, 26, 0.037)
            piano(876.14, 83, 0.429, 49)
            piano(887.04, 88, 0.347, 45)
            piano(899.17, 95, 0.184, 33)
        else:
            piano(854.2, 59, 0.290, 17)
            piano(859.45, 50, 0.327, 25)
            silk(859.08, 47, 0.278, 14)
            bow(861.1, 47, 0.0082, 29)
            piano(866.05, 71, 0.392, 23)
            piano(866.23, 59, 0.343, 27)
            piano(870.85, 67, 0.264, 31)
            bow(871.5, 40, 0.0099, 61)
            bow(873.62, 71, 0.0109, 57)
            flute(876.0, 88, 0.0155, 47, style == "tide", True)
            piano(876.1, 76, 0.511, 56)
            piano(876.63, 64, 0.42, 48)
            piano(877.35, 71, 0.314, 47)
            if style == "tide":
                silk(877.0, 52, 0.322, 23, -0.018)
                piano(887.0, 88, 0.318, 43)
                piano(899.0, 95, 0.201, 39)
            else:
                piano(887.0, 83, 0.36, 47)
                piano(899.0, 88, 0.294, 40)
        return
    if style in ("bow", "spring"):
        piano(859.08, 79, 0.46, 26)
        piano(859.38, 59, 0.361, 46)
        wood(859, 79, 0.0151, 12.5)
        silk(859.11, 55, 0.314, 14, -0.031)
        piano(865.99, 83, 0.588, 55)
        piano(866.38, 64, 0.479, 49)
        piano(867.17, 71, 0.397, 53)
        bow(865.17, 40, 0.0097, 68)
        bow(867.71, 71, 0.0122, 63)
        if style == "bow":
            flute(866.12, 88, 0.0141, 44, True, True)
            piano(875.97, 88, 0.416, 45)
            piano(876.4, 76, 0.285, 46)
            silk(876.5, 64, 0.261, 24, 0.038)
            piano(887.0, 95, 0.204, 38)
            piano(899.25, 100, 0.139, 31)
        else:
            flute(866.17, 88, 0.0119, 34, True, True)
            piano(866.8, 88, 0.453, 50)
            piano(876.3, 95, 0.264, 41)
            piano(887.21, 100, 0.178, 33)
    elif style in ("jade", "glaze"):
        # E G A B, one long ascent through the eaves. A high harmonic rides the
        # unbroken major second. The final three pulses are thirty percent further apart.
        piano(850.17, 52, 0.272, 32)
        piano(854.23, 64, 0.234, 29)
        piano(859.17, 67, 0.262, 27)
        silk(859.23, 59, 0.378, 16, 0.053)
        bow(858.55, 47, 0.0088, 31)
        bow(863.41, 40, 0.0109, 68)
        flute(866.045, 95, 0.0145 if style == "jade" else 0.0128, 30, True, True)
        piano(866.01, 83, 0.593, 49)
        piano(866.35, 59, 0.423, 52)
        piano(867.23, 71, 0.325, 45)
        wood(866.12, 83, 0.0167, 18)
        bow(864.98, 71, 0.0118, 64)
        if style == "jade":
            piano(876.15, 76, 0.449, 53)
            piano(876.62, 88, 0.366, 46)
            silk(876.47, 64, 0.277, 23, 0.022)
            flute(876.14, 88, 0.0126, 40, True, True)
            piano(887.0, 95, 0.262, 38)
            piano(899.39, 100, 0.149, 33)
        else:
            piano(866.6, 76, 0.37, 54)
            piano(876.27, 88, 0.351, 44)
            piano(887.14, 95, 0.207, 37)
    else:
        # One relaxed upward reply. The long high E is the last pitch, placed
        # twelve frames after the tonic bass, without percussive reinforcement.
        bow(865.72, 40, 0.0128, 62)
        piano(866.03, 76, 0.461, 51)
        piano(866.47, 52, 0.483, 52)
        piano(867.17, 64, 0.354, 51)
        flute(866.1, 88, 0.0166, 43, True, True)
        silk(866.5, 64, 0.279, 27, -0.055)
        piano(876.0, 83, 0.369, 47)
        piano(887.0, 88, 0.357, 42)
        piano(899.29, 95, 0.127, 28)
