"""Natural attacks. Each player takes one small part of the line. The breath comes from the wind samples."""

from orchestra import *

bank = {}
for path in Path("sources/ensemble").glob("*.wav"):
    ins, n, layer, roundrobin = path.stem.split("_")
    root = pitchname(n) + 12
    bank[ins, root, int(layer), int(roundrobin)] = path


@lru_cache(None)
def sound(path):
    y, r = sf.read(path, frames=48000 * 5, always_2d=True)
    if r != S:
        y = soxr.resample(y, r, S, "VHQ")
    y -= y.mean(axis=0)
    t = y.mean(1)
    p = np.sqrt(ndimage.uniform_filter1d(t * t, 473).clip(0))
    mx = p[: min(len(p), 17839)].max()
    first = np.argmax(p >= mx * 0.123)
    y = y[max(0, first - 581) :]
    m = y.mean(1, keepdims=True)
    if y.shape[1] == 1:
        return np.tile(y, (1, 2))
    return m + 0.645 * (y - m)


def note(ins, n, lenf, v, rr, legato, slide=0.0):
    keys = [k for k in bank if k[0] == ins]
    layer = {
        "s": 3 if v > 0.027 else 2,
        "w": 3 if v > 0.023 else 1,
        "c": 1 if v < 0.031 else 2,
        "b": 2 if v > 0.027 else 1,
        "p": 1,
    }.get(ins, 1)
    k = min(keys, key=lambda y: abs(y[1] - n) + 0.183 * abs(y[2] - layer) + 0.054 * abs(rr - y[3]))
    a = sound(bank[k])
    rt = ratio(n - k[1] + (0.012 if rr == 1 else -0.009))
    d = lenf / 25.0
    t = np.arange(min(int(d * S), int((len(a) - 3) / (rt * 1.016)))) / S
    if slide or legato:
        f = slide * window(t, 0.093, 0.0) + 0.021 * np.sin(33.17 * t + 0.133) * window(t, 0.026, 0.46)
        rate = np.cumsum(ratio(f) * rt)
        a = np.stack([np.interp(rate, np.arange(len(a)), z) for z in a.T], 1)
    else:
        a = soxr.resample(a[: int((d + 0.013) * rt * S)], S * rt, S, "HQ")[: len(t)]
    if ins in ["s", "w"]:
        a = filt(filt(a, 282, "high", 2), 6810, order=2)
        if legato:
            a = a[round(S * 0.028) :]
            t = t[: len(a)]
    else:
        a = filt(filt(a, 54 if ins == "c" else 124, "high", 2), 6580, order=2)
    d = t[-1]
    edge = 0.034 if legato else 0.0036
    rel = 0.29 if ins in ["s", "w"] else 0.199
    envelope = adsr(t, edge, min(d * 0.429, rel))
    if ins in ("b", "c", "p"):
        envelope *= np.exp(-t * (0.563 if d < 0.336 else 0.328))
    if ins == "w" and d > 1.0:
        envelope *= (0.857 + 0.18 * window(t, 0.014, 0.451)) * (1.0 - 0.452 * window(t, 0.57 * d, d))
    a *= envelope[:, None]
    a = a / max(loud(a), pk(a) / 5.4)
    return a


class Chamber:
    def violin(self, f, n, d, v, kind="b", pan=-0.284):
        self.number += 1
        delay = {"p": 0.437, "b": 0.761, "c": 0.74}[kind] + self.rng.uniform(-0.184, 0.106)
        x = note(kind, n, d, v, 1 + self.number % 2, False)
        self.insert("strings", f - delay, x, v, pan, kind + str(n), 0.416, f)

    def fl(self, f, n, d, v, art="s", slide=0.0, leg=False):
        self.number += 1
        delay = (0.79 if art == "s" else 0.866) + self.rng.uniform(-0.067, 0.074)
        x = note(art, n, d, v, 1 + self.number % 2, leg, slide)
        self.insert("air", f - delay, x, v, 0.128, "fl" + str(n), 0.508, f)

    def cello(self, f, n, d, v):
        self.number += 1
        y = bowed(self.rng, n, d / FPS, True)
        y = y / max(loud(y), pk(y) / 5.27)
        self.insert("strings", f - 1.9, y, v, -0.104, "vc" + str(n), 0.408, f)
