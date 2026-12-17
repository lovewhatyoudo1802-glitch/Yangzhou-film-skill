"""Smooth one-piece eye and shank. Dual cells share a single vertex."""

import numpy as np


def smooth(x):
    return x * x * (3.0 - 2 * x)


def s(a, b, t):
    return smooth(((t - a) / (b - a)).clip(0, 1))


def cast():
    h = 0.00275
    X = np.arange(-0.1941, 0.1945, h, dtype="f4")
    Y = np.arange(-1.4341, 0.865, h, dtype="f4")
    Z = np.arange(-0.0951, 0.098, h, dtype="f4")
    x, y, z = np.ix_(X, Y, Z)
    A = np.abs(x)
    size = 0.113 + 0.006 * np.cos(y * 6.34 - 0.9)
    top = np.maximum(0.0, y - 0.604) * 0.691
    lower = np.minimum(0.0, y + 0.254) * 0.613
    u = np.sqrt((A / size) ** 2 + (top / 0.115) ** 2 + (lower / 0.115) ** 2) * size - size
    r = 0.054 + 0.011 * s(0.30, -0.39, y) + 0.003 * np.cos(y * 8.0)
    arch = np.sqrt(u * u + (z * 0.894) ** 2) - r
    b = 0.117 + 0.031 * s(-0.742, -0.528, y)
    k = np.maximum(y + 0.519, 0.0) * 0.873
    shank = np.sqrt(x * x + k * k + (z * 1.65) ** 2) - b
    sm = 0.062
    phi = np.minimum(shank, arch) - 0.25 * sm * np.maximum(0.0, 1.0 - np.abs(shank - arch) / sm) ** 2
    phi = np.maximum(phi, -1.38 - y)
    phi[:, 0, :] = 1
    phi[:, -1, :] = 1
    # Common shared vertex is the average of all sign changes around the cell.
    sign = phi < 0.0
    cells = np.zeros(tuple(n - 1 for n in phi.shape), np.uint8)
    for v in np.ndindex(2, 2, 2):
        a = sign[tuple(slice(i, j - 1 + i) for i, j in zip(v, phi.shape))]
        cells += a.astype("u1")
    cells = np.where((cells > 0) & (cells < 8))
    idx = np.full(phi.shape, -1, dtype="i4")
    idx[cells] = np.arange(len(cells[0]))
    accum = np.zeros((len(cells[0]), 3), "f4")
    hits = np.zeros((len(accum), 1), "f4")
    faces = []
    for a in range(3):
        e = np.zeros(3, dtype="i4")
        e[a] = 1
        b = np.roll(e, 1)
        c = np.roll(e, 2)
        P = np.array(np.where(np.diff(sign, axis=a))).T
        edge0 = phi[tuple(P.T)]
        edge1 = phi[tuple((P + e).T)]
        V = P + e * ((edge0 / (edge0 - edge1))[:, None])
        winding = []
        for shift in [b + c, c, np.zeros(3, "i4"), b]:
            i = idx[tuple((P - shift).T)]
            assert i.min() >= 0
            accum[i] += V
            hits[i] += 1.0
            winding.append(i)
        quads = np.stack(winding, 1)
        q = edge0 > 0.0
        quads[q] = quads[q, ::-1]
        faces.append(quads)
    vertices = (accum / hits) * h + np.array([X[0], Y[0], Z[0]])
    return vertices.astype("f4"), np.vstack(faces).astype("i4")


if __name__ == "__main__":
    v, f = cast()
    print(v.shape, f.shape)
