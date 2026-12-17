"""Private screening editions selected 16 December. Frame zero and audio sample zero coincide."""

from pathlib import Path
import sys, os, time, hashlib, json, subprocess as sp
import shutil

HERE = Path(__file__).resolve().parent
ST = HERE.parent
ROOT = ST.parents[1]
REF = ST.parent / "review16c"
SRC = REF / "code"
sys.path.insert(0, str(SRC))
os.chdir(ROOT)
for k in ("YZ_UNTITLED", "YZ_OLD_BIRDS", "YZ_360", "YZ_336", "YZ_FINAL", "YZ_PRINT"):
    os.environ.pop(k, None)
from dec16 import END, F, SR, HOP, timeline, starts, which, internal, OUT as DEMOS

assert (F, END, SR, HOP) == (25, 1020, 48000, 1920)
W = 3840
H = 2160
L = END * HOP
NAMES = {"B": "撥水", "C": "追月"}
STAGE = ST / "成片_4K"
FINAL = ROOT / "成片_4K"
NAME = "一水間_揚州_"
BOOK = "00_一水間.html"


def film(tag):
    return NAME + tag + "_" + NAMES[tag] + "_4K.mp4"


DUAL = NAME + "雙音軌_4K.mkv"


def demo(tag):
    return ST / (tag + ".m4a")


def mix(tag):
    return REF / tag / "mix.wav"


def filehash(file):
    with Path(file).open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def check_reference():
    for tag in NAMES:
        for source in [mix(tag), REF / tag / "music.wav"]:
            if not source.is_file():
                raise FileNotFoundError(source)
            wave = probe(source)["streams"][0]
            assert int(wave["sample_rate"]) == SR and wave["channels"] == 2
            assert int(wave["duration_ts"]) == L and wave["time_base"] == "1/48000"


def run(args, capture=False):
    return sp.run(
        [str(i) for i in args],
        check=True,
        stdout=sp.PIPE if capture else None,
        creationflags=getattr(sp, "CREATE_NO_WINDOW", 0),
    ).stdout


def probe(file, extra=[]):
    return json.loads(
        run(
            [
                "ffprobe",
                "-v",
                "error",
                "-show_entries",
                "stream:stream_tags:format:format_tags:chapter:chapter_tags",
                *extra,
                "-of",
                "json",
                file,
            ],
            True,
        )
    )


ff = ["ffmpeg", "-hide_banner", "-v", "error", "-xerror", "-nostdin", "-y"]


def streamhash(file, key="v:0", decode=False):
    codec = ["-c", "copy"] if not decode else ["-c:a", "pcm_s24le", "-ar", "48000"]
    return (
        run(ff + ["-i", file, "-map", "0:" + key] + codec + ["-hash", "sha256", "-f", "hash", "-"], True)
        .strip()
        .decode()
        .partition("=")[-1]
    )


def logjson(obj, path):
    Path(path).write_text(json.dumps(obj, ensure_ascii=False, indent=2, default=str), "utf8")


RANGE = [0, 181, 324, 504, 600, 684, 764, 930, END]
REELS = [(i, j) for i, j in zip(RANGE, RANGE[1:])]
PLATES = set(range(573, 582)) | set(range(600, 627)) | set(range(648, 660)) | set(range(684, 764))
assert len(PLATES) == 128


def plate(i):
    return ST / "lenses" / ("%04d.png" % i)


def reel(j):
    return ST / "rgb" / f"p{j}.mkv"


def ready(n):
    p = plate(n)
    if not p.is_file():
        return False
    with p.open("rb") as r:
        header = r.read(26)
        if len(header) != 26:
            return False
        if header[16:] != bytes.fromhex("00000f00000008701002"):
            return False
        r.seek(-8, 2)
        return r.read(4) == b"IEND"


if __name__ == "__main__":
    check_reference()
    track_info = {}
    for tag in NAMES:
        m = mix(tag)
        d = demo(tag)
        run(
            ff
            + [
                "-i",
                m,
                "-map",
                "0:a:0",
                "-c:a",
                "aac",
                "-ar",
                "48000",
                "-b:a",
                "320k",
                "-aac_coder",
                "twoloop",
                "-movie_timescale",
                "48000",
                d,
            ]
        )
        assert int(probe(d)["streams"][0]["duration_ts"]) == L
        assert probe(m)["streams"][0]["duration_ts"] == L
        track_info[tag] = dict(
            wav=filehash(m),
            music=filehash(REF / tag / "music.wav"),
            aac=streamhash(d, "a:0"),
            pcm=streamhash(m, "a:0", True),
        )
    print(track_info)
    logjson(track_info, ST / "locked.json")
    print("frame rate", F, "end", END, "scenes", len(timeline), "reels", REELS, flush=True)
