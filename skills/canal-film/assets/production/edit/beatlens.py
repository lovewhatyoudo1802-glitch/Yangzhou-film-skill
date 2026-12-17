"""Visual pickup and independent time of day on the roof. Keep the line of action centred."""

from dec16 import *
from math import sin, cos, pi


def pick(n, k, t):
    s = which(n)
    if k in ("sails", "wake") and not __import__("os").getenv("YZ_OLD_BIRDS"):
        f = (t - (0 if k == "sails" else 304)) * 23.0 / 27.0
        v = (f if n < 336 or 348 <= n < 360 else f - 12) / 11.0
        if k == "sails":
            if n < 336:
                return (
                    (0.533 - 0.007 * v, 0.53 - 0.017 * v, 0.913 - 0.02 * v),
                    (0.0,) * 4,
                    (0.0, 0.0, 0.0, 0.0),
                )
            w = 0.564 + 0.057 * v
            end = 0.617 + 0.142 * max(0.0, v) ** 2.64
            return (end - 0.5 * w, 0.46 + 0.157 * v * v, w), (0.0,) * 4, (0.0, 0.0, 2.0, 0.0)
        if n < 360:
            return (
                (0.488 + 0.046 * v, 0.48 + 0.033 * v, 0.857 - 0.13 * v),
                (0.0,) * 4,
                (0.0, 0.0, 0.0, 0.0),
            )
        g = __import__("os").environ.get("YZ_360", "canal")
        if g == "canal":
            return (
                (0.511 - 0.018 * v, 0.517 + 0.085 * v, 0.933 - 0.083 * v),
                (0.0,) * 4,
                (0.0, 0.0, 3.0, 0.0),
            )
        if g == "gold":
            return (
                (0.489 + 0.025 * v, 0.506 + 0.018 * v, 0.84 - 0.051 * v),
                (0.0,) * 4,
                (0.0, 0.0, 4.0, 0.0),
            )
        if g == "grass":
            return (
                (0.528 - 0.014 * v, 0.482 + 0.014 * v, 0.838 - 0.068 * v),
                (0.0,) * 4,
                (0.0, 0.0, 4.0, 0.0),
            )
        return (0.562 - 0.036 * v, 0.529 - 0.013 * v, 0.803 + 0.069 * v), (0.0,) * 4, (0.0, 0.0, 2.0, 0.0)
    if k == "roof":
        # Cut from the two banks to the barge. At the next stroke its stern
        # passes the fish-tail and the wake is printed on the facing leaves.
        i = (t - 248.0) * 25.0 / 27.0
        h = i / 13.0
        z = 61.0 + i * 28.0 / 25.0
        center = 0.609 + 0.000084 * (z - 44.0)
        # The body of the boat has moved through the shot at f259, its wake should continue.
        v = max(0.0, min(1.0, (i - 6.0) / 12.0))
        w = v * v * (3.0 - 2.0 * v)
        span = 0.158 - 0.027 * h - 0.024 * w
        y = 0.422 - 0.00134 * (z - 44.0) + 0.0035 + 0.025 * h + 0.056 * w
        return (center - 0.004 * w, y, span), (0.0,) * 4, (0.0,) * 4
    if k == "rail" and n >= 555:
        u = (t - 536.0) * 17.0 / 23
        r = (u - 9) / 8
        return (0.5, 0.416 - 0.235 * r, 0.388 - 0.077 * r), (0.0, 0.0, 0.0, 0.033), (0.0,) * 4
    if k == "silk" and n < 591:
        u = (t - 584.0) * 17.0 / 23 / 8.0
        return (
            (0.501, 0.466 + 0.033 * u, 0.469 + 0.107 * u),
            (0.0, -0.014 + 0.017 * u, 0.006, 0.233),
            (0.0,) * 4,
        )
    if k == "paper":
        x = max(0.0, min(1.0, (t - 839.0) / 18.0))
        v = x * x * (3.0 - 2.0 * x)
        return (0.5, 0.5, 0.999 + (0.94 + 0.004 * (t - 864.0) - 0.999) * v), (0.0,) * 4, (0.0,) * 4
    if k == "cherry" and n >= 648:
        u = ((t - 648.0) * 23 / 19.0 - 12.0) / 11.0
        return (0.5, 0.5, 0.999), (0.0,) * 4, (0.0, 0.0, 1.0, 0.0)
    if s.k not in MORPH:
        return None
    u = t / 6.0
    v = 0.69 * u + 0.31 * u * u * (3.0 - 2.0 * u)
    k = s.k
    rot = 0.0
    g = 1.0
    if k == "sanwan":
        # Frame the red upright and the water corridor like the folded bridge in the book.
        x = 0.511 + 0.006 * v
        y = 0.562 + 0.083 * v
        w = 0.857 - 0.106 * v
        g = 5.0
        return (x, y, w), (0.0, -0.061 + 0.089 * v, 0.020 - 0.065 * v, 0.294), (0.0, 0.0, g, 0.0)
    elif k == "lift":
        p = t / 6.0
        x = 0.543 + 0.056 * p
        y = 0.572 + 0.038 * p
        w = 0.563 - 0.092 * p
        rot = 0.194 - 0.038 * p
        g = 6.0
    elif k == "courtyard":
        x = 0.521 - 0.006 * v
        y = 0.474 + 0.026 * v
        w = 0.921 - 0.144 * v
        g = 1.19
    elif k == "pavilion":
        x = 0.535 - 0.037 * v
        y = 0.406 + 0.061 * v
        w = 0.791 + 0.086 * v
        g = 1.37
    elif k == "crown":
        x = 0.536 + 0.006 * v
        y = 0.483 + 0.039 * v
        w = 0.921 - 0.145 * v
        g = 2.0
    elif k == "octagon":
        x = 0.516 + 0.019 * v
        y = 0.48 + 0.046 * v
        w = 0.933 - 0.102 * v
        g = 3.0
    elif k == "skylight":
        x = 0.497 - 0.001 * v
        y = 0.512 - 0.033 * v
        w = 0.815 + 0.009 * v
        rot = -0.026 - 0.081 * v
        g = 4.0
    return (x, y, w), (0.0,) * 4, (rot, 0.0, g, 0.0)


def exposure(n, k, gain):
    if 700 <= n < 732:
        return -0.091
    if 648 <= n < 660:
        return -0.078
    return dict(
        sanwan=-0.081,
        lift=0.013,
        courtyard=-0.059,
        pavilion=-0.062,
        crown=-0.269,
        octagon=-0.59,
        skylight=-0.217,
    ).get(which(n).k, gain)
