"""Lift the held voice through the two characters without a new low key at the end."""

from coda import session
from edit import END

TAKES = ("feather", "sky", "breathe", "star", "flight", "mist", "pure", "return")


def rise(a, name, a0, piano, silk, wood, flute, bow):
    # Hold a single bass underneath the turn. It has no hammer.
    bow(831.6, 47, 0.0102, 25)
    bow(840.7, 59, 0.0084, 42)
    bow(841.78, 64, 0.0095, 61)
    bow(842.11, 52, 0.0094, 56)
    bow(843.73, 71, 0.0077, 60)
    # A smaller answer in one register still has the same direction.
    if name == "feather":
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
            (887, 95),
        ]
    elif name == "sky":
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
            (876, 88),
            (887, 91),
        ]
    elif name == "flight":
        lead = a0 + [
            (832, 81),
            (836, 79),
            (840, 81),
            (843, 83),
            (846, 86),
            (850, 88),
            (854, 91),
            (859, 93),
            (866, 95),
        ]
    elif name == "breathe":
        lead = a0 + [
            (832, 81),
            (836, 79),
            (840, 81),
            (843, 83),
            (846, 86),
            (850, 88),
            (854, 91),
            (859, 93),
            (876, 95),
        ]
    elif name in ("mist", "return"):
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
            (876, 88),
        ]
    else:
        lead = a0 + [
            (832, 81),
            (836, 79),
            (840, 81),
            (843, 83),
            (846, 86),
            (850, 83),
            (854, 86),
            (859, 88),
            (866, 91),
            (876, 93),
            (887, 95),
        ]
    for i, (j, n) in enumerate(lead):
        last = i == len(lead) - 1
        d = lead[i + 1][0] - j if not last else min(45, END - 16 - j)
        v = 0.0205 + 0.0051 * min(1, (j - 782) / 68.0)
        if n >= 86:
            v *= 0.868
        if n >= 91:
            v *= 0.793
        if j < 850:
            flute(j + 0.066, n, v, d + 2.63, False, d >= 7.4)
            piano(j + 0.094, n - 12, 0.531 if d >= 6 else 0.419, min(15, d + 4.4))
            if d > 5.2 or i % 2 == 0:
                wood(j, n - 12, 0.016 + 0.0078 * (j - 782.0) / 68, min(15, d + 4.5))
            continue
        # Constant ratios between registers over the critical turn. Neither the
        # flute nor the struck upper key falls away before its higher successor.
        legato = j >= 859
        span = d + (4.88 if j < 866 else 5.8)
        if last:
            span = min(936 - j, 56)
        if name == "breathe" and j == 859:
            span = 11.31
        flute(
            j + 0.025,
            n,
            v * (0.948 if j < 866 else 0.871 if not last else 0.748),
            span,
            legato,
            legato or d >= 7,
        )
        amp = 0.478 if j < 859 else 0.498 if not last else 0.538
        piano(j + 0.022, n - 12, amp, min(d + 7.9, 24.6) if not last else min(935 - j, 57))
        if j < 866:
            wood(j, n - 12, 0.0168, min(d + 5.44, 15))
        if j == 866 or last:
            bow(j - 0.84, n - 12, 0.0134, 38 if not last else min(935 - j, 52))
        if j >= 866:
            piano(j + 0.465, n, 0.238 if not last else 0.292, min(934 - j, d + 17))
    # The attack on the final seal rings at a fifth or octave above the held line.
    # Give each note its own tail in open air. No following bass or new drum.
    if name in ("sky", "mist", "pure", "return"):
        bow(857.27, 76, 0.0085, 46)
        if name == "mist":
            piano(887.14, 88, 0.267, 48)
            piano(899.12, 95, 0.204, 39)
        elif name == "return":
            piano(887.05, 95, 0.245, 43)
            piano(899.1, 100, 0.148, 34)
        elif name == "sky":
            piano(899.07, 95, 0.21, 37)
    if name in ("flight", "breathe"):
        if name == "flight":
            piano(876.0, 95, 0.275, 37)
            piano(887.06, 98, 0.173, 38)
            piano(899.0, 100, 0.205, 34)
        else:
            piano(866.04, 81, 0.221, 14)
            piano(887.06, 95, 0.226, 38)
            piano(899.02, 100, 0.184, 36)
    if name in ("feather", "star", "pure"):
        piano(899.16, 100, 0.181, 35)
