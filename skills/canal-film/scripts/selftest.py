"""Offline acceptance tests. Everything generated lives in a private, temporary directory."""

import argparse
import ast
import csv
import json
import os
import shutil
import subprocess as sp
import sys
import wave
from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory

from production import GROUPS, inputs
from release import ASSETS, CASE, HOP, KNOWN, PLAN, F, L, N, digest, ff, info, need

HERE = Path(__file__).resolve().parent
SKILL = HERE.parent


def static():
    seen = set()
    for src in SKILL.rglob("*.py"):
        ast.parse(src.read_text(encoding="utf8"))
    for doc in [SKILL / "SKILL.md", *list((SKILL / "references").glob("*.md"))]:
        import re

        for url in re.findall(r"\]\(([^)]+)\)", doc.read_text("utf8")):
            path = url.split("#", 1)[0]
            if path and "://" not in path:
                need((doc.parent / path).exists(), (doc.name, path))
    rows = list(inputs(GROUPS))
    need(
        Counter(r["group"] for r in rows) == dict(sound=65, picture=450, plates=128, models=7),
        "manifest counts",
    )
    for row in rows:
        path = Path(row["path"])
        need(not path.is_absolute() and ".." not in path.parts and path not in seen, path)
        need(len(bytes.fromhex(row["sha256"])) == 32 and int(row["bytes"]) > 0, path)
        seen.add(path)
    sys.path.insert(0, str(ASSETS / "production/edit"))
    import dec16

    need(
        [(s.k, s.start, s.end) for s in dec16.timeline]
        == [(s["id"], s["start"], s["end"]) for s in PLAN["shots"]],
        "production time map",
    )
    need(
        N == 1020
        and len(PLAN["shots"]) == 51
        and len(PLAN["internal"]) == 21
        and len(PLAN["gallery"]) == 35
        and len(PLAN["legends"]) == 13,
        "shot counts",
    )
    need(
        L == 1958400
        and HOP == 1920
        and PLAN["internal"] == dec16.internal
        and PLAN["poem"] == dec16.first,
        "cue clock",
    )
    with (CASE / "timecodes.csv").open(encoding="utf-8-sig") as f:
        for shot, record in zip(PLAN["shots"], list(csv.reader(f))[1:], strict=True):
            first, last = map(int, record[2:4])
            need((first, last + 1) == (shot["start"], shot["end"]), record)
            need(int(record[6]) == first * HOP and int(record[7]) == (last + 1 - first) * HOP, record)
    # These are authored coincidences of this study, not requirements for new projects.
    targets = {s["start"] for s in PLAN["shots"][1:]}
    targets.update(PLAN["poem"] + PLAN["internal"] + [941, 952, 963])
    for tag, count in {"B": 523, "C": 609}.items():
        with (CASE / f"{tag}.csv").open(encoding="utf8") as src:
            rows = list(csv.DictReader(src))
        need(len(rows) == count and all(0 <= float(r["on_frame"]) < N for r in rows), tag)
        missing = targets.difference(float(r["on_frame"]) for r in rows)
        need(not missing, f"{tag} missing score cues at {sorted(missing)}")
    need(len(KNOWN["files"]) == 5, "delivery manifest")
    print("OK · clock / shots / scores / local links / asset manifest", flush=True)


def invoke(*args, fail=None):
    cmd = [sys.executable, "-B", str(HERE / args[0]), *map(str, args[1:])]
    p = sp.run(cmd, capture_output=True, check=False, env={**os.environ, "PYTHONUTF8": "1"})
    message = (p.stdout + p.stderr).decode("utf8", errors="replace")
    need(
        (p.returncode == 0) if fail is None else (p.returncode != 0 and fail in message), message[-1600:]
    )


def exercise(tmp):
    import numpy as np
    from PIL import Image

    work = tmp / "試剪 with space"
    sample = tmp / "完整"
    invoke("preview.py", "init", work)
    invoke("preview.py", "check", work)
    invoke("preview.py", "render", sample, "--project", work, "--width", 320)
    for tag in "BC":
        file = sample / (tag + ".mp4")
        video, track = info(file)["streams"]
        need(int(video["nb_frames"]) == N and int(track["duration_ts"]) == L, tag)
        ff("-i", file, "-map", "0", "-f", "null", "-")
    need(digest(sample / "B.mp4") == digest(sample / "C.mp4"), "visual drift")
    need(digest(sample / "B.mp4", "a:0") != digest(sample / "C.mp4", "a:0"), "duplicate audio")
    # A replacement still, a real motion clip, and two custom PCM files. No dependencies on the old drive.
    p = work / "timeline.json"
    local = work / "media"
    Image.linear_gradient("L").rotate(15).convert("RGB").save(local / "巷子.png")
    shutil.copyfile(sample / "B.mp4", local / "motion.mp4")
    plan = dict(
        fps=F,
        sample_rate=48000,
        frames=25,
        shots=[
            dict(id="alley", label="巷口", start=0, end=12, file="media/巷子.png", zoom=[1.02, 1.13]),
            dict(id="drop", label="水滴", start=12, end=25, file="media/motion.mp4", in_seconds=7.94),
        ],
        audio={k: f"media/{k}.wav" for k in "BC"},
    )
    for k, hz in zip("BC", [220, 330]):
        with wave.open(str(local / (k + ".wav")), "wb") as fp:
            fp.setparams((2, 2, 48000, 48000, "NONE", ""))
            z = np.sin(2 * np.pi * hz * np.arange(48000) / 48000)
            fp.writeframes(np.repeat((z * 5300).astype("<i2"), 2).tobytes())

    def write():
        p.write_text(json.dumps(plan, ensure_ascii=False), encoding="utf8")

    write()
    invoke("preview.py", "render", tmp / "custom", "--project", work, "--width", 320)
    need(int(info(tmp / "custom/B.mp4")["streams"][0]["nb_frames"]) == 25, "custom duration")
    invoke("preview.py", "init", work, fail="FileExistsError")
    plan["shots"][1]["start"] = 13
    write()
    invoke("preview.py", "check", work, fail="Gap")
    plan["shots"][1].update(start=12, in_seconds=40.68)
    write()
    invoke("preview.py", "render", tmp / "short", "--project", work, "--width", 320, fail="too short")
    plan["shots"][1]["file"] = "../完整/B.mp4"
    write()
    invoke("preview.py", "check", work, fail="Expect a file under")
    # A blank project must remain usable without either Yangzhou score, motif or an audio track.
    fresh = tmp / "新題材"
    invoke("preview.py", "init", fresh, "--blank")
    need({q.name for q in fresh.iterdir()} == {"media", "timeline.json", "worksheet.md"}, "starter")
    need((fresh / "worksheet.md").read_bytes() == (SKILL / "references/worksheet.md").read_bytes(), "sheet")
    source = fresh / "timeline.json"
    cards = json.loads(source.read_text("utf8"))
    need(cards["audio"] is None and all(r.get("card") for r in cards["shots"]), "no case footage")
    invoke("preview.py", "check", fresh)
    silent = tmp / "無聲"
    invoke("preview.py", "render", silent, "--project", fresh, "--width", 320)
    (stream,) = info(silent / "silent.mp4")["streams"]
    need(stream["codec_type"] == "video" and int(stream["nb_frames"]) == cards["frames"], "silent")
    need(len(list(silent.glob("*.mp4"))) == 1, "unexpected variants")
    with (silent / "edit.csv").open(encoding="utf-8-sig") as file:
        need(all(r["media"] == "card" for r in csv.DictReader(file)), "card log")
    # Retiming and a single audio-only source. The picture must survive the audio change unaltered.
    cards.update(fps=24, frames=24, shots=[
        dict(id="dawn", start=0, end=9, card=True, label="First light"),
        dict(id="read", start=9, end=24, file="media/巷子.png"),
    ])
    shutil.copyfile(local / "巷子.png", fresh / "media/巷子.png")
    shutil.copyfile(local / "B.wav", fresh / "media/環境.wav")

    def save():
        source.write_text(json.dumps(cards, ensure_ascii=False), encoding="utf8")

    save()
    mute = tmp / "空間"
    invoke("preview.py", "render", mute, "--project", fresh, "--width", 320)
    cards["audio"] = "media/環境.wav"
    save()
    mix = tmp / "單軌"
    invoke("preview.py", "render", mix, "--project", fresh, "--width", 320)
    video, audio = info(mix / "mix.mp4")["streams"]
    need(int(video["nb_frames"]) == 24 and int(audio["duration_ts"]) == 48000, "mix duration")
    need(digest(mute / "silent.mp4") == digest(mix / "mix.mp4"), "replacing sound altered picture")
    need(len(list(mix.glob("*.mp4"))) == 1, "unexpected audio variants")
    ff("-i", mix / "mix.mp4", "-map", "0", "-f", "null", "-")
    cards["shots"][0]["file"] = "media/巷子.png"
    save()
    invoke("preview.py", "check", fresh, fail="choose card or media")
    del cards["shots"][0]["file"]
    cards["audio"] = "../完整/B.mp4"
    save()
    invoke("preview.py", "check", fresh, fail="Expect a file under")
    cards["audio"] = "media/環境.wav"
    cards["frames"] = cards["shots"][-1]["end"] = 23
    save()
    invoke("preview.py", "render", tmp / "錯長", "--project", fresh, "--width", 320, fail="46000 samples")
    print("OK · blank worksheet / silent cards / one track / unchanged picture / mismatched media")
    invoke("production.py", "init", tmp / "studio")
    invoke("production.py", "check", tmp / "studio", "--groups", "sound", fail="缺少")
    print(
        "OK · shared picture / separate scores / local substitution / invalid cuts / short source / path limits"
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--render", action="store_true", help="Exercise blank, silent, single-track and two-score edits with local media"
    )
    parser.add_argument("--scratch", type=Path, help="Existing temporary parent writable by FFmpeg")
    args = parser.parse_args()
    static()
    if args.render:
        with TemporaryDirectory(prefix="canal-test-", dir=args.scratch) as t:
            exercise(Path(t).resolve())
