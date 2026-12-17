"""Review cut 03 · score, exposure sheet and projection share a 25 Hz clock."""

from pathlib import Path
import edit
from dataclasses import dataclass
from bisect import bisect_right

PREV = Path("cache/review16b")
P = Path("cache/review16c")
OUT = Path("審片/一水間_試剪03")
F = 25
SR = 48000
HOP = SR // F


@dataclass
class Shot:
    k: str
    start: int
    n: int

    @property
    def end(self):
        return self.start + self.n

    @property
    def label(self):
        return MORPH[self.k] if self.k in MORPH else edit.KEY[self.k].label

    def dailies(self, t):
        return edit.KEY[self.k].start + t * (edit.KEY[self.k].n - 1) / (self.n - 1)


MORPH = dict(
    sanwan="三灣 · 剪影橋",
    lift="拉花橋架",
    courtyard="水庭",
    pavilion="穹頂",
    crown="輪光",
    octagon="八方燈",
    skylight="方燈",
)
rows = """prologue 72 door 28 sky 14 bamboo 14 qin 27 press 13 block 13 zhou 65 roof 26 folio 20 page 32 sails 24 wake 24 white 12 leaf 12 tea 24 steam 6 bao 6 shell 12 egg 24 peel 12 citrus 24 orange 42 rail 18 needle 18 silk 18 fan 27 lacquer 9 cherry 24 lamp 12 tassel 12 cut 16 qiong 32 paper 32 cross 16 arch 12 canopy 12 sanwan 10 lift 10 qiling 10 sun 10 wen 10 avenue 10 courtyard 10 pavilion 9 crown 9 octagon 9 skylight 9 spire 9 ledge 11 dusk 90""".split()
K = {}
timeline = []
END = 0
for k, n in zip(rows[::2], rows[1::2]):
    K[k] = Shot(k, END, int(n))
    timeline.append(K[k])
    END += int(n)
starts = [s.start for s in timeline]


def which(f):
    return timeline[max(0, bisect_right(starts, f) - 1)]


def on(k):
    return K[k].start


first = [2, 9, 23, 30, 44, 51, 58]
reply = ["cross", "arch", "canopy", "sanwan", "lift", "qiling", "sun"]
last = [764, 780, 792, 804, 814, 824, 834]
marks = [
    71,
    128,
    181,
    220,
    233,
    246,
    259,
    272,
    282,
    292,
    324,
    384,
    396,
    437,
    468,
    480,
    504,
    546,
    564,
    600,
    612,
    627,
    636,
    660,
    684,
    700,
    732,
    748,
    764,
    804,
    844,
    854,
    883,
    901,
    930,
    941,
    952,
    963,
]
close_lenses = set(range(573, 582))
internal = [
    220,
    233,
    259,
    282,
    336,
    360,
    555,
    573,
    591,
    609,
    618,
    648,
    692,
    709,
    717,
    723,
    728,
    740,
    748,
    756,
    772,
]
assert on("dusk") == 930 and END == 1020
