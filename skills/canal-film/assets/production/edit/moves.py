"""Virtual camera notebook. World centres are expressed on the albedo planes.
One unit of x is a frame width. Time in frames to keep every accent sample accurate."""

from math import *
from exposure import KEY, SHOTS

CODES = {s.key: i for i, s in enumerate(SHOTS, 1)}
ID = {s.key: s.key for s in SHOTS}
ID.update(
    tea_clean="tea",
    white="wu04",
    qiling="dm02HD",
    sun="dm07",
    night="tower06",
    page="cy09-full",
    wang="zhou",
    tea="teacup",
    roof="du01",
    cross="wuting07",
)
LIVE = ["prologue", "press", "sails", "wake", "dusk", "spire", "ledge"]
ID.update(arch="wuting08", canopy="over00")
BOTANY = ["willow", "ginkgo", "lotus", "qiong", "peony"]
CYCLES = BOTANY + ["qin", "block", "folio", "paper", "fan", "needle", "cut"]
SCAN = ["zhou", "wang", "page", "citrus"]


def sat(q):
    return max(0.0, min(q, 1.0))


def ease(a, b, t):
    p = sat((t - a) / (b - a))
    return p * p * (3.0 - 2.0 * p)


def cubic(t):
    return 1.0 - (1.0 - sat(t)) ** 3


def damp(t, power=4.1):
    return (1.0 - exp(-max(0.0, t) * power)) / (1.0 - exp(-power))


def mix(a, b, t):
    return a + t * (b - a)


def arc(a, b, s, e=0.34):
    return mix(a, b, s * (1 - e) + e * ease(0, 1, s))


# center, size of gate (start/end), pan along Y, the relative depth of the stage and transverse track
MOVES = {
    "prologue": (0.537, 0.472, 0.902, 0.778, -0.013, 0.0, 0.0),
    "press": (0.53, 0.472, 0.824, 0.716, 0.038, 0.0, 0.0),
    "sails": (0.526, 0.544, 0.925, 0.864, 0.021, 0.0, 0.0),
    "wake": (0.504, 0.514, 0.842, 0.781, -0.017, 0.0, 0.0),
    "cross": (0.493, 0.491, 0.518, 0.912, 0.001, 0.051, -0.004),
    "door": (0.499, 0.50, 0.862, 0.692, 0.014, 0.23, 0.0014),
    "sky": (0.493, 0.506, 0.917, 0.649, -0.067, 0.32, 0.021),
    "bamboo": (0.495, 0.465, 0.755, 0.909, 0.065, 0.44, -0.032),
    "zhou": (0.500, 0.471, 0.912, 0.98, 0.0, 0, 0),
    "wang": (0.4996, 0.542, 0.927, 0.395, 0.021, 0, 0),
    "page": (0.5, 0.501, 0.835, 0.728, -0.011, 0, 0),
    "roof": (0.603, 0.606, 0.756, 0.542, -0.316, 0.0, 0.0),
    "leaf": (0.499, 0.476, 0.918, 0.56, -0.037, 0.21, 0.005),
    "tea": (0.500, 0.512, 0.698, 0.941, 0.009, 0.23, -0.025),
    "steam": (0.503, 0.5, 0.96, 0.631, 0.023, 0.14, 0.009),
    "bao": (0.514, 0.494, 0.763, 0.946, 0.004, 0.33, 0.031),
    "shell": (0.492, 0.49, 0.86, 0.67, -0.039, 0.145, 0.008),
    "egg": (0.496, 0.495, 0.742, 0.955, 0.007, 0.297, 0.011),
    "peel": (0.497, 0.492, 0.94, 0.717, -0.023, 0.233, -0.014),
    "citrus": (0.5, 0.497, 0.716, 0.864, 0.025, 0, 0),
    "orange": (0.496, 0.506, 0.947, 0.745, 0.051, 0.40, -0.046),
    "rail": (0.5, 0.654, 0.641, 0.535, -0.383, 0.052, 0.008),
    "needle": (0.499, 0.421, 0.709, 0.952, 0.079, 0.15, -0.014),
    "silk": (0.502, 0.515, 0.922, 0.731, -0.038, 0.343, 0.023),
    "lacquer": (0.500, 0.506, 0.711, 0.929, -0.016, 0.114, -0.012),
    "cherry": (0.489, 0.491, 0.906, 0.831, -0.04, 0.40, 0.008),
    "lamp": (0.499, 0.50, 0.947, 0.71, 0.069, 0.175, -0.007),
    "tassel": (0.498, 0.499, 0.693, 0.945, 0.002, 0.342, -0.013),
    "white": (0.482, 0.599, 0.754, 0.576, 0.081, 0.079, -0.005),
    "qiling": (0.341, 0.334, 0.663, 0.612, -0.091, 0.014, 0.001),
    "sun": (0.511, 0.5, 0.784, 0.913, 0.001, 0.043, 0.002),
    "wen": (0.50, 0.50, 0.942, 0.787, -0.035, 0.246, 0.013),
    "avenue": (0.498, 0.475, 0.760, 0.927, 0.031, 0.301, -0.019),
    "night": (0.573, 0.401, 0.483, 0.369, -0.015, 0.341, 0.014),
    "cut": (0.500, 0.484, 0.937, 0.676, 0.078, 0.122, 0.006),
    "arch": (0.541, 0.511, 0.737, 0.869, -0.038, 0.233, 0.0042),
    "canopy": (0.449, 0.435, 0.827, 0.523, -0.010, 0.0, 0.0),
    "spire": (0.496, 0.465, 0.856, 0.923, 0.073, 0.0, 0.0),
    "ledge": (0.501, 0.495, 0.873, 0.959, 0.013, 0.0, 0.0),
    "dusk": (0.533, 0.49, 0.831, 0.904, -0.014, 0.0, 0.0),
}


def plan(k, fr):
    si = KEY[k]
    t = si.local(fr)
    if k == "paper":
        return (0.5, 0.5, 0.94 + 0.004 * (fr - 864.0)), (0.0, 0.0, 0.0, 0.0), (0.0, 0.0, 0.0, 0.0)
    if k in CYCLES:
        return (0.5, 0.5, 1.0), (0.0, 0.0, 0.0, 0.0), (0.0, 0.0, 0.0, 0.0)
    x, y, a, b, dy, z, pan = MOVES[k]
    u = 0.36 * ease(0, 1, t) + t * 0.64
    if k in ("egg", "steam", "citrus", "tassel", "bao", "tea", "needle", "lamp", "lacquer", "cut"):
        u = 0.321 * u + 0.679 * cubic(t)
    if k == "tassel":
        u = 0.52 * t + 0.48 * cubic(t)
    if k in ("silk", "peel", "leaf", "avenue", "sun", "sky"):
        u = 0.65 * t + 0.35 * t**2.9
    if k == "rail":
        u = t
    s = mix(a, b, u)
    cy = y + dy * u
    if k == "zhou":
        u = 0.903 * ease(111.4, 129.7, fr) + 0.097 * t
        s = 0.476 + 0.486 * u
        cy = 0.293 + 0.185 * u
    if k == "citrus":
        # Track the centre of 橘 from the seam in the peel down to the fruit beneath the leaf.
        slide = ease(468.8, 484.5, fr)
        x = 0.500 + 0.0864 * slide
        cy = 0.529 - 0.1136 * slide
        s = 0.786 - 0.061 * t - 0.137 * slide
        u = t
    if k == "wang":
        # One uninterrupted shot on the 州 entry, initially matching the reflected woodblock.
        j = (fr - 144.0) * 64.0 / 15.0
        travel = ease(-3.2, 17.65, j)
        cast = ease(26.8, 59.4, j)
        s = 0.444 + 0.477 * travel + 0.054 * ease(9.0, 41.5, j) - 0.573 * cast
        cy = 0.278 + 0.186 * travel + 0.016 * ease(6.0, 34.0, j) - 0.136 * cast
        cy += 0.0155 * (ease(22.2, 31.6, j) - ease(32.0, 43.0, j))
        x = 0.49942 - 0.00431 * (cy - 0.363)
        u = 0.4 * travel + 0.6 * cast
    if k == "page":
        # Match the new sheet to the illuminated character group on the left half.
        count = (fr - 192.0) * 33.0 / 55.0
        push = 0.092 * count / 33.0 + 0.908 * ease(-3.1, 12.9, count)
        u = push
        x = 0.31368 - 0.02642 * push
        cy = 0.4391 - 0.0219 * push + 0.0089 * ease(14.0, 33.0, count)
        s = 0.489 - 0.155 * push - 0.011 * ease(13.0, 33.0, count)
    if k == "prologue":
        x = 0.543 + 0.019 * u
    if k == "sails":
        x = 0.527 - 0.0411 * t
        cy = 0.53 + 0.021 * u
    if k == "wake":
        x = 0.499 + 0.019 * u
    if k == "roof":
        count = 61.0 + (fr - 248.0) * 28.0 / 27.0
        x = 0.606 + 0.000202 * (count - 45.0)
        cy = 0.371 + 0.00332 * (count - 45.0)
        s = 0.710 - 0.00353 * (count - 45.0)
    if k == "qiling":
        x = 0.337
        cy = 0.236 - 0.103 * t
    if k == "cross":
        # The first derivative matches the back track in the physical paper pass.
        pace = 0.79 * ease(6.77, 46.96, fr) + 0.21 * (fr / 47.0) ** 2
        s = a * (0.94 + 0.003 * fr) + (b - a * (0.94 + 0.003 * 47)) * pace
        u = 0.159 * t + 0.841 * pace
        cy = y + dy * u
        z *= ease(-0.01, 18.0, fr)
    if k == "orange":
        t = (fr - 479.0) / 56.5
        u = 0.5 * t + 0.50 * ease(0.0, 0.91, t)
        s = mix(a, b, 0.36 * ease(0.0, 1.0, t) + t * 0.64)
        cy = y + dy * u
    if k == "arch":
        # Keep the arch and the sun on the boat's bearing.
        x = 0.5424 - 0.0018 * t
        cy = 0.518 - 0.021 * u
        s = 0.839 - 0.092 * t
    if k == "canopy":
        x = 0.4457 - 0.0042 * ease(0.11, 0.94, t)
        cy = 0.424 - 0.00321 * u
        s = 0.738 - 0.046 * t - 0.401 * ease(0.244, 1.102, t)
    if k == "spire":
        u = 0.56 * t + 0.44 * ease(0.0, 1.0, t)
        x = 0.521 - 0.046 * ease(0.05, 0.84, u)
        cy = 0.425 + 0.053 * ease(0.18, 0.87, u)
        s = 0.799 + 0.124 * u
    if k == "ledge":
        x = 0.477 - 0.019 * t
        s = 0.779 + 0.086 * t
        cy = 0.514 + 0.014 * t
    if k == "dusk":
        u = 0.371 * t + 0.629 * ease(0.0, 1.0, t)
        s = mix(a, b, u)
        cy = y + dy * u - 0.0168 * ease(0.636, 1.0, u)
        x = 0.5329 - 0.0145 * u - 0.004 * sin(pi * t)
    if k == "door":
        t2 = ease(9.5, 32.0, fr)
        s = 0.886 - 0.066 * t - 0.175 * t2
    if k == "sky" and fr < 31.5:
        t = (fr - 18) / 14
        u = min(0.0, t - 1.0) * 0.58
        s = 0.92
        cy = y + 0.003
    base = (a + b) * 0.5
    flow = (1.0 - s / base) * 0.819
    zcam = (flow, pan * (u - 0.43), 0.0177 * (u - 0.5), z)
    # Book and photographic stages use different compound tilt movements.
    pitch = 0.0
    yaw = 0.0
    if k in SCAN:
        pitch = {"zhou": -0.036, "wang": 0.042, "page": -0.067, "citrus": 0.056}[k] * (1.0 - u * 0.694)
        yaw = {"zhou": 0.035, "wang": -0.037, "page": 0.028, "citrus": 0.027}[k] * (1.0 - u * 0.915)
    if k == "wang":
        pitch = -0.029 * (1.0 - u)
        yaw = 0.023 * (1.0 - u)
        zcam = (flow, 0.0, 0.0, 0.0)
    if k == "page":
        pitch = -0.062 * (1.0 - u * 0.693)
        yaw = 0.032 * (1.0 - u * 0.85)
        zcam = (flow, 0.0, 0.0, 0.0)
    if k in ("door", "silk", "shell", "steam"):
        return (x, cy, s), zcam, (pitch, yaw, 0.0, 0.0)
    return (x, cy, s), zcam, (pitch, yaw, 0.0, 0.0)
