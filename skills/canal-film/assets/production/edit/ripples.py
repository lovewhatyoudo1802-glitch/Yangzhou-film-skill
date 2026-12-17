"""A periodic patch of capillary-gravity waves, with deep water dispersion.
The same evolving normals light the little canal and, at a larger scale, the lake."""

from functools import lru_cache
import numpy as np
from scipy.fft import ifft2


class Swell:
    def __init__(self, n=512, size=18.0):
        m = np.fft.fftfreq(n, d=size / n) * 2.0 * np.pi
        x, y = np.meshgrid(m, m)
        x[0, 0] = 0.00001
        k = np.hypot(x, y)
        # blend a crossing breeze with the main train of ripples
        V = 3.4
        g = 9.81
        self.omega = np.sqrt(g * k + 0.000072 * k**3).astype("f4")
        costh = (0.26 * x + 0.966 * y) / k
        k2 = k * k
        density = (
            np.exp(-1.0 / (k * V**2 / g) ** 2 - k2 * 0.000171) * (0.227 + 0.773 * costh**6) / (k2**2)
        )
        g = np.random.default_rng(78337)
        a = (g.normal(size=k.shape) + 1j * g.normal(size=k.shape)) * np.sqrt(density)
        rms = np.sqrt(np.sum(np.abs(a * k) ** 2) * 0.5) / n**2
        a = a / rms
        self.base = np.stack([a * 1j * x, a * 1j * y, a], axis=0).astype("c8")

    @lru_cache(3)
    def step(self, frame):
        angle = self.omega * (0.881 * frame / 25.0)
        spec = self.base * (np.cos(angle) + 1j * np.sin(angle))
        z = ifft2(spec, axes=(-2, -1), workers=3, overwrite_x=True).real
        return np.ascontiguousarray(z.transpose(1, 2, 0).astype("f2"))
