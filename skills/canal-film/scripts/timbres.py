"""Sample-free reading of the recorded performance tables. This is an animatic, not the original mix."""

import csv
import math
import wave
from pathlib import Path

import numpy as np
from release import ff, info, need

# Instrument families, contact strength, release and stereo position.
# The B and C tables hold different performances, including pickup and pressure events.
VOICES = {
    "zheng": ("pluck", 1.0, 0.48, 0.16),
    "qin": ("pluck", 0.72, 0.56, -0.12),
    "yang": ("hammer", 0.53, 0.31, -0.25),
    "low": ("low", 0.85, 0.36, 0.0),
    "pressure": ("touch", 0.48, 0.14, 0.01),
    "bowlong": ("bow", 0.35, 0.15, -0.23),
    "bow": ("bow", 0.52, 0.082, 0.22),
    "vc": ("pluck", 0.61, 0.27, 0.25),
    "reed": ("air", 0.61, 0.18, -0.18),
    "fl": ("air", 0.82, 0.13, 0.18),
    "air": ("air", 0.52, 0.19, 0.13),
    "drop": ("bell", 0.39, 0.56, 0.20),
    "pl": ("pluck", 0.87, 0.32, -0.14),
    "click": ("wood", 0.27, 0.065, -0.13),
}


def smooth(t):
    p = np.clip(t, 0, 1)
    return p * p * (3.0 - 2.0 * p)


def voice(k, note, d, v, bend, rate, rng):
    family, level, release, pan = VOICES[k]
    count = math.ceil((d + release) * rate)
    t = np.arange(count) / rate
    f = 440 * 2 ** ((note - 69) / 12)
    continuous = family in {"air", "bow"}
    shift = bend * smooth((t - 0.016) / max(0.04, d * 0.52))
    if continuous:
        shift += 0.044 * np.sin(2 * np.pi * t * (4.6 + rng.random())) * smooth(t / 0.16)
    else:
        shift += 0.083 * np.exp(-t * 55)
    phase = np.cumsum(2 ** (shift / 12)) * (2 * np.pi * f / rate)
    tail = 1 - smooth((t - d) / release)
    # A weighted onset changes the inharmonic upper partials more than the body.
    if family == "touch":
        body = np.sin(phase) + 0.62 * np.sin(2.018 * phase) + 0.18 * np.sin(3.02 * phase)
        core = body * np.exp(-17 * t) + 0.55 * np.sin(5.02 * phase) * np.exp(-46 * t)
    elif family == "wood":
        core = (np.sin(phase) + 0.44 * np.sin(phase * 2.68)) * np.exp(-56 * t)
    elif continuous:
        breath = np.convolve(rng.normal(0, 1, count), np.ones(11) / 11, mode="same")
        body = np.sin(phase)
        if family == "air":
            body += 0.16 * np.sin(phase * 2 + 0.3) + 0.071 * np.sin(phase * 3) + breath * 0.045
        else:
            body += (
                0.33 * np.sin(phase * 2 + 0.7) + 0.18 * np.sin(phase * 3 + 0.2) + 0.09 * np.sin(phase * 4)
            )
        core = body * (0.80 + 0.2 * np.exp(-8 * t)) * (1 + 0.024 * np.sin(t * 31))
    else:
        if family == "low":
            a = (1.0, 0.34, 0.15, 0.055)
        elif family == "bell":
            a = (0.88, 0.15, 0.15, 0.05)
        else:
            a = (1.0, 0.35 if k == "qin" else 0.49, 0.27, 0.16, 0.09, 0.041)
        stiff = {"hammer": 0.00051, "bell": 0.0012, "pluck": 0.000124}.get(family, 0.00003)
        core = np.zeros_like(t)
        for j, weight in enumerate(a, 1):
            h = j * (1 + stiff * (j * j - 1))
            if f * h > rate * 0.445:
                continue
            touch = 1 if j == 1 else 0.4 + 0.62 * v
            decay = (1.38 + 0.52 * j + 0.16 * j * j) * (0.82 + f / 2050)
            core += weight * touch * np.sin(h * phase + 0.073 * j) * np.exp(-decay * t)
        if family in {"pluck", "hammer"}:
            core += 0.14 * v * np.sin(phase * 4.047) * np.exp(-66 * t)
    attack = (0.026 if family == "bow" else 0.018) if continuous else 0.002
    amp = level * v**1.22 * smooth(t / attack) * tail
    return core * amp, pan


def synth(table: Path, code, frames, rate, fps, target):
    hop = rate // fps
    n = frames * hop
    mix = np.zeros((n, 2), dtype="float64")
    rng = np.random.default_rng(161216 + ord(code))
    with table.open(encoding="utf-8-sig") as source:
        for i, row in enumerate(csv.DictReader(source), 1):
            k = row["instrument"]
            fields = [
                float(row[q]) for q in ("on_frame", "start", "duration_f", "note", "touch", "slide")
            ]
            cue, start, d, note, touch, bend = fields
            need(k in VOICES and all(map(math.isfinite, fields)), (table.name, i, "voice"))
            need(
                0 <= cue < frames
                and 0 < d <= fps * 10
                and 12 <= note <= 117
                and 0 <= touch <= 255
                and -12 <= bend <= 12
                and abs(start - cue) < fps,
                (table.name, i, "invalid note"),
            )
            at = round(start * hop)
            z, pan = voice(k, note, d / fps, min(1.45, touch / 82), bend, rate, rng)
            lo = max(at, 0)
            hi = min(n, at + len(z))
            if hi <= lo:
                continue
            mix[lo:hi] += z[lo - at : hi - at, None] * np.sqrt([1 - pan, 1 + pan])
    # Short, asymmetric reflections. Leave the rests intact and release to sample N-1.
    direct = mix.copy()
    for delay, gain in ((0.037, 0.087), (0.061, 0.061), (0.107, 0.042), (0.189, 0.024), (0.286, 0.015)):
        offset = round(delay * rate)
        if offset < n:
            mix[offset:] += direct[:-offset, ::-1] * gain
    peak = np.max(np.abs(mix))
    need(peak > 0 and np.isfinite(peak), "Empty or invalid score")
    mix = np.tanh(mix * (0.117 / (np.mean(mix**2) ** 0.5)))
    mix *= 0.858 / np.max(np.abs(mix))
    tail = min(round(0.17 * rate), n)
    mix[-tail:] *= smooth(np.linspace(1, 0, tail))[:, None]
    with wave.open(str(target), "wb") as out:
        out.setparams((2, 2, rate, n, "NONE", ""))
        out.writeframes(np.rint(mix * 32767).astype("<i2").tobytes())


def music_file(source, frames, rate, fps, out):
    meta = info(source)["streams"]
    need(len(meta) == 1 and meta[0]["codec_type"] == "audio", "Provide an audio-only file")
    target = frames * (rate // fps)
    ff("-i", source, "-map", "0:a:0", "-ar", rate, "-ac", 2, "-c:a", "pcm_s16le", out)
    with wave.open(str(out), "rb") as w:
        need(w.getnframes() == target, f"{source.name} needs exactly {target} samples per channel")
