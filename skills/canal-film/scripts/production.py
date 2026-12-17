"""Optional source-level rebuild of the Yangzhou edition. All writes stay in a new work tree."""

import argparse
import csv
import hashlib
import os
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parent / "assets" / "production"
MARKER = ".canal-film-studio"
GROUPS = ("picture", "sound", "plates", "models")
EDIT = Path("一水間/cache/review16c/code")
UHD = Path("一水間/cache/edition16/code")


def inputs(groups):
    with (SOURCE / "inputs.tsv").open(encoding="utf-8") as fp:
        for row in csv.DictReader(fp, delimiter="\t"):
            if row["group"] in groups:
                yield row


def safe(work, name):
    path = (work / name).resolve()
    if not path.is_relative_to(work) or path == work:
        raise ValueError(f"Unsafe path {name}")
    return path


def verify(work, groups, strict=False):
    problems = []
    checked = 0
    for row in inputs(groups):
        path = safe(work, row["path"])
        checked += 1
        if not path.is_file():
            problems.append("缺少 " + row["path"])
        elif strict:
            with path.open("rb") as f:
                digest = hashlib.file_digest(f, "sha256").hexdigest()
            if digest != row["sha256"]:
                problems.append("內容有變 " + row["path"])
    print(f"{','.join(groups)}   {checked} 項   {len(problems)} 項待查", flush=True)
    if problems:
        raise SystemExit("\n".join(problems[:12]) + "\n完整清單見 assets/production/inputs.tsv")


def init(work):
    work.mkdir(parents=True, exist_ok=False)
    for section, out in (("edit", EDIT), ("uhd", UHD), ("models", Path("一水間/code"))):
        shutil.copytree(SOURCE / section, work / out, ignore=shutil.ignore_patterns("__pycache__"))
    for row in inputs(GROUPS):
        safe(work, row["path"]).parent.mkdir(parents=True, exist_ok=True)
    # Builders live one level below the project root. Blender needs its own pure-Python helpers.
    for name in (
        "cycles_device.py",
        "exposure.py",
        "inkpaths.py",
        "camera.py",
        "flight.py",
        "beatlens.py",
        "moves.py",
        "trace.py",
        "ripples.py",
        "finishing.py",
        "edit.py",
        "dec16.py",
    ):
        shutil.copyfile(work / EDIT / name, work / "一水間/code" / name)
    for pattern in ("*.vert", "*.glsl"):
        for p in (work / EDIT).glob(pattern):
            shutil.copyfile(p, work / "一水間/code" / p.name)
    (work / MARKER).write_text("canal-film/1\n", "utf8")
    print(work)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument(
        "action",
        choices=(
            "init",
            "check",
            "score",
            "negatives",
            "render",
            "encode",
            "compare",
            "package",
            "verify",
            "all",
        ),
    )
    p.add_argument("work", type=Path, help="Dedicated workspace created by init")
    p.add_argument("--groups", nargs="+", choices=GROUPS, default=["sound", "picture", "plates"])
    p.add_argument("--strict", action="store_true", help="Also check private input hashes")
    p.add_argument("--reels", type=int, nargs="+", choices=range(8), default=list(range(8)))
    p.add_argument("--blender", default="blender")
    p.add_argument(
        "--jobs",
        nargs="+",
        choices=["needle", "fan", "cut", "paper", "qiong", "lantern"],
        default=["needle", "fan", "cut", "paper", "qiong", "lantern"],
    )
    a = p.parse_args()
    work = a.work.resolve()
    if a.action == "init":
        return init(work)
    if not (work / MARKER).is_file() or (work / MARKER).read_text("utf8").strip() != "canal-film/1":
        raise SystemExit("請先用 init 建立新的獨立工作目錄。")
    if a.action == "check":
        return verify(work, a.groups, a.strict)
    if not __debug__ or os.environ.get("PYTHONOPTIMIZE"):
        raise SystemExit("Do not disable production assertions with -O or PYTHONOPTIMIZE")
    if not shutil.which("ffmpeg") or not shutil.which("ffprobe"):
        raise SystemExit("ffmpeg and ffprobe are required on PATH")
    wd = work / "一水間"
    uhd, ed = work / UHD, work / EDIT
    stage = uhd.parent / "成片_4K"
    env = {k: v for k, v in os.environ.items() if not k.startswith("YZ_")}
    env.update(PYTHONUTF8="1", PYTHONDONTWRITEBYTECODE="1")

    def run(*cmd):
        print("▶", *cmd, flush=True)
        subprocess.run(list(map(str, cmd)), check=True, cwd=wd, env=env)

    def task(name, *args):
        run(sys.executable, uhd / (name + ".py"), *args)

    def want(name):
        return a.action == name or a.action == "all"

    if want("score"):
        verify(work, ["sound"], a.strict)
        run(sys.executable, ed / "relief3.py", "go")
        run(sys.executable, ed / "alignment16.py", "B", "C")
    if a.action == "negatives":
        verify(work, ["models"], a.strict)
        run(
            a.blender,
            "--background",
            "--factory-startup",
            "--disable-autoexec",
            "--python-exit-code",
            "9",
            "--python",
            uhd / "negative4k.py",
            "--",
            *a.jobs,
        )
    if want("render"):
        verify(work, ["picture", "plates"], a.strict)
        task("reels", *a.reels)
    if want("encode"):
        task("codec4", "AVC", *a.reels, "Archive", *a.reels)
    if want("compare"):
        task("texturecheck", *a.reels)
    if want("package"):
        task("master")
        task("mux4", "AVC", "HEVC")
        task("scores4")
        print("輸出", stage)
    if want("verify"):
        task("chaptercheck")
        run(sys.executable, HERE / "release.py", "audit", stage)
        run(sys.executable, HERE / "beats.py", stage)


if __name__ == "__main__":
    main()
