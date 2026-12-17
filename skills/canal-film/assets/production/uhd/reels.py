"""Conform approved shot list to UHD. No decoded video from the trial is used in this operation."""

from master import *
import expose16 as ref
import camera, numpy as np, cv2
from concurrent.futures import ThreadPoolExecutor
from collections import deque
from dec16 import edit


def input_at(n):
    if n not in PLATES:
        return ref.readAt(n)
    assert ready(n), n
    shot = which(n)
    m = edit.original.KEY[shot.k]
    r = (m.n - 1) / (shot.n - 1)
    z = camera.read(plate(n), True)
    assert z.shape == (H, W, 3) and z.dtype == np.uint16
    return m.start + r * (n - shot.start), z, r


def frames(numbers):
    d = ref.Deck(W, True, 11)
    pending = deque()

    def capture():
        n, job = pending.popleft()
        f, z, r = job.result()
        d.review_frame = n
        raw = d.capture(f, z, r)
        assert len(raw) == 8 * W * H
        return n, ref.captions.apply(raw, n, W, True)

    with ThreadPoolExecutor(max_workers=3) as team:
        for n in numbers:
            pending.append((n, team.submit(input_at, n)))
            if len(pending) >= 4:
                yield capture()
        while pending:
            yield capture()


def project(idx):
    lo, hi = REELS[idx]
    path = reel(idx)
    path.parent.mkdir(exist_ok=True)
    target = path.with_suffix(".open.mkv")
    if path.is_file():
        print("already projected", idx, flush=True)
        return
    assert shutil.disk_usage(ST).free > 11 * 2**30
    need = [n for n in range(lo, hi) if n in PLATES and not ready(n)]
    if need:
        raise RuntimeError(("pending", need))
    cmd = ff + [
        "-f",
        "rawvideo",
        "-pix_fmt",
        "rgba64le",
        "-s",
        "3840x2160",
        "-framerate",
        "25",
        "-i",
        "pipe:0",
        "-map",
        "0:v",
        "-an",
        "-filter_threads",
        "3",
        "-vf",
        "format=gbrp12le,setsar=1",
        "-color_primaries",
        "bt709",
        "-color_trc",
        "bt709",
        "-colorspace",
        "rgb",
        "-color_range",
        "pc",
        "-c:v",
        "ffv1",
        "-level",
        "3",
        "-coder",
        "1",
        "-context",
        "0",
        "-slices",
        "24",
        "-slicecrc",
        "1",
        "-threads:v",
        "7",
        "-g",
        "12",
        str(target),
    ]
    p = sp.Popen(cmd, stdin=sp.PIPE, bufsize=2**22, creationflags=getattr(sp, "CREATE_NO_WINDOW", 0))
    a = time.monotonic()
    try:
        for i, (n, data) in enumerate(frames(range(lo, hi))):
            assert n == lo + i
            p.stdin.write(data)
            if i % 16 == 0 or n in starts or n == hi - 1:
                print("reel", idx, n, which(n).k, round(time.monotonic() - a, 1), flush=True)
    finally:
        p.stdin.close()
        rc = p.wait()
    assert rc == 0 and n == hi - 1
    video = probe(target, ["-count_packets"])["streams"][0]
    assert (
        video["width"] == W
        and video["height"] == H
        and video["pix_fmt"] == "gbrp12le"
        and int(video["nb_read_packets"]) == hi - lo
    )
    target.replace(path)
    print("closed", path.name, hi - lo, path.stat().st_size, flush=True)


if __name__ == "__main__":
    cv2.setNumThreads(3)
    for arg in sys.argv[1:]:
        idx = int(arg)
        if not 0 <= idx < len(REELS):
            raise ValueError(idx)
        project(idx)
