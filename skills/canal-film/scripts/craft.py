"""Build four editable Cycles objects from code without a single original image or video."""

import argparse
import os
import shutil
import subprocess as sp
import sys
from pathlib import Path

from production import init

# Script, saved scene, original animation timeline (not presentation frames), review frame.
ITEMS = {
    "fan": ("swept", "漆扇迴瀾", 555, 592, 584),
    "qin": ("qin", "七弦", 64, 95, 77),
    "boat": ("boat", "畫舫", 248, 331, 248),
    "needle": ("needle", "穿針引線", 560, 583, 569),
}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("work", type=Path, help="New studio folder")
    p.add_argument("objects", nargs="+", choices=ITEMS)
    p.add_argument("--blender", default="blender", help="Blender executable")
    p.add_argument("--width", type=int, choices=[640, 960, 1280, 1920, 3840], default=960)
    p.add_argument("--samples", type=int, default=24)
    p.add_argument("--mode", choices=["scene", "still", "sequence"], default="still")
    a = p.parse_args()
    binary = shutil.which(a.blender)
    if not binary:
        raise SystemExit("Blender was not found, use --blender PATH")
    binary = Path(binary).resolve()
    if not 1 <= a.samples <= 4096:
        raise SystemExit("samples should be 1–4096")
    work = a.work.resolve()
    init(work)
    wd = work / "一水間"
    env = {k: v for k, v in os.environ.items() if not k.startswith("YZ_")}
    env.update(PYTHONUTF8="1", PYTHONDONTWRITEBYTECODE="1")

    def run(*cmd):
        sp.run(list(map(str, cmd)), check=True, cwd=wd, env=env)

    for key in dict.fromkeys(a.objects):
        script, name, first, last, hero = ITEMS[key]
        if key == "fan":
            run(sys.executable, "code/ebru.py", 18)
            run(sys.executable, "code/drifting.py", 546 if a.width > 1777 else 320)
        frames = {"scene": [], "still": [hero], "sequence": [f"{first}-{last}"]}[a.mode]
        run(
            binary,
            "--background",
            "--factory-startup",
            "--disable-autoexec",
            "--python-exit-code",
            9,
            "--python",
            wd / "code" / (script + ".py"),
            "--",
            key,
            a.width,
            a.samples,
            "save",
            *frames,
        )
        model = wd / "volume" / (name + ".blend")
        if not model.is_file() or model.stat().st_size < 1024:
            raise RuntimeError(model)
        if frames:
            for i in [hero] if a.mode == "still" else range(first, last + 1):
                image = wd / "cache" / key / f"{i:04d}.png"
                with image.open("rb") as stream:
                    header = stream.read(26)
                    stream.seek(-8, 2)
                    if (
                        not header.startswith(b"\x89PNG")
                        or int.from_bytes(header[16:20], "big") != a.width
                        or stream.read(4) != b"IEND"
                    ):
                        raise RuntimeError(image)
        print("完成", model, flush=True)


if __name__ == "__main__":
    main()
