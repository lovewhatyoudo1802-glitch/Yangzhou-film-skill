"""Project a range of the edit into an editorial check or a lossless, slice-checked mezzanine.
All master inputs are original negatives. No frame replacement on failure."""

from pathlib import Path
import time, sys, os, subprocess as sp
import numpy as np
from concurrent.futures import ThreadPoolExecutor
from collections import deque
import argparse
from camera import Deck, source_path as negative_file, read
from moves import CYCLES, LIVE
from edit import *


def source_path(f, test=False):
    q = frame(f)
    k = q.key
    if k in LIVE:
        p = (
            Path("cache/current")
            / ("lastLight" if k == "dusk" else "lantern" if k == "spire" else k)
            / ("%04d.npy" % (f - q.start))
        )
        if not test or p.is_file():
            return p
        if k == "dusk":
            return negative_file(round(position(f)))
    if k in CYCLES and original.KEY[k].n != q.n:
        # The scanner retains the frame numbers assigned on the day of the take.
        p = Path("cache" if k == "fan" else "cache/finale") / dailies(k, f)
        if not test or p.exists():
            return p
    return negative_file(round(position(f)))


def take(f, test=False):
    p = source_path(f, test)
    return np.load(p) if p.suffix == ".npy" else read(p, True)
