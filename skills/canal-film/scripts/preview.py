"""Make a portable A/B animatic. The shipped plan is executable without the private production inputs."""

import argparse
import csv
import re
import shutil
import subprocess as sp
import tempfile
from pathlib import Path

from motif import ease, motif
from PIL import Image, ImageOps
from release import CASE, FF, MUSIC, digest, ff, info, load, need
from timbres import music_file, synth

MOTION = {s["id"]: s for s in load(CASE / "timeline.json")["shots"]}


def init(folder):
    folder.mkdir(parents=True, exist_ok=False)
    (folder / "media").mkdir()
    for name in ("timeline.json", "B.csv", "C.csv"):
        shutil.copyfile(CASE / name, folder / name)
    print("Edit", folder / "timeline.json")


def media(base, name):
    p = (base / name).resolve()
    need(p.is_relative_to(base) and p.is_file(), f"Expect a file under {base}: {name}")
    return p


def validate(plan, project):
    fps, sr, n = [plan[k] for k in ("fps", "sample_rate", "frames")]
    need(
        all(type(x) == int and x > 0 for x in (fps, sr, n)) and sr == 48000 and sr % fps == 0,
        "Use 48 kHz and a frame rate that divides it",
    )
    cursor = 0
    ids = set()
    for s in plan["shots"]:
        name = s["id"]
        need(re.fullmatch(r"[a-z][a-z0-9_-]{0,63}", name) and name not in ids, name)
        ids.add(name)
        need(
            type(s["start"]) == type(s["end"]) == int and s["start"] == cursor and s["end"] > cursor,
            f"Gap, overlap or zero-length shot {name} at {cursor}",
        )
        cursor = s["end"]
        if "file" in s:
            p = media(project, s["file"])
            need(p.suffix.lower() in (".png", ".jpg", ".jpeg", ".webp", ".mov", ".mp4", ".mkv"), p)
            need(0 <= s.get("in_seconds", 0) < 86400, "in_seconds")
            need(
                len(s.get("focus", [0.5, 0.5])) == 2 and all(0 <= x <= 1 for x in s.get("focus", [])),
                "focus",
            )
            z = s.get("zoom", [1.0, 1.08])
            need(len(z) == 2 and all(1 <= q <= 4 for q in z), "zoom")
        else:
            need(s.get("art", name) in MOTION, f"{name}: supply file or art")
    need(cursor == n, "Last end must equal frames")
    for entry in ("internal", "poem"):
        ticks = plan.get(entry, [])
        need(all(type(v) == int and 0 <= v < n for v in ticks) and ticks == sorted(set(ticks)), entry)
    caps = plan.get("chapters", [])
    if caps:
        ticks = [q[0] for q in caps]
        need(ticks == sorted(set(ticks)) and ticks[0] == 0 and ticks[-1] < n, "Chapter positions")
    return fps, sr, n


def still(p, s, w, h, count):
    with Image.open(p) as f:
        image = ImageOps.exif_transpose(f).convert("RGB")
    ax, ay = s.get("focus", [0.5, 0.5])
    z1, z2 = s.get("zoom", [1.0, 1.08])
    iw, ih = image.size
    for j in range(count):
        t = ease((j + 0.5) / count)
        scale = min(iw / w, ih / h) / (z1 + (z2 - z1) * t)
        rw, rh = w * scale, h * scale
        x = (iw - rw) * ax
        y = (ih - rh) * ay
        yield image.resize(
            (w, h), Image.Resampling.LANCZOS, box=(x, y, min(x + rw, iw), min(y + rh, ih))
        ).tobytes()


def clip(p, s, w, h, count, fps):
    # Decode the whole motion at the requested clock. Never park on the last frame of a short take.
    vf = f"fps={fps},scale={w}:{h}:force_original_aspect_ratio=increase:flags=lanczos,crop={w}:{h},format=rgb24"
    cmd = FF + [
        "-protocol_whitelist",
        "file,pipe",
        "-ss",
        str(s.get("in_seconds", 0)),
        "-i",
        str(p),
        "-an",
        "-map",
        "0:v:0",
        "-vf",
        vf,
        "-frames:v",
        str(count),
        "-f",
        "rawvideo",
        "pipe:1",
    ]
    proc = sp.Popen(cmd, stdout=sp.PIPE)
    try:
        for i in range(count):
            buf = proc.stdout.read(w * h * 3)
            need(len(buf) == w * h * 3, f"{s['id']} too short, got {i}/{count} frames")
            yield buf
        need(proc.wait() == 0, f"Decoder failed: {p}")
    finally:
        if proc.poll() is None:
            proc.kill()
        proc.stdout.close()
        proc.wait()


def board(s, w, count, plan, face):
    art = s.get("art", s["id"])
    ref = MOTION[art]
    # Original motion is authored in film frames. Retime within the selected shot only.
    for i in range(count):
        t = (i + 0.5) / count
        f = ref["start"] + t * (ref["end"] - ref["start"]) - 0.5
        f = max(ref["start"], min(ref["end"] - 1, f))
        yield motif(dict(ref, label=s.get("label", s["id"])), f, w, plan, face).tobytes()


def picture(project, plan, w, face, out, fps, crf):
    h = w * 9 // 16
    keys = ",".join(str(s["start"] / fps) for s in plan["shots"])
    cmd = FF + [
        "-f",
        "rawvideo",
        "-pix_fmt",
        "rgb24",
        "-s",
        f"{w}x{h}",
        "-framerate",
        str(fps),
        "-i",
        "pipe:0",
        "-an",
        "-vf",
        "scale=in_range=pc:out_range=tv:out_color_matrix=bt709:flags=lanczos+accurate_rnd,format=yuv420p,setsar=1",
        "-color_range",
        "tv",
        "-colorspace",
        "bt709",
        "-color_trc",
        "bt709",
        "-color_primaries",
        "bt709",
        "-c:v",
        "libx264",
        "-threads",
        "5",
        "-preset",
        "veryfast",
        "-crf",
        str(crf),
        "-force_key_frames",
        keys,
        "-video_track_timescale",
        "48000",
        str(out),
    ]
    proc = sp.Popen(cmd, stdin=sp.PIPE)
    try:
        for s in plan["shots"]:
            count = s["end"] - s["start"]
            if "file" in s:
                f = media(project, s["file"])
                iterator = (
                    clip(f, s, w, h, count, fps)
                    if f.suffix.lower() in (".mov", ".mp4", ".mkv")
                    else still(f, s, w, h, count)
                )
            else:
                iterator = board(s, w, count, plan, face)
            for pixels in iterator:
                proc.stdin.write(pixels)
    finally:
        proc.stdin.close()
        status = proc.wait()
    need(status == 0, "Picture encoding failed")


def render(project, out, w, font, music, crf):
    plan = load(project / "timeline.json")
    fps, rate, n = validate(plan, project)
    need(320 <= w <= 3840 and w % 32 == 0, "width must be a multiple of 32 between 320 and 3840")
    if font:
        need(font.is_file(), font)
    need(not project.is_relative_to(out), "Do not write over the project")
    out.mkdir(parents=True, exist_ok=False)
    hashes = {}
    with tempfile.TemporaryDirectory(dir=out, prefix="renders-") as temp:
        t = Path(temp)
        movie = t / "picture.mp4"
        picture(project, plan, w, str(font) if font else None, movie, fps, crf)
        for k in ("B", "C"):
            wav = t / (k + ".wav")
            if music:
                music_file(music / MUSIC[k], n, rate, fps, wav)
            elif "audio" in plan:
                music_file(media(project, plan["audio"][k]), n, rate, fps, wav)
            else:
                synth(project / (k + ".csv"), k, n, rate, fps, wav)
            dest = out / (k + ".mp4")
            ff(
                "-i",
                movie,
                "-i",
                wav,
                "-map",
                "0:v:0",
                "-map",
                "1:a:0",
                "-c:v",
                "copy",
                "-c:a",
                "aac",
                "-b:a",
                "256k",
                "-metadata",
                "title=Animatic " + k,
                "-movie_timescale",
                rate,
                "-video_track_timescale",
                rate,
                "-movflags",
                "+faststart",
                dest,
            )
            v, a = info(dest)["streams"]
            need(
                int(v["nb_frames"]) == n and int(a["duration_ts"]) == n * (rate // fps),
                "Duration mismatch",
            )
            hashes[k] = [digest(dest), digest(dest, "a:0")]
            print(k, w, n, "frames", n * (rate // fps), "samples", flush=True)
        need(hashes["B"][0] == hashes["C"][0], "Preview images differ")
        need(hashes["B"][1] != hashes["C"][1], "Preview audio is identical")
    with (out / "edit.csv").open("x", encoding="utf-8-sig", newline="") as file:
        wr = csv.writer(file)
        wr.writerow(["id", "label", "first", "exclusive_end", "first_sample", "samples", "media"])
        for s in plan["shots"]:
            wr.writerow(
                [
                    s["id"],
                    s.get("label", ""),
                    s["start"],
                    s["end"],
                    s["start"] * (rate // fps),
                    (s["end"] - s["start"]) * (rate // fps),
                    "local" if "file" in s else "drawing",
                ]
            )
    print("Shared picture", hashes["B"][0])


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    sub = cli.add_subparsers(required=True, dest="action")
    for k in ("init", "check", "render"):
        p = sub.add_parser(k)
        if k != "render":
            p.add_argument("project", type=Path)
        else:
            p.add_argument("output", type=Path)
            p.add_argument("--project", type=Path, default=CASE)
            p.add_argument("--font", type=Path, help="Optional CJK font, otherwise Roman labels")
            p.add_argument(
                "--music", type=Path, help="Use the two retained pure scores from a release folder"
            )
            p.add_argument("--width", type=int, default=640)
            p.add_argument("--crf", type=int, choices=range(8, 29), default=17)
    a = cli.parse_args()
    project = a.project.resolve()
    if a.action == "init":
        init(project)
    elif a.action == "check":
        print("fps, Hz, frames", validate(load(project / "timeline.json"), project))
    else:
        render(project, a.output.resolve(), a.width, a.font, a.music, a.crf)


if __name__ == "__main__":
    main()
