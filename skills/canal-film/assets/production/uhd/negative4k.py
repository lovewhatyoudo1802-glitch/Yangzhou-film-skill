"""Rephotograph the approved Cycles animation at 3840x2160. Never change the reference render."""

from pathlib import Path
import sys, bpy, os

HOME = Path(__file__).resolve().parents[1]
REF = HOME.parent / "review16c" / "code"
sys.path.insert(0, str(REF))
import closeb as shots

shots.P = HOME
D = HOME / "lenses"
D.mkdir(exist_ok=True, parents=True)
jobs = sys.argv[sys.argv.index("--") + 1 :]
W = 3840


def needs(f):
    path = D / f"{f:04d}.png"
    if not path.is_file():
        return True
    with path.open("rb") as h:
        h.seek(16)
        assert h.read(9) == bytes.fromhex("00000f000000087010"), path
        h.seek(-8, 2)
        assert h.read(4) == b"IEND", path
    return False


def take(k, start, end, idx, samples):
    todo = [i for i in range(start, end) if needs(i)]
    if todo:
        shots.shoot(k, {idx: todo}, "lenses", W, samples)


if "needle" in jobs:
    take("needle", 573, 582, 2, 96)
import lens3

for key, lo, hi, ns in [("fan", 600, 627, 106), ("cut", 684, 700, 87), ("paper", 732, 764, 91)]:
    if key in jobs:
        take(key, lo, hi, 1, ns)
if "qiong" in jobs:
    import fold3

    fold3.P = HOME
    scene = fold3.start()
    fold3.main(scene)
    fold3.shoot(scene, [n for n in range(700, 732) if needs(n)], "lenses", W, 96)
if "lantern" in jobs:
    import lanternb as lt

    lt.P = HOME
    lt.setup()
    lt.build()
    lt.street()
    lt.shooting()
    s = lt.s
    s.cycles.adaptive_min_samples = 18
    s.cycles.samples = 94
    s.render.resolution_x = W
    s.render.resolution_y = 2160
    for f in range(648, 660):
        if not needs(f):
            continue
        s.frame_set(f)
        s.render.filepath = str(D / ("%04d.png" % f))
        bpy.ops.render.render(write_still=True)
print("4K negatives", jobs, "complete", flush=True)
