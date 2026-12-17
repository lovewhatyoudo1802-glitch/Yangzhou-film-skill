"""Two stereo AAC editions encoded once from the approved mixes. Separate dual audio HEVC from 24-bit masters."""

from master import *
from codec4 import part
from decimal import Decimal

CHAPTERS = [
    (0, "詩入雕版"),
    (181, "州字入水"),
    (324, "由湖入席"),
    (504, "一線穿花"),
    (684, "一剪成橋"),
    (764, "月照揚州"),
]


def sequence(kind):
    lines = ["ffconcat version 1.0"]
    extra = []
    for j, (lo, hi) in enumerate(REELS):
        f = part(j, kind)
        desc = probe(f)["streams"][0]
        assert int(desc["duration_ts"]) == (hi - lo) * HOP
        head = run(
            [
                "ffprobe",
                "-v",
                "error",
                "-select_streams",
                "v:0",
                "-show_entries",
                "stream=extradata_hash",
                "-show_data_hash",
                "sha256",
                "-of",
                "csv=p=0",
                f,
            ],
            True,
        )
        assert "SHA256" in head.decode()
        extra.append(head)
        lines.extend(["file " + f.relative_to(ST).as_posix(), f"duration {(hi - lo) / 25:.6f}"])
    print("headers", kind, len(set(extra)), extra[0].decode().strip(), flush=True)
    assert len(set(extra)) == 1
    traj = ST / (kind + ".ffconcat")
    traj.write_text("\n".join(lines) + "\n", "utf-8")
    return ["-f", "concat", "-safe", "0", "-auto_convert", "0", "-i", traj]


def chapters():
    blocks = [";FFMETADATA1"]
    for (i, name), j in zip(CHAPTERS, [r[0] for r in CHAPTERS[1:]] + [END]):
        blocks.extend(
            ["[CHAPTER]", "TIMEBASE=1/1000", f"START={i * 40}", f"END={j * 40}", "title=" + name]
        )
    meta = ST / "markers.ffmeta"
    meta.write_text("\n".join(blocks) + "\n", encoding="utf8")
    return meta


def mp4():
    seq = sequence("AVC")
    hashes = []
    for tag in NAMES:
        f = STAGE / film(tag)
        label = tag + "〈" + NAMES[tag] + "〉"
        p = ST / ("proof" + tag + ".mp4")
        run(
            ff
            + seq
            + [
                "-i",
                demo(tag),
                "-map",
                "0:v:0",
                "-map",
                "1:a:0",
                "-map_metadata",
                "-1",
                "-map_chapters",
                "-1",
                "-c:v",
                "copy",
                "-c:a",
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
                "48000",
                "-movie_timescale",
                "48000",
                p,
            ]
        )
        val = probe(p)
        a = val["streams"]
        assert len(a) == 2 and all(int(s["duration_ts"]) == L and s["start_pts"] == 0 for s in a), a
        assert int(a[0]["nb_frames"]) == END
        assert streamhash(p, "a:0") == streamhash(demo(tag), "a:0")
        hashes.append(streamhash(p))
        assert len(set(hashes)) == 1
        p.replace(f)
        print("wrapped", f.name, round(f.stat().st_size / 1e6, 1), "MB", flush=True)


def mkv():
    seq = sequence("Archive")
    p = ST / "proofdual.mkv"
    run(
        ff
        + seq
        + [
            "-i",
            mix("B"),
            "-i",
            mix("C"),
            "-f",
            "ffmetadata",
            "-i",
            chapters(),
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
            "-c:v",
            "copy",
            "-c:a",
            "flac",
            "-compression_level",
            "8",
            "-frame_size:a",
            "1920",
            "-sample_fmt",
            "s32",
            "-bits_per_raw_sample",
            "24",
            "-cluster_time_limit",
            "1000",
            "-cues_to_front",
            "1",
            p,
        ]
    )
    d = probe(p)
    assert len(d["streams"]) == 3 and len(d["chapters"]) == len(CHAPTERS)
    assert [item.get("tags", {}).get("title") for item in d["chapters"]] == [k for f, k in CHAPTERS]
    assert Decimal(d["format"]["duration"]) == Decimal("40.8")
    for i, k in enumerate(NAMES):
        assert streamhash(p, "a:" + str(i), True) == streamhash(mix(k), "a:0", True)
    f = STAGE / DUAL
    p.replace(f)
    print("wrapped", f.name, round(f.stat().st_size / 1e6, 1), "MB", flush=True)


if __name__ == "__main__":
    STAGE.mkdir(exist_ok=True)
    check_reference()
    locked = json.loads((ST / "locked.json").read_text("utf8"))
    for k in NAMES:
        assert filehash(mix(k)) == locked[k]["wav"]
    if "AVC" in sys.argv:
        mp4()
    if "HEVC" in sys.argv:
        mkv()
