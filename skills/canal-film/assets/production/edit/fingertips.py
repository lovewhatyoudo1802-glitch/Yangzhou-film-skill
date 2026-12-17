"""First ten seconds, restraint at the surface of the string. Positions are exposure frames."""

import os
from orchestra import filt, window, S
import numpy as np

HAND = os.environ.get("YZ_HAND", "palm")
# new pressure, fingerboard contact, hammer weight. Marks on the poem
# are carried only by the sounding notes, never doubled by a separate hit.
CONTACT = {
    2: (0.0, 0.0, 0.248),
    18: (0.0, 0.0, 0.268),
    27: (0.0, 0.0, 0.203),
    30: (0.0, 0.0, 0.283),
    45: (0.243, 0.158, 0.45),
    66: (0.205, 0.065, 0.375),
    79: (0.062, 0.0, 0.314),
    90: (0.16, 0.039, 0.386),
    102: (0.309, 0.124, 0.457),
    119: (0.053, 0.0, 0.317),
    129: (0.167, 0.052, 0.394),
    142: (0.322, 0.191, 0.51),
    155: (0.238, 0.078, 0.413),
    175: (0.0, 0.0, 0.285),
    187: (0.281, 0.194, 0.427),
    203: (0.127, 0.045, 0.362),
    215: (0.352, 0.183, 0.508),
    227: (0.417, 0.259, 0.511),
    236: (0.264, 0.135, 0.567),
    244: (0.83, 0.68, 0.816),
}


def pressure(j):
    if j >= 250 or HAND == "full":
        return 1.0, 1.0, 1.0
    q, b, h = CONTACT.get(j, (0.0, 0.0, 0.296 if j < 156 else 0.361))
    if HAND == "silence":
        return 0.0, 0.0, 0.298
    if HAND == "brush":
        q, b, h = q * 0.641, b * 0.337, h * 0.745
    if HAND == "reed":
        q, b, h = q * 1.361, b * 1.52, h * 1.119
    return q, b, h


def force(j):
    q, b, h = pressure(j)
    return h


def stroke(y, j, board=False):
    if j >= 250 or HAND == "full":
        return y
    t = np.arange(len(y)) / S
    if board:
        # Remove the nail click, keep a soft hollow sound of short duration.
        wet = filt(y, 612 if j < 212 else 839, "low", 2)
        return (wet * 0.87 + 0.13 * y) * window(t, 0.0, 0.0109) * window(t, 0.139, 0.049)
    # More pad, less nail, leave room for the breath above.
    return (0.716 * filt(y, 1613, "low", 2) + 0.284 * y) * window(t, 0.0007, 0.0066)
