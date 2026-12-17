"""Verify and losslessly split / reassemble the five approved files, without a review movie."""

import argparse
import hashlib
import json
import shutil
import subprocess as sp
from decimal import Decimal
from fractions import Fraction
from pathlib import Path

ASSETS = Path(__file__).resolve().parents[1] / "assets"
CASE = ASSETS / "yangzhou"


def load(file):
    return json.loads(file.read_text(encoding="utf-8"))


PLAN = load(CASE / "timeline.json")
KNOWN = load(CASE / "fingerprints.json")
F, SR, N = PLAN["fps"], PLAN["sample_rate"], PLAN["frames"]
HOP = SR // F
L = N * HOP
CHAPTERS = PLAN["chapters"]
TITLES = {"B": "撥水", "C": "追月"}
MP4 = {k: f"一水間_揚州_{k}_{title}_4K.mp4" for k, title in TITLES.items()}
MUSIC = {k: f"原聲/{k}_{title}_純配樂.flac" for k, title in TITLES.items()}
MKV = "一水間_揚州_雙音軌_4K.mkv"
PARTS = ["picture.mp4", "archive.mkv", "B.m4a", "C.m4a", "B.mix.flac", "C.mix.flac", *MUSIC.values()]
FF = ["ffmpeg", "-hide_banner", "-v", "error", "-nostdin", "-xerror", "-n"]


def need(condition, msg):
    if not condition:
        raise ValueError(str(msg))


def run(*args, capture=False):
    return sp.run([str(v) for v in args], check=True, stdout=sp.PIPE if capture else None).stdout


def ff(*params, capture=False):
    return run(*FF, *params, capture=capture)


def probe(file, *params):
    return json.loads(run("ffprobe", "-v", "error", *params, "-of", "json", file, capture=True))


def info(file):
    return probe(file, "-show_streams", "-show_format", "-show_chapters")


def packets(file, select):
    return probe(file, "-select_streams", select, "-show_entries", "packet=pts,dts,duration,flags")[
        "packets"
    ]


def sha(file):
    with file.open("rb") as source:
        return hashlib.file_digest(source, "sha256").hexdigest()


def digest(file, index="v:0", pcm=False):
    codec = ["-c:a", "pcm_s24le"] if pcm else ["-c", "copy"]
    line = ff(
        "-i", file, "-map", "0:" + index, *codec, "-f", "hash", "-hash", "sha256", "-", capture=True
    )
    return line.decode("ascii").strip().split("=")[1]


def check_video(file, archive, fast):
    data = info(file)
    v, *tracks = data["streams"]
    need(len(tracks) == (2 if archive else 1), f"{file}: track count")
    codec, pix = ("hevc", "yuv420p10le") if archive else ("h264", "yuv420p")
    expected = {
        "width": 3840,
        "height": 2160,
        "codec_name": codec,
        "pix_fmt": pix,
        "color_space": "bt709",
        "color_transfer": "bt709",
        "color_primaries": "bt709",
        "color_range": "tv",
        "avg_frame_rate": "25/1",
        "sample_aspect_ratio": "1:1",
    }
    for k, val in expected.items():
        need(v.get(k) == val, f"{file}: {k} is {v.get(k)}, expected {val}")
    need(Decimal(data["format"]["duration"]) * F == N, f"{file}: duration")
    for s in data["streams"]:
        need(Decimal(s["start_time"]) == 0, f"{file}: non-zero start")
    vpk = packets(file, "v:0")
    step = Fraction(1, F) / Fraction(v["time_base"])
    need(
        len(vpk) == N and sorted(i["pts"] for i in vpk) == [i * step for i in range(N)],
        f"{file}: video PTS",
    )
    need(all(i.get("duration") == step for i in vpk), f"{file}: frame lengths")
    dts = [q["dts"] for q in vpk if "dts" in q]
    need(all(b - a == step for a, b in zip(dts, dts[1:])), f"{file}: decoding order")
    keys = {q["pts"] / step for q in vpk if "K" in q.get("flags", "")}
    need(all(s["start"] in keys for s in PLAN["shots"]), f"{file}: cut without keyframe")
    for idx, a in enumerate(tracks):
        need(a["channels"] == 2 and int(a["sample_rate"]) == SR, f"{file}: sample rate or layout")
        if archive:
            k = list(TITLES)[idx]
            need(a["codec_name"] == "flac" and int(a["bits_per_raw_sample"]) == 24, f"{file}: FLAC depth")
            need(
                TITLES[k] in a["tags"]["title"] and a["disposition"]["default"] == int(idx == 0),
                f"{file}: track {k} order, title or default",
            )
            blocks = packets(file, f"a:{idx}")
            unit = Fraction(1, F) / Fraction(a["time_base"])
            need(
                len(blocks) == N
                and all(b["pts"] == i * unit and b["duration"] == unit for i, b in enumerate(blocks)),
                f"{file}: audio clock {idx}",
            )
        else:
            need(
                a["codec_name"] == "aac" and int(a["duration_ts"]) * Fraction(a["time_base"]) * SR == L,
                f"{file}: AAC duration",
            )
    if archive:
        caps = data["chapters"]
        need(len(caps) == len(CHAPTERS), "chapter count")
        for entry, (f, title), (end, _) in zip(caps, CHAPTERS, CHAPTERS[1:] + [[N, ""]], strict=True):
            need(
                Decimal(entry["start_time"]) * F == f
                and Decimal(entry["end_time"]) * F == end
                and entry["tags"]["title"] == title,
                f"chapter {title}",
            )
    else:
        with file.open("rb") as src:
            head = src.read(131072)
        need(
            b"moov" in head and (b"mdat" not in head or head.index(b"moov") < head.index(b"mdat")),
            f"{file}: faststart",
        )
    if not fast:
        ff("-threads", "6", "-i", file, "-map", "0", "-f", "null", "-")
    print(file.name, codec, len(vpk), "frames", len(keys), "keyframes", flush=True)
    return digest(file)


def audit(folder, *, strict=False, match=False, fast=False):
    """Strict checks whole files. Match checks elementary streams across different muxers."""
    for rel, h in KNOWN["files"].items():
        f = folder / rel
        need(f.is_file(), f"Missing {f}")
        if strict:
            need(sha(f) == h, f"SHA-256: {f}")
    table = {}
    for k in TITLES:
        movie = folder / MP4[k]
        table[k + ".avc"] = check_video(movie, False, fast)
        table[k + ".aac"] = digest(movie, "a:0")
        music = folder / MUSIC[k]
        streams = info(music)["streams"]
        a = streams[0]
        need(
            len(streams) == 1
            and a["codec_name"] == "flac"
            and a["channels"] == 2
            and int(a["sample_rate"]) == SR
            and int(a["bits_per_raw_sample"]) == 24
            and int(a["duration_ts"]) * Fraction(a["time_base"]) * SR == L,
            f"{music}: pure score",
        )
        table[k + ".score_pcm24"] = digest(music, "a:0", True)
    table["hevc"] = check_video(folder / MKV, True, fast)
    for i, k in enumerate(TITLES):
        table[k + ".mix_pcm24"] = digest(folder / MKV, f"a:{i}", True)
        need(table[k + ".score_pcm24"] != table[k + ".mix_pcm24"], f"{k}: score includes the film mix")
    need(table["B.avc"] == table["C.avc"], "The two MP4 picture streams differ")
    for field in ("aac", "score_pcm24", "mix_pcm24"):
        need(table["B." + field] != table["C." + field], f"Duplicate B and C {field}")
    if match or strict:
        need(
            table["hevc"] == KNOWN["hevc"] and table["B.avc"] == KNOWN["avc"],
            "Picture differs from the approved edition",
        )
        for k in TITLES:
            for key in ("aac", "mix_pcm24", "score_pcm24"):
                need(
                    table[k + "." + key] == KNOWN["audio"][k][key],
                    f"{k} {key} differs from the approved edition",
                )
    print(
        "OK  3840×2160 · 25 fps · 40.80 s · 1,958,400 samples/channel · 6 chapters",
        "· file SHA-256" if strict else "· approved streams" if match else "· structure",
        "· full decode" if not fast else "· quick",
        flush=True,
    )
    return table


def fresh(source, dest):
    need(not dest.is_relative_to(source), "Output must be outside the input folder")
    dest.mkdir(parents=True, exist_ok=False)
    (dest / "原聲").mkdir()
    for rel in MUSIC.values():
        shutil.copyfile(source / rel, dest / rel)


# ffprobe's Matroska packet position points at the track number of a SimpleBlock.
# For this particular, unlaced master the header is four bytes. Verify every span
# against the demuxer before saving any container-only data. Fail closed on others.
def packet_ranges(file):
    rows = probe(
        file, "-show_entries", "packet=stream_index,pos,size,data_hash", "-show_data_hash", "sha256"
    )["packets"]
    spans = []
    with file.open("rb") as src:
        for row in rows:
            pos = int(row["pos"])
            size = int(row["size"])
            offsets = (4, 0) if file.suffix == ".mkv" else (0,)
            for offset in offsets:
                src.seek(pos + offset)
                if "SHA256:" + hashlib.sha256(src.read(size)).hexdigest() == row["data_hash"]:
                    break
            else:
                raise ValueError(f"Unsupported packet layout in {file}, position {pos}")
            spans.append((pos + offset, size, row["stream_index"]))
    return sorted(spans)


def stream_files():
    return {
        MP4["B"]: ["picture.mp4", "B.m4a"],
        MP4["C"]: ["picture.mp4", "C.m4a"],
        MKV: ["archive.mkv", "B.mix.flac", "C.mix.flac"],
    }


def preserve(folder, out):
    """Keep the user's container metadata next to the private parts, never in the skill."""
    import base64

    layout = {}
    for name, tracks in stream_files().items():
        path = folder / name
        need(sha(path) == KNOWN["files"][name], "Exact mode is for the five approved files only")
        parts = packet_ranges(path)
        headers = bytearray()
        index = []
        with path.open("rb") as src:
            for start, size, channel in parts:
                gap = start - src.tell()
                need(0 <= gap <= 1048576, "Unsupported gap between packets")
                headers.extend(src.read(gap))
                src.seek(size, 1)
                index.append([gap, channel, size])
            headers.extend(src.read())
        need(len(headers) < 2**20, "Excessive container metadata")
        layout[name] = dict(index=index, metadata=base64.b64encode(headers).decode("ascii"))
    (out / "layout.json").write_text(
        json.dumps(layout, ensure_ascii=False, separators=(",", ":")), encoding="utf-8"
    )


def exact_pack(folder, out):
    import base64
    from contextlib import ExitStack

    layout = load(folder / "layout.json")
    ranges = {p: packet_ranges(folder / p) for p in PARTS if p not in MUSIC.values()}
    for name, tracks in stream_files().items():
        layout_file = layout[name]
        metadata = base64.b64decode(layout_file["metadata"], validate=True)
        ptr = 0
        positions = [iter(ranges[t]) for t in tracks]
        with ExitStack() as stack:
            files = [stack.enter_context((folder / t).open("rb")) for t in tracks]
            target = stack.enter_context((out / name).open("xb"))
            for gap, channel, length in layout_file["index"]:
                need(
                    0 <= channel < len(tracks) and 0 <= gap <= len(metadata) - ptr,
                    "Invalid container index",
                )
                pos, size, _ = next(positions[channel])
                need(size == length, "Unexpected packet size")
                target.write(metadata[ptr : ptr + gap])
                ptr += gap
                stream = files[channel]
                stream.seek(pos)
                target.write(stream.read(size))
            target.write(metadata[ptr:])
        need(all(next(it, None) is None for it in positions), "Unconsumed packets")
        need(sha(out / name) == KNOWN["files"][name], f"Byte comparison failed: {name}")
        print("Restored SHA-256", name, flush=True)
    audit(out, strict=True)


def split(folder, out, exact=False):
    ledger = audit(folder, match=True, fast=True)
    fresh(folder, out)

    def track(src, sel, target, *args):
        ff(
            "-i",
            folder / src,
            "-map",
            "0:" + sel,
            "-map_metadata",
            "-1",
            "-map_chapters",
            "-1",
            "-c",
            "copy",
            *args,
            out / target,
        )

    track(MP4["B"], "v:0", "picture.mp4", "-video_track_timescale", SR, "-movie_timescale", SR)
    track(MKV, "v:0", "archive.mkv")
    for i, k in enumerate(TITLES):
        track(MP4[k], "a:0", k + ".m4a", "-movie_timescale", SR)
        track(MKV, f"a:{i}", k + ".mix.flac")
    (out / "parts.json").write_text(
        json.dumps(
            {"streams": ledger, "files": {p: sha(out / p) for p in PARTS}}, ensure_ascii=False, indent=2
        )
        + "\n",
        encoding="utf8",
    )
    if exact:
        preserve(folder, out)
    print("Split", out, flush=True)


def chapters():
    lines = [";FFMETADATA1"]
    for (f, title), (end, _) in zip(CHAPTERS, CHAPTERS[1:] + [[N, ""]], strict=True):
        lines.extend(
            ["[CHAPTER]", "TIMEBASE=1/1000", f"START={f * 40}", f"END={end * 40}", "title=" + title]
        )
    return "\n".join(lines) + "\n"


def pack(folder, out, exact=False):
    import tempfile

    manifest = load(folder / "parts.json")
    for rel in PARTS:
        need(sha(folder / rel) == manifest["files"][rel], f"Changed part {rel}")
    if exact:
        need((folder / "layout.json").is_file(), "First use split --exact")
    fresh(folder, out)
    if exact:
        return exact_pack(folder, out)
    for k, title in TITLES.items():
        label = f"{k}〈{title}〉"
        ff(
            "-i",
            folder / "picture.mp4",
            "-i",
            folder / (k + ".m4a"),
            "-map",
            "0:v:0",
            "-map",
            "1:a:0",
            "-map_metadata",
            "-1",
            "-map_chapters",
            "-1",
            "-c",
            "copy",
            "-metadata",
            "title=一水間 · 揚州　" + label + "　4K",
            "-metadata",
            "album=一水間 · 廣陵",
            "-metadata:s:a:0",
            "handler_name=" + label,
            "-metadata:s:v:0",
            "handler_name=一水間 · 揚州",
            "-metadata:s:a:0",
            "language=zho",
            "-metadata",
            "comment=揚州・廣陵　私人放映",
            "-movflags",
            "+faststart+write_colr",
            "-video_track_timescale",
            SR,
            "-movie_timescale",
            SR,
            out / MP4[k],
        )
    with tempfile.TemporaryDirectory(dir=out) as tmp:
        cp = Path(tmp) / "chapters.ffmeta"
        cp.write_text(chapters(), encoding="utf-8", newline="\n")
        ff(
            "-i",
            folder / "archive.mkv",
            "-i",
            folder / "B.mix.flac",
            "-i",
            folder / "C.mix.flac",
            "-f",
            "ffmetadata",
            "-i",
            cp,
            "-map",
            "0:v:0",
            "-map",
            "1:a:0",
            "-map",
            "2:a:0",
            "-map_chapters",
            "3",
            "-metadata",
            "title=一水間 · 揚州　撥水與追月",
            "-metadata",
            "comment=揚州・廣陵　私人放映",
            "-metadata:s:v:0",
            "title=一水間 · 揚州　4K",
            "-metadata:s:a:0",
            "language=chi",
            "-metadata:s:a:1",
            "language=chi",
            "-metadata:s:a:0",
            "title=B〈撥水〉　古箏・簫音",
            "-metadata:s:a:1",
            "title=C〈追月〉　長笛・短弓",
            "-disposition:a:0",
            "default",
            "-disposition:a:1",
            "0",
            "-c",
            "copy",
            "-cluster_time_limit",
            1000,
            "-cues_to_front",
            1,
            out / MKV,
        )
    need(audit(out, match=True) == manifest["streams"], "Stream round trip mismatch")
    print("Lossless round trip OK", out)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    modes = p.add_subparsers(dest="mode", required=True)
    for name in ("audit", "split", "pack"):
        q = modes.add_parser(name)
        q.add_argument("source", type=Path)
        if name == "audit":
            q.add_argument("--strict", action="store_true", help="Require the original five file hashes")
            q.add_argument(
                "--match", action="store_true", help="Require approved video, AAC and decoded FLAC hashes"
            )
            q.add_argument("--fast", action="store_true", help="Skip full video decode")
        else:
            q.add_argument(
                "--exact",
                action="store_true",
                help="Save / apply private container metadata and restore all original bytes",
            )
            q.add_argument("output", type=Path, help="New directory outside source")
    args = p.parse_args()
    if args.mode == "audit":
        audit(args.source.resolve(), strict=args.strict, match=args.match, fast=args.fast)
    else:
        (split if args.mode == "split" else pack)(
            args.source.resolve(), args.output.resolve(), args.exact
        )


if __name__ == "__main__":
    main()
