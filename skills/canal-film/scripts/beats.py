"""Measure acoustic attacks, editorial cuts and adjacent picture changes for both editions."""

import argparse
import csv
import sys
from pathlib import Path

import numpy as np
from release import ASSETS, HOP, MP4, PLAN, SR, F, N, ff, need

# Reuse the detector that was used for the approved production.
sys.path.insert(0, str(ASSETS / "production" / "edit"))
from alignment16 import analyse


def pictures(file):
    w, h = 160, 90
    data = ff(
        "-threads",
        "5",
        "-i",
        file,
        "-map",
        "0:v:0",
        "-an",
        "-filter_threads",
        "3",
        "-vf",
        f"scale={w}:{h}:flags=area,format=gray",
        "-f",
        "rawvideo",
        "pipe:1",
        capture=True,
    )
    y = np.frombuffer(data, "u1").reshape(-1, h, w)
    need(len(y) == N, "Bad picture length")
    diffs = np.abs(np.diff(y.astype(np.int16), axis=0)).mean(axis=(1, 2))
    return np.r_[0, diffs]


def check(folder, report=None, max_ms=20):
    change = pictures(folder / MP4["B"])
    cuts = {q["start"] for q in PLAN["shots"][1:]}
    rows = []
    warnings = []
    for k in MP4:
        file = folder / MP4[k]
        q = analyse(file)
        sync = {
            int(f): None if offset is None else round(offset * 1000 / F, 2)
            for f, cut, offset, *_ in q
            if cut
        }
        need(set(sync) == cuts, "Detector and plan have different cuts")
        delta = [abs(t) for t in sync.values() if t is not None]
        bad = {f: dt for f, dt in sync.items() if dt is None or abs(dt) > max_ms}
        sound = ff(
            "-i", file, "-map", "0:a:0", "-f", "f32le", "-ar", SR, "-ac", 2, "pipe:1", capture=True
        )
        pcm = np.frombuffer(sound, "<f4").reshape(-1, 2)[: N * HOP]
        need(len(pcm) == N * HOP and np.isfinite(pcm).all(), "Short audio or invalid samples")
        tail = 10 * np.log10(np.mean(pcm[-SR // 2 :] ** 2) + 1e-14)
        print(
            k,
            "cuts",
            len(cuts),
            "worst ms",
            max(delta, default=None),
            "last 500 ms dBFS",
            round(float(tail), 2),
            "review",
            bad,
            flush=True,
        )
        if bad or tail < -50:
            warnings.append((k, bad, float(tail)))
        for f, cut, offset, v, pre, post in q:
            rows.append(
                [
                    k,
                    f,
                    "cut" if cut else "motion/phrase",
                    round(f / F, 3),
                    None if offset is None else round(offset * 1000 / F, 2),
                    v,
                    pre,
                    post,
                    round(float(change[round(f)]), 4),
                ]
            )
    holds = np.flatnonzero(change[1:] == 0) + 1
    print("Identical adjacent luma thumbnails (inspect, not an automatic failure)", holds.tolist())
    if report:
        with report.open("x", encoding="utf-8-sig", newline="") as out:
            w = csv.writer(out)
            w.writerow(
                [
                    "edition",
                    "frame",
                    "kind",
                    "seconds",
                    "attack_ms",
                    "strength",
                    "pre_dbfs",
                    "post_dbfs",
                    "picture_mad",
                ]
            )
            w.writerows(rows)
    if warnings:
        raise SystemExit(f"Inspect offsets or the tail: {warnings}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("source", type=Path)
    ap.add_argument("--report", type=Path, help="New CSV file")
    ap.add_argument("--max-ms", type=float, default=20)
    opt = ap.parse_args()
    check(opt.source.resolve(), opt.report, opt.max_ms)
