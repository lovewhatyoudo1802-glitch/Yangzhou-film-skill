"""Evaluate delivered encoding at full 3840 x 2160 against each original 12-bit reel.
One decoder for the source, two independent colour conversions to the corresponding 4:2:0 grid."""

from master import *
import re
from statistics import mean
from codec4 import SDR, part


def readlog(path):
    return [
        float(re.search(r"All:([0-9.]+)", x)[1])
        for x in path.read_text("utf8").splitlines()
        if "All:" in x
    ]


def check(j):
    a, b = REELS[j]
    hd = "Archive"
    names = ["avc", hd.lower()]
    filenames = [f"{n}{j}_ssim.txt" for n in names]
    location = ST / "measure"
    location.mkdir(exist_ok=True)
    flt = (
        "[0:v]split[high][eight];[high]"
        + SDR
        + ",format=yuv420p10le[ref10];[eight]"
        + SDR
        + ",format=yuv420p[ref8];[1:v][ref8]ssim=stats_file="
        + filenames[0]
        + "[mp];[2:v][ref10]ssim=stats_file="
        + filenames[1]
        + "[mk]"
    )
    cmd = ff + [
        "-threads",
        "3",
        "-i",
        reel(j),
        "-threads",
        "2",
        "-i",
        part(j, "AVC"),
        "-threads",
        "2",
        "-i",
        part(j, hd),
        "-filter_complex_threads",
        "3",
        "-filter_complex",
        flt,
        "-map",
        "[mp]",
        "-map",
        "[mk]",
        "-an",
        "-f",
        "null",
        "-",
    ]
    sp.run(
        [str(t) for t in cmd],
        cwd=location,
        check=True,
        creationflags=getattr(sp, "CREATE_NO_WINDOW", 0) | getattr(sp, "BELOW_NORMAL_PRIORITY_CLASS", 0),
    )
    for name, fn in zip(names, filenames):
        v = readlog(location / fn)
        assert len(v) == b - a, (name, len(v))
        print(
            "reel",
            j,
            name,
            len(v),
            "SSIM mean",
            round(mean(v), 6),
            "min",
            min(v),
            "at",
            a + v.index(min(v)),
            flush=True,
        )
        if min(v) < 0.95:
            print("review", [i + a for i, x in enumerate(v) if x < 0.95])


if __name__ == "__main__":
    for t in sys.argv[1:]:
        if t.isnumeric():
            check(int(t))
