"""Generate the offline six-chapter viewing page from retained local files only."""

import argparse
import base64
import html
import json
import os
import re
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.parse import quote

from release import ASSETS, CHAPTERS, MKV, MP4, MUSIC, PLAN, TITLES, F, ff, need

TEMPLATE = ASSETS / "screen"


def data(path, mime):
    return "data:" + mime + ";base64," + base64.b64encode(path.read_bytes()).decode("ascii")


def gallery_images(movie, tmp, frames):
    indices = sorted(set(frames))
    choose = "+".join(f"eq(n\\,{i})" for i in indices)
    ff(
        "-threads",
        "5",
        "-i",
        movie,
        "-map",
        "0:v:0",
        "-an",
        "-filter_threads",
        "3",
        "-vf",
        "select=" + choose + ",scale=640:360:in_color_matrix=bt709:out_color_matrix=bt601:"
        "flags=lanczos+accurate_rnd+full_chroma_int,format=yuvj444p",
        "-fps_mode",
        "vfr",
        "-q:v",
        "2",
        "-start_number",
        "0",
        "-frames:v",
        len(indices),
        tmp / "s%03d.jpg",
    )
    return {frame: data(tmp / f"s{i:03d}.jpg", "image/jpeg") for i, frame in enumerate(indices)}


def make(folder, path, font=None):
    path = path.resolve()
    need(path.suffix.lower() == ".html" and not path.exists(), "Specify an unused *.html file")

    def link(rel):
        file = folder / rel
        need(file.is_file(), file)
        return html.escape(quote(Path(os.path.relpath(file, path.parent)).as_posix(), safe="/-_.~"))

    def read(file):
        return (TEMPLATE / file).read_text(encoding="utf8")

    def as_json(value):
        return json.dumps(value, ensure_ascii=False, separators=(",", ":")).replace("<", r"\u003c")

    doc, css, js = read("hall.html"), read("hall.css"), read("hall.js")
    if font:
        need(font.read_bytes()[:4] == b"wOFF", "Only a local, licensed WOFF file can be embedded")
        css = css.replace("@HAND", base64.b64encode(font.read_bytes()).decode("ascii"))
    else:
        css = re.sub(r"@font-face\s*\{[^}]*\}", "", css)
    records = ""
    for k, title in TITLES.items():
        sub = "古箏・簫音" if k == "B" else "長笛・短弓"
        records += (
            f'<div class="record"><i>{k}</i><b>{title}</b><small>{sub}</small>'
            f'<a target="_blank" rel="noopener" href="{link(MP4[k])}">影片<svg><use href="#arrow"/></svg></a>'
            f'<a target="_blank" rel="noopener" href="{link(MUSIC[k])}"><svg><use href="#listen"/></svg>純配樂</a></div>'
        )
    dual = link(MKV)
    stills = [65, 233, 415, 615, 747, 985]
    path.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(prefix="canal-gallery-", dir=path.parent) as d:
        tmp = Path(d)
        shots = gallery_images(folder / MP4["B"], tmp, stills + [q[1] for q in PLAN["gallery"]])
        # This is the last paper bridge frame, immediately before the cut to the lake.
        ff(
            "-ss",
            763 / F,
            "-i",
            folder / MP4["B"],
            "-vf",
            "scale=3072:1728:in_color_matrix=bt709:out_color_matrix=bt601:"
            "in_range=tv:out_range=tv:flags=lanczos+accurate_rnd+full_chroma_int,format=yuv420p",
            "-threads",
            3,
            "-frames:v",
            1,
            "-c:v",
            "libwebp",
            "-quality",
            94,
            "-compression_level",
            5,
            tmp / "poster.webp",
        )
        cover = data(tmp / "poster.webp", "image/webp")
    strip = "".join(
        f'<button class="scene" title="從 {html.escape(name)} 播放"><img alt="" src="{shots[frame]}">'
        f"<div><b>{html.escape(name)}</b><time>00:{round(n / F):02d}</time></div></button>"
        for (n, name), frame in zip(CHAPTERS, stills, strict=True)
    )
    gallery = [[a, b, title, s, shots[b]] for a, b, title, s in PLAN["gallery"]]
    values = {
        "@STYLE": css,
        "@SCRIPT": js,
        "@COVER": cover,
        "@SCENES": strip,
        "@CATALOGUE": as_json(gallery),
        "@MARKS": as_json(CHAPTERS),
        "@CREDITS": read("credits.html"),
        "@BFILE": link(MP4["B"]),
        "@CFILE": link(MP4["C"]),
        "@DUAL": dual,
        "@LISTEN": records,
    }
    for mark, value in values.items():
        need(mark in doc, mark)
        doc = doc.replace(mark, value)
    need(not re.search(r"@[A-Z]{3,}", doc), "Unfilled template token")
    with path.open("x", encoding="utf-8", newline="\n") as out:
        out.write(doc)
    print(path, len(gallery), "圖錄", len(CHAPTERS), "章")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("source", type=Path, help="Directory with the five local files")
    p.add_argument("output", type=Path, help="Unused HTML path on the same volume")
    p.add_argument("--font", type=Path, help="Optional WOFF with embedding rights")
    a = p.parse_args()
    make(a.source.resolve(), a.output, a.font)
