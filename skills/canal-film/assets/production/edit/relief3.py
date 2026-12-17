"""A half shade of lift on the nail of the string, matched against the original 02 masters.
Weight the strike in its own partials. No edit to score, timing, or the sustained pitches."""

from playb import *
import playb

firstpass = playb.articulation


def release(a, v, roots, factor):
    firstpass(a, v, roots, factor)
    tone = np.zeros(len(a.wet))
    for f, (n, w) in roots.items():
        if f < 72 or f > 941:
            continue
        weight = min(1.0, edge_weights(f) * (w / 61) ** 0.85)
        if f in (
            72,
            128,
            181,
            220,
            233,
            246,
            259,
            272,
            324,
            336,
            348,
            360,
            396,
            444,
            546,
            564,
            582,
            600,
            618,
            636,
            684,
            700,
            732,
            764,
            804,
            814,
            844,
            874,
            910,
            930,
        ):
            weight *= 1.17
        if f < 220:
            weight *= 0.804
        if f >= 902:
            weight *= 0.834
        start = round((f - 0.46) * HOP)
        end = round((f + 3.88) * HOP)
        t = (np.arange(start, end) - f * HOP) / S
        tone[start:end] = np.maximum(
            tone[start:end],
            weight
            * window(t, -0.002, 0.006)
            * np.exp(-np.maximum(t - 0.018, 0.0) * 23.0)
            * window(t, 0.142, 0.094),
        )
    # A light upper contact returning to the core of the note on release.
    for k in ("qin", "pl", "pressure", "zheng", "vc", "bow", "yang", "low"):
        if k not in a.tracks:
            continue
        z = a.tracks[k]
        if k == "pressure":
            z += tone[:, None] * (0.123 * z + 0.227 * clean(z, 574.0, 2651.0))
        elif k == "low":
            z += tone[:, None] * (0.027 * z)
        else:
            z += tone[:, None] * (0.051 * z + 0.143 * clean(z, 723.0, 3332.0))


if __name__ == "__main__":
    playb.articulation = release
    for v in "BC":
        playb.make(v, "" if "go" in sys.argv else "edge", 1.176, "go" in sys.argv)
