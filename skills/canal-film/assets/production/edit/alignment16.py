from dec16 import *
import numpy as np, soundfile as sf
import accents as m
import sys, subprocess as sp, json


def analyse(file):
    if file.suffix == ".mp4":
        a = sp.check_output(
            [
                "ffmpeg",
                "-nostdin",
                "-hide_banner",
                "-loglevel",
                "error",
                "-i",
                str(file),
                "-map",
                "0:a:0",
                "-f",
                "f32le",
                "-ar",
                "48000",
                "-ac",
                "2",
                "pipe:1",
            ],
            creationflags=getattr(sp, "CREATE_NO_WINDOW", 0),
        )
        y = np.frombuffer(a, "<f4").reshape(-1, 2)
    else:
        y = sf.read(file, dtype="float32")[0]
    peaks = m.events(*m.onset(y))
    q = []
    for i in sorted(
        set(first + starts[1:] + internal + [86, 141.5, 220, 226.5, 233, 259, 282, 492, 941, 952, 963])
    ):
        a = m.neighbours(peaks, i - 1.38, i + 1.54)
        if len(a):
            t, v = a[np.argmax(a[:, 1])]
        else:
            t, v = 0.0, 0.0
        level = lambda start, end: round(
            float(10 * np.log10(np.mean(y[round(start * HOP) : round(end * HOP)] ** 2) + 1e-11)), 1
        )
        q.append(
            (
                i,
                "*" if i in starts else "",
                round(float(t) - i, 3) if t else None,
                round(float(v), 1),
                level(i - 1.7, i),
                level(i, i + 2.1),
            )
        )
    return q


if __name__ == "__main__":
    for var in sys.argv[1:]:
        d = P / var
        q = analyse(d / "mix.wav")
        print(
            var,
            "misses",
            len([row for row in q if row[2] is None or abs(row[2]) > 1.0]),
            "quiet",
            len([row for row in q if row[3] < 1.8]),
        )
        print(" ".join(str(z[0]) + z[1] + " " + str(z[2]) + "/" + str(z[3]) + ";" for z in q))
