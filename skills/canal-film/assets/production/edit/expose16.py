"""Map input time to the shot clock. The 4K path replaces selected plates."""

from dec16 import *
from camera import Deck
import encode, camera, captions
import numpy as np, subprocess as sp, sys, time, os
from PIL import Image, ImageDraw
from concurrent.futures import ThreadPoolExecutor
from collections import deque


def readAt(n):
    s = which(n)
    i = n - s.start
    k = s.k
    sid = "wang" if k == "zhou" else "ledge" if k in MORPH else k
    o = edit.original.KEY[sid]
    ratio = (o.n - 1) / (s.n - 1)
    z = None
    if (600 <= n < 627 or 684 <= n < 764) and (P / "lenses" / ("%04d.png" % n)).is_file():
        z = camera.read(P / "lenses" / ("%04d.png" % n), True)
    elif (336 <= n < 348 or 360 <= n < 372) and not os.getenv("YZ_OLD_BIRDS"):
        name = os.environ.get("YZ_336", "wings") if n < 348 else os.environ.get("YZ_360", "canal")
        z = np.load(P / "live" / name / ("%04d.npy" % (i - 12)), mmap_mode="r")
    elif k in ("prologue", "wake"):
        z = np.load(Path("cache/review16/live") / k / ("%04d.npy" % i))
    elif k == "sanwan":
        z = np.load(P / "live" / "sanwan.npy", mmap_mode="r")
    elif k == "lift":
        z = np.load(P / "live" / "lift" / ("%04d.npy" % i), mmap_mode="r")
    elif k in MORPH or k in ("dusk", "ledge"):
        z = np.load(PREV / "live" / ("lastLight" if k == "dusk" else k) / ("%04d.npy" % i), mmap_mode="r")
    elif k == "cherry" and n >= 648:
        z = camera.read(PREV / "lantern" / ("%04d.png" % n), True)
    elif n in close_lenses:
        z = camera.read(PREV / "lenses" / ("%04d.png" % n), True)
    elif k in encode.CYCLES + encode.LIVE:
        assert edit.KEY[k].n == s.n, (k, s.n)
        z = encode.take(edit.KEY[k].start + i)
    if k == "cross":
        # Finish the red paper sweep at the second pulse. Then open the lens out over the lake.
        fr = [
            0.0,
            2.41,
            4.16,
            5.69,
            7.34,
            9.07,
            11.21,
            14.15,
            20.36,
            25.81,
            30.07,
            33.88,
            37.27,
            40.51,
            43.63,
            47.0,
        ]
        slope = (fr[min(i + 1, 15)] - fr[max(i - 1, 0)]) / (1 if i in (0, 15) else 2)
        return o.start + fr[i], z, slope
    return o.start + ratio * i, z, ratio


def draw(frames, width=768, taps=4, deep=False):
    d = Deck(width, deep, taps)
    queue = deque()

    def run():
        n, task = queue.popleft()
        f, z, r = task.result()
        d.review_frame = n
        return n, captions.apply(d.capture(f, z, r), n, width, deep)

    with ThreadPoolExecutor(max_workers=4) as tp:
        for n in frames:
            queue.append((n, tp.submit(readAt, n)))
            if len(queue) >= 6:
                yield run()
        while queue:
            yield run()
