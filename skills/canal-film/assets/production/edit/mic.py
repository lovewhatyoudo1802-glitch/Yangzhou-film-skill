from pathlib import Path
import numpy as np, pyarrow as pa, soundfile as sf, io


def tones():
    tab = (
        pa.ipc.open_stream(pa.memory_map(str(Path("../行舟/音色/timbre.arrow"))))
        .read_all()
        .select(["audio", "instrument"])
    )
    return {r["instrument"]: r["audio"] for r in tab.to_pylist()}


def load(idx):
    return sf.read(io.BytesIO(tones()[idx]["bytes"]))
