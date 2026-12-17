"""Seek into the two archive tracks at the actual chapter boundaries and compare the samples."""

from master import *
from mux4 import CHAPTERS
from codec4 import part
import numpy as np, soundfile as sf


def jump(movie, f):
    return ["-ss", str(f / F), "-threads", "3", "-i", movie]


def visible(movie, f):
    return (
        run(
            ff
            + jump(movie, f)
            + [
                "-map",
                "0:v:0",
                "-frames:v",
                "1",
                "-an",
                "-pix_fmt",
                "yuv420p10le",
                "-f",
                "hash",
                "-hash",
                "sha256",
                "-",
            ],
            True,
        )
        .decode()
        .strip()
    )


def check(folder, prefix=False):
    file = ST / "prefix_Archive.mkv" if prefix else folder / DUAL
    waves = [sf.read(mix(t), dtype="int32")[0] for t in NAMES]
    records = []
    for f, name in CHAPTERS[: 2 if prefix else len(CHAPTERS)]:
        idx = next(i for i, (a, b) in enumerate(REELS) if a <= f < b)
        packed = visible(file, f)
        source = visible(part(idx, "Archive"), f - REELS[idx][0])
        assert packed == source and packed.startswith("SHA256=")
        item = {"chapter": name, "seconds": f / F, "image": packed}
        for i, k in enumerate(NAMES):
            pcm = run(
                ff
                + jump(file, f)
                + [
                    "-map",
                    f"0:a:{i}",
                    "-t",
                    "0.16",
                    "-vn",
                    "-ar",
                    "48000",
                    "-c:a",
                    "pcm_s32le",
                    "-f",
                    "s32le",
                    "pipe:1",
                ],
                True,
            )
            y = np.frombuffer(pcm, "<i4").reshape(-1, 2)
            exp = waves[i][f * HOP : f * HOP + 4 * HOP]
            item[k] = bool(np.array_equal(y, exp))
            print(name, f / F, k, len(y), item[k], flush=True)
            assert item[k], (f, i, len(y), len(exp))
        records.append(item)
    logjson(records, ST / ("prefix_nav.json" if prefix else "chapter_seek.json"))


if __name__ == "__main__":
    check(FINAL if "final" in sys.argv else STAGE, "prefix" in sys.argv)
