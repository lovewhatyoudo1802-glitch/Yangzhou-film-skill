"""2-D capillary-gravity wave solver. Grid coordinates in dm, time in 25 fps exposures.
Follow the intersections of a silk lamina and the surface. Low, oblique light picks up the shear
at these two moving edges and the radially propagating disturbances of the falling beads."""

import numpy as np
from math import *
from pathlib import Path
import sys, os
from turnpath import gate, arc, ARC


def rotation(f):
    origin, (ax, ay, az) = arc(f)
    a, b, c, d, e, g = cos(ax), sin(ax), cos(ay), sin(ay), cos(az), sin(az)
    # extrinsic Y, X, then Z. Columns are tangent, stem direction and normal.
    M = np.array(
        [
            [e * c - g * b * d, -g * a, e * d + g * b * c],
            [g * c + e * b * d, e * a, g * d - e * b * c],
            [-a * d, b, a * c],
        ]
    )
    return M, np.array(origin)


def borne(f, pt):
    m, b = rotation(f)
    return m @ np.asarray(pt) + b


def edge(theta):
    x = cos(theta)
    y = sin(theta)
    t = theta
    h = (abs(x) ** 2.295 + abs(y) ** 2.295) ** (-1.0 / 2.295)
    x *= h
    y *= h
    x *= 0.936 + 0.061 * y - 0.026 * y * y
    x *= 1.0 + 0.00251 * sin(t * 6.0 - 0.9)
    z = 0.027 * (1.0 - x * x - y * y) + 0.0071 * x * y - 0.0085 * y + 0.006 * sin(t * 4.0 + 0.27)
    z += 0.00133 * sin(y * 18.0 + x * 4.0) * sin(24.0 * x - 1.3)
    return np.array([x * 1.182, y * 0.966, z])


GRAV = 98.1 / (25 * 25)


def drips():
    for index, (theta, f, r) in enumerate(
        [
            (2.48, 578.9, 0.0168),
            (2.87, 579.31, 0.0241),
            (3.214, 580.24, 0.0135),
            (2.24, 580.85, 0.0143),
            (2.978, 581.39, 0.0187),
            (3.079, 582.68, 0.0259),
            (2.287, 583.27, 0.0146),
            (2.013, 584.91, 0.0114),
            (0.417, 585.23, 0.0132),
            (0.206, 586.21, 0.0225),
            (0.292, 586.67, 0.01),
            (3.087, 589.31, 0.0113),
        ]
    ):
        q = pi - theta if ARC == "will" else theta
        pt = edge(q)
        p = borne(f, pt)
        p[2] -= 0.0096
        v = (p - borne(f - 0.36, pt)) / 0.36
        v[2] = max(0.0, v[2] * 0.511)
        v[0] = v[0] * 0.79 - 0.0121 * np.sign(theta - 1.57)
        v[1] = v[1] * 0.78
        if p[2] < 0.011:
            continue
        seconds = (v[2] + sqrt(v[2] * v[2] + 2 * GRAV * p[2])) / GRAV
        yield index, f, r, seconds, pt, p, v


def wetgrid(n):
    # Uniform square cell edges for the Laplacian and a sponge boundary to prevent reflections.
    sub = int(ceil(n * 0.067 / 7.2 / 0.578))
    nx = n
    d = 7.2 / (n - 1)
    ny = round(6.4 / d) + 1
    X, Y = np.meshgrid(np.linspace(-3.6, 3.6, n, dtype="f"), (np.arange(ny, dtype="f") * d - 2.57))
    target = Path("cache") / ("sweep_" + ARC + "_" + str(n) + ".npz")
    sponge = np.clip(np.minimum(3.6 - abs(X), 3.16 - abs(Y - 0.59)) / 0.54, 0.0, 1.0)
    step = 1.0 / sub
    damp = 1.0 - step * (0.054 + 2.73 * (1.0 - sponge) ** 2)
    c = (step * 0.067 / d) ** 2
    vel = np.zeros_like(X)
    z = vel.copy()
    phases = []
    est = []
    start = 548
    end = 596

    def footprint(f):
        if f >= 580.5:
            return np.zeros_like(z), np.zeros_like(z)
        mat, origin = rotation(f)
        wx, wy, wz = X - origin[0].astype("f"), Y - origin[1].astype("f"), np.float32(-origin[2])
        m = mat.astype("f")

        def proj(i):
            return m[0, i] * wx + m[1, i] * wy + m[2, i] * wz

        # Inverse-project the water surface onto the blade. Approximates the slight camber.
        ly = proj(1) / 0.966
        lx = proj(0) / np.maximum(0.51, 1.182 * (0.936 + 0.061 * ly - 0.026 * ly * ly))
        sep = proj(2) - (0.027 * (1.0 - lx * lx - ly * ly) + 0.0071 * lx * ly - 0.0085 * ly)
        width = np.clip((m[0, 2] ** 2 + m[1, 2] ** 2) ** 0.5, 0.35, 1.0).astype("f")
        t = abs(lx) ** 2.295 + abs(ly) ** 2.295
        hold = np.clip((1.084 - t) * 6.82, 0.0, 1.0)
        distance = sep / width
        # A shallow crest follows the cambered silk just behind the two advancing contact points.
        heel = hold * np.exp(-np.minimum(32.0, (distance / 0.055) ** 2))
        tips = np.exp(-np.minimum(32.0, ((t - 0.944) / 0.205) ** 2 + (distance / 0.093) ** 2))
        return heel, tips

    h0, m0 = footprint(start)
    for j in range(start, end):
        h1, m1 = footprint(j + 1)
        for i in range(sub):
            q = (i + 1) * step
            # Damped wave equation with slight high frequency diffusion.
            edge = vel[1:-1, 1:-1]
            mid = z[1:-1, 1:-1]
            lap = z[2:, 1:-1] + z[:-2, 1:-1] + z[1:-1, :-2] + z[1:-1, 2:] - 4.0 * mid
            lapv = vel[2:, 1:-1] + vel[:-2, 1:-1] + vel[1:-1, :-2] + vel[1:-1, 2:] - 4.0 * edge
            edge[:] = edge + c * lap + 0.073 * lapv
            if j < 581:
                h = h0 * (1.0 - q) + h1 * q
                k = m0 * (1.0 - q) + m1 * q
                strength = gate(j + q, 548, 556)
                # The meniscus is held to the lifting surface by capillary force.
                vel += (h * (0.0126 - z) * 0.078 + k * (0.027 - z) * 0.084) * (strength * step * 6.4)
                vel *= 1.0 - h * (0.187 * strength)
            vel *= damp
            z += vel
        h0, m0 = h1, m1
        if j + 1 >= 554 and j + 1 < 596:
            phases.append(z.copy())
            est.append((j + 1, float(z.min()), float(z.max()), float(z.std())))
    assert np.max(np.abs(phases)) < 0.098
    print(
        "grid",
        n,
        sub,
        "frames",
        len(phases),
        "start/stop/peak",
        np.round(np.array(est)[::6], 5),
        flush=True,
    )
    np.savez(target, X=X, Y=Y, waves=np.stack(phases))
    print("saved", target, flush=True)


if __name__ == "__main__":
    for k in drips():
        print("drip", k[0], "impact", round(k[1] + k[3], 2), "origin", k[5].round(2), flush=True)
    for p in sys.argv[1:]:
        wetgrid(int(p))
