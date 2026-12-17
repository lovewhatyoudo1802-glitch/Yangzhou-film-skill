"""The hand rolls the bamboo handle as the leaf is drawn across the water.
Angles refer to the stick, then the tilt of the stick, then the horizontal sweep."""

import math, os
from math import sin, cos, radians, exp

ARC = os.environ.get("YZ_ARC", "skiff")


def gate(x, a, b):
    v = min(max((x - a) / (b - a), 0.0), 1.0)
    return v * v * (3.0 - 2.0 * v)


def arc(f):
    j = f - 566.0
    S = lambda a, b: gate(j, a, b)
    start = (j + 7.0) / 39.0
    gl = exp(-(((j - 4.0) / 5.98) ** 2))
    if ARC in ("will", "skiff", "swan"):
        # Lean into the last turn, then unroll the wrist. The stem keeps travelling after
        # the blade has cleared, just as it would between the fingers, and settles near centre.
        pitch = (
            -19.0
            - 4.3 * S(-10.0, -0.25)
            + 16.2 * S(1.0, 17.0)
            + 12.7 * S(8.0, 24.0)
            - 3.0 * S(21.0, 33.0)
        )
        twist = -72.0 + 71.0 * S(-3.5, 20.5) + 7.1 * S(11.0, 22.0) - 13.4 * S(19.0, 31.0)
        yaw = 54.8 - 62.5 * S(-8.0, 14.0) + 9.0 * S(10.0, 24.0) - 2.2 * S(21.0, 30.0)
        height = (
            -0.327
            + 0.171 * S(-11.0, 2.0)
            + 0.718 * S(-1.0, 19.0)
            + 0.093 * S(13.0, 26.0)
            - 0.064 * S(20.0, 33.0)
        )
        if ARC == "will":
            yaw = -yaw
            twist = -twist
        if ARC == "swan":
            pitch += 4.2 * (1.0 - S(3.0, 21.0))
            twist += 13.1 * (1.0 - S(0.5, 17.0))
            yaw += 18.0 * (1.0 - S(-1.0, 12.0))
            height += 0.067 * (1.0 - S(4.0, 16.0))
    elif ARC == "reed":
        pitch = -29.5 + 18.8 * S(-3.0, 15.5) + 17.4 * S(7.0, 24.0) - 3.1 * S(20.0, 31.0)
        twist = -31.0 - 23.0 * S(-9.0, 3.5) + 61.7 * S(2.0, 21.0) - 11.8 * S(18.0, 32.0)
        yaw = 48.0 - 53.7 * S(-7.0, 13.8) + 6.6 * S(11.0, 23.0) - 1.25 * S(22.0, 30.0)
        height = (
            -0.127
            + 0.153 * S(-8.0, 6.4)
            + 0.548 * S(0.6, 18.0)
            + 0.078 * S(13.0, 24.0)
            - 0.057 * S(21.0, 32.0)
        )
    elif ARC == "willow":
        pitch = (
            -25.6 - 5.0 * S(-7.0, 1.0) + 25.0 * S(0.4, 18.1) + 13.2 * S(9.0, 23.0) - 4.1 * S(18.0, 32.0)
        )
        twist = 55.0 - 16.3 * S(-9.0, 4.0) - 46.8 * S(1.0, 17.8) + 10.6 * S(15.0, 30.0)
        yaw = -67.0 + 68.0 * S(-10.0, 14.3) + 3.6 * S(9.0, 20.0) - 5.1 * S(14.5, 28.0)
        height = (
            -0.101
            + 0.119 * S(-9.0, 4.0)
            + 0.483 * S(1.1, 17.8)
            + 0.087 * S(12.0, 24.0)
            - 0.048 * S(19.0, 31.0)
        )
    else:
        pitch = -16.0 - 11.0 * S(-8.0, 0.1) + 28.0 * S(2.0, 19.0) + 6.0 * S(8.0, 26.0)
        twist = -12.0 - 22.0 * S(-9.0, 6.0) + 39.0 * S(3.0, 19.0) - 8.0 * S(14.0, 29.0)
        yaw = 76.0 - 83.0 * S(-8.0, 13.0) + 10.0 * S(11.0, 23.0) - 4.0 * S(20.0, 29.0)
        height = -0.048 + 0.087 * S(-5.0, 8.0) + 0.48 * S(3.0, 17.0) + 0.065 * S(14.0, 27.0)
    x, y, z = map(radians, (pitch, twist, yaw))
    m = -0.04 * sin(2.0 * math.pi * start + 1.3) - 0.022
    dx = -(0.565 + 0.154 * gl) * sin(z) * cos(x) + m
    if ARC in ("will", "skiff", "swan"):
        dx -= 0.082 * (1.0 - S(-4.0, 16.0)) * (-1.0 if ARC == "will" else 1.0)
    dy = 0.246 + 0.096 * gl - 0.241 * S(-3.0, 17.0) - 0.059 * S(11.0, 30.0)
    return (dx, dy, height), (x, y, z)


def view(f):
    j = f - 566.0
    S = lambda a, b: gate(j, a, b)
    start = (j + 7.0) / 39.0
    (dx, dy, h), r = arc(f)
    tilt = radians(31.3 - 8.3 * S(0.0, 22.0) + 2.26 * S(20.0, 31.0))
    # Follow only the waterline's motion in depth. A small lateral move preserves the arc.
    tx = 0.481 * dx + 0.022 * sin(3.0 * start + 0.71)
    ty = -0.095 + 0.192 * (1 - S(-4.0, 13.0)) - 0.084 * S(2.0, 16.0) + 0.168 * S(16.0, 31.0)
    tz = 0.017 + 0.487 * S(2.0, 20.0)
    length = 8.61 - 0.97 * start - 1.924 * S(14.0, 31.0)
    look = (tx, ty, tz)
    pos = (tx + 0.127 * (1.0 - S(-4.0, 20.0)), ty - sin(tilt) * length, tz + cos(tilt) * length)
    focus = (dx, dy - 0.117, 0.203 + 0.437 * S(4.0, 22.0))
    return pos, look, focus
