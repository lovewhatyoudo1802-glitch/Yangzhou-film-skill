"""Conductor's beat map. Camera and articulated rigs have a separate exposure sheet.
Retime their performances before the shutter is sampled. Do not resample a finished print."""

from bisect import bisect_right
from exposure import FPS, WIDTH, HEIGHT, Shot
import exposure as original

# A measured phrase and two breaths, then the finer cuts. Each entry is an original
# gesture and its new frame. The hands, boat and exposures retain their full motion.
PHRASE = [
    (0, 0),
    (16, 18),
    (32, 30),
    (48, 45),
    (64, 66),
    (80, 79),
    (96, 90),
    (112, 102),
    (128, 119),
    (144, 129),
    (160, 142),
    (176, 155),
    (192, 175),
    (208, 187),
    (224, 203),
    (256, 227),
    (270, 244),
    (284, 256),
    (291, 266),
    (298, 276),
    (312, 288),
    (340, 310),
    (368, 334),
    (396, 356),
    (410, 368),
    (438, 386),
    (452, 394),
    (466, 402),
    (480, 414),
    (504, 436),
    (528, 450),
    (552, 476),
    (576, 499),
    (600, 515),
    (624, 530),
    (672, 566),
    (702, 593),
    (712, 601),
    (732, 624),
    (752, 638),
    (770, 656),
    (786, 672),
    (800, 684),
    (814, 695),
    (826, 711),
    (838, 724),
    (848, 734),
    (896, 782),
    (928, 814),
    (976, 850),
    (1088, 946),
]
BEAT = [(a, b, (d - b) / (c - a)) for (a, b), (c, d) in zip(PHRASE, PHRASE[1:])]
BEAT.append((*PHRASE[-1], 1.0))
ORIG = [x[0] for x in BEAT]


def played(f):
    a, b, r = BEAT[max(0, bisect_right(ORIG, f) - 1)]
    return b + (f - a) * r


def mark(f):
    return round(played(f))


def duration(f, d, hold=0.0):
    return d * hold + (played(f + d) - played(f)) * (1 - hold)


# Meter display in the screening room follows each locally performed beat.
ticks = [mark(a + j * b) for a, b, m in original.BARS for j in range(m * 4)] + [mark(752)]
BARS = [(i, j - i, 1) for i, j in zip(ticks, ticks[1:])]
END = mark(original.END)
ACCENTS = [mark(i) for i in original.ACCENTS]
# Screen order is independent of the initial camera rehearsal and MIDI grid.
# The title spread flows into Guazhou. The wake deposits ink on a second book.
BEGIN = {s.key: mark(s.start) for s in original.SHOTS}
BEGIN.update(
    wang=187, roof=227, folio=256, page=276, arch=828, canopy=836, spire=850, ledge=859, dusk=866
)


def timings():
    rows = sorted((f, k) for k, f in BEGIN.items())
    return [
        Shot(a, b, k, original.KEY[k].label, original.KEY[k].v)
        for (a, k), (b, _) in zip(rows, rows[1:] + [(END, None)])
    ]


SHOTS = timings()
KEY = {q.key: q for q in SHOTS}
starts = [q.start for q in SHOTS]


def frame(f):
    return SHOTS[max(0, bisect_right(starts, f) - 1)]


def cue(k):
    return KEY[k].start


def position(f):
    # Inclusive ends ensure continuity between page turns, needle and fan, and the bridge.
    s = frame(f)
    o = original.KEY[s.key]
    return o.start + (f - s.start) * (o.n - 1) / (s.n - 1)


def rate(f):
    s = frame(f)
    o = original.KEY[s.key]
    return (o.n - 1) / (s.n - 1)


# Numbered camera negatives retain roll identifiers independent of the final shot head.
from os import getenv

FAN_ROLL = getenv("YZ_FAN_ROLL", "fanrise")
FAN_IN = int(getenv("YZ_FAN_IN", "555"))
SCANNED = {
    "qin": ("qin", 102),
    "block": ("block", 142),
    "folio": ("return", 256),
    "needle": ("needle", 516),
    "fan": (FAN_ROLL, 566),
}


def dailies(key, f):
    name, zero = SCANNED[key]
    return name + "/%04d.png" % (zero + f - KEY[key].start)


def project(f):
    o = original.frame(f)
    s = KEY[o.key]
    return round(s.start + (f - o.start) * (s.n - 1) / (o.n - 1))


assert END == 946 and cue("fan") == 566 and cue("tassel") == 638 and cue("dusk") == 866
assert all(min(q.n, original.KEY[q.key].n) >= 4 for q in SHOTS)
assert all(project(position(f)) == f for f in range(END))
assert all(original.frame(position(f)).key == frame(f).key for f in range(END))
