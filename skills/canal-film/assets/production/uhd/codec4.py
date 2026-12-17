"""One projection per codec. Both AVC prints will share the encoded payload, including edit-point IDRs."""

from master import *


def part(j, kind):
    return ST / "plates" / (kind + str(j) + ".mp4")


SDR = "zscale=matrixin=gbr:matrix=709:rangein=full:range=limited:primariesin=709:primaries=709:transferin=709:transfer=709:dither=error_diffusion:chromal=left:filter=spline36"


def convert(j, kind):
    lo, hi = REELS[j]
    path = part(j, kind)
    path.parent.mkdir(exist_ok=True)
    t0 = time.monotonic()
    if path.exists():
        return
    assert reel(j).is_file()
    target = path.with_suffix(".writing.mp4")
    keys = sorted(
        {
            f - lo
            for f in starts + [220, 233, 259, 282, 336, 360, 555, 573, 618, 648, 748, 772, 952]
            if lo <= f < hi
        }
    )
    assert keys[0] == 0
    keytimes = ",".join("%.3f" % (f / 25) for f in keys)
    if kind == "AVC":
        fmt = "yuv420p"
        settings = [
            "-c:v",
            "libx264",
            "-preset",
            "slow",
            "-crf",
            "13.45",
            "-profile:v",
            "high",
            "-level:v",
            "5.1",
            "-threads:v",
            "9",
            "-maxrate",
            "158M",
            "-bufsize",
            "189M",
            "-forced-idr",
            "1",
            "-x264-params",
            "aq-mode=3:aq-strength=0.77:deblock=-1,-1:rc-lookahead=40:scenecut=0:ref=4:bframes=4:keyint=50:min-keyint=1:open-gop=0:colorprim=bt709:transfer=bt709:colormatrix=bt709:chromaloc=0",
        ]
    elif kind == "Archive":
        # Limit the quantiser on the first image of every cut. Preserve fine gold type and water grain.
        fmt = "yuv420p10le"
        settings = [
            "-c:v",
            "libx265",
            "-preset",
            "medium",
            "-crf",
            "12",
            "-tag:v",
            "hvc1",
            "-profile:v",
            "main10",
            "-forced-idr",
            "1",
            "-x265-params",
            "log-level=warning:pools=8:frame-threads=3:open-gop=0:colorprim=bt709:transfer=bt709:colormatrix=bt709:deblock=-1,-1:no-sao=1:psy-rd=1.75:psy-rdoq=1.12:level-idc=5.2:high-tier=1:vbv-maxrate=228000:vbv-bufsize=230000:qpmax=15:aq-mode=3:aq-strength=.65:ipratio=1.72:qcomp=.83:keyint=50:min-keyint=1:scenecut=0:repeat-headers=0:chromaloc=0",
        ]
    else:
        raise ValueError(kind)
    print("encoding", kind, j, lo, hi, flush=True)
    cmd = (
        ff
        + [
            "-threads:v",
            "4",
            "-i",
            reel(j),
            "-map",
            "0:v:0",
            "-an",
            "-filter_threads",
            "4",
            "-vf",
            SDR + ",format=" + fmt + ",setsar=1",
            "-pix_fmt",
            fmt,
            "-color_range",
            "tv",
            "-color_primaries",
            "bt709",
            "-color_trc",
            "bt709",
            "-colorspace",
            "bt709",
            "-chroma_sample_location",
            "left",
            "-force_key_frames",
            keytimes,
        ]
        + settings
        + [
            "-video_track_timescale",
            "48000",
            "-map_metadata",
            "-1",
            "-progress",
            ST / f"{kind}.stats",
            target,
        ]
    )
    run(cmd)
    info = probe(target)["streams"][0]
    assert (
        info["width"],
        info["height"],
        info["pix_fmt"],
        int(info["nb_frames"]),
        int(info["duration_ts"]),
        info["time_base"],
        info["start_time"],
    ) == (W, H, fmt, hi - lo, (hi - lo) * HOP, "1/48000", "0.000000"), info
    assert info["color_space"] == info["color_primaries"] == info["color_transfer"] == "bt709"
    target.replace(path)
    print(
        "encoded",
        kind,
        j,
        round((hi - lo) / (time.monotonic() - t0), 3),
        "fps",
        round(path.stat().st_size / 1e6, 2),
        "MB",
        round(int(info["bit_rate"]) / 1e6, 2),
        "Mbps",
        flush=True,
    )


if __name__ == "__main__":
    for k in sys.argv[1:]:
        if k in ["AVC", "Archive"]:
            kind = k
        else:
            convert(int(k), kind)
