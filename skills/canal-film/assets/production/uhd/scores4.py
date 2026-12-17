"""Export music-only 24-bit album masters from the approved instrument bus. Film soundtracks are separate."""

from master import *
import numpy as np, soundfile as sf
import player16 as player


def score_name(k):
    return f"{k}_{NAMES[k]}_純配樂.flac"


def score(k):
    x, sr = sf.read(REF / k / "music.wav")
    assert x.shape == (L, 2) and sr == SR
    y = player.balance(x)
    assert np.isfinite(y).all() and np.abs(y).max() < 0.95
    rng = np.random.default_rng(161216 + ord(k))
    a = np.rint(y * (2**23) + rng.random(y.shape) - rng.random(y.shape)).astype("int32") << 8
    directory = STAGE / "原聲"
    directory.mkdir(exist_ok=True, parents=True)
    master = ST / (k + "score.wav")
    sf.write(master, a, SR, subtype="PCM_24")
    path = directory / score_name(k)
    run(
        ff
        + [
            "-i",
            master,
            "-map_metadata",
            "-1",
            "-c:a",
            "flac",
            "-sample_fmt",
            "s32",
            "-bits_per_raw_sample",
            "24",
            "-compression_level",
            "8",
            "-metadata",
            "album=一水間 · 揚州　原聲",
            "-metadata",
            "title=" + NAMES[k],
            "-metadata",
            "track=" + str("BC".index(k) + 1),
            "-metadata",
            "genre=Soundtrack",
            "-metadata",
            "comment=純配樂　私人欣賞",
            path,
        ]
    )
    b, sr = sf.read(path, dtype="int32")
    assert np.array_equal(a, b) and sr == SR
    print(path.name, len(b), sf.info(path).subtype, filehash(path), flush=True)


if __name__ == "__main__":
    for tag in NAMES:
        score(tag)
