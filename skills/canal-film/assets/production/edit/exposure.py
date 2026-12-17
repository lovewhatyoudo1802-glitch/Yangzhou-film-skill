"""Asset timing in the original scene curves. Used for motion, score and contact sheets."""

from dataclasses import dataclass
from bisect import bisect_right

FPS = 25
END = 1088
WIDTH = 3840
HEIGHT = 2160
BARS = [(0, 16, 4), (256, 14, 4), (480, 12, 4), (672, 10, 2)]
ACCENTS = [
    752,
    761,
    770,
    778,
    786,
    793,
    800,
    807,
    814,
    820,
    826,
    832,
    838,
    843,
    848,
    856,
    864,
    873,
    881,
    887,
    892,
    896,
    900,
    904,
    908,
    912,
]
# time, tag, camera roll for rigs whose frame-based motion is carried over, principal subject
CUTS = [
    (0, "prologue", 0, "高郵湖"),
    (48, "door", 0, "門環"),
    (80, "sky", 32, "簷間"),
    (96, "bamboo", 48, "個園竹"),
    (112, "qin", 64, "廣陵弦"),
    (144, "press", 0, "刻工"),
    (160, "block", 96, "梨木反字"),
    (176, "zhou", 112, "說文釋州"),
    (208, "wang", 144, "高郵王氏"),
    (224, "folio", 160, "書口"),
    (256, "page", 192, "淮海惟揚州"),
    (312, "roof", 248, "瓜洲古渡"),
    (340, "sails", 0, "高郵風帆"),
    (368, "wake", 304, "水柳"),
    (396, "leaf", 332, "荷心"),
    (410, "tea", 346, "揚州早茶"),
    (438, "steam", 374, "竹屜"),
    (452, "bao", 388, "三丁包"),
    (466, "shell", 402, "青殼"),
    (480, "egg", 416, "高郵鹹鴨蛋"),
    (504, "peel", 440, "橘瓣"),
    (528, "citrus", 464, "厥包橘柚"),
    (552, "orange", 488, "背影"),
    (600, "rail", 536, "鐵軌"),
    (624, "needle", 560, "穿針"),
    (648, "silk", 584, "揚繡"),
    (672, "fan", 608, "漆扇"),
    (702, "lacquer", 638, "點螺"),
    (712, "cherry", 648, "鑒真大道"),
    (732, "lamp", 668, "燈彩"),
    (752, "tassel", 688, "流蘇"),
    (770, "white", 708, "釣魚臺"),
    (786, "qiling", 728, "棲靈塔"),
    (800, "sun", 748, "塔影"),
    (814, "wen", 768, "文昌閣"),
    (826, "avenue", 784, "東關街"),
    (838, "night", 800, "大運河"),
    (848, "cut", 816, "剪紙"),
    (864, "willow", 0, "垂柳"),
    (873, "ginkgo", 0, "銀杏"),
    (881, "lotus", 0, "荷花"),
    (887, "qiong", 0, "瓊花"),
    (892, "peony", 0, "芍藥"),
    (896, "paper", 832, "窗花"),
    (928, "cross", 0, "五亭橋"),
    (976, "dusk", 864, "揚州"),
]


@dataclass(frozen=True)
class Shot:
    start: int
    end: int
    key: str
    label: str
    v: int

    @property
    def n(self):
        return self.end - self.start

    def progress(self, f):
        return (f - self.start + 0.5) / self.n

    def take(self, f):
        return self.v + (f - self.start)

    def local(self, t):
        return (t - self.v + 0.5) / self.n


SHOTS = [Shot(a, b, k, l, v) for (a, k, v, l), (b, *_) in zip(CUTS, CUTS[1:] + [(END,)])]
# Camera rolls for the optical changes inside the last phrase. They are performed
# on the same score as the original approach, not appended to musical time.
SHOTS.extend(
    [
        Shot(1088, 1096, "arch", "橋孔日影", 0),
        Shot(1096, 1110, "canopy", "五亭櫛比", 0),
        Shot(1110, 1119, "spire", "塔剎", 0),
        Shot(1119, 1126, "ledge", "飛簷", 0),
    ]
)
starts = [p.start for p in SHOTS]
KEY = {s.key: s for s in SHOTS}


def frame(f):
    return SHOTS[max(0, bisect_right(starts, f) - 1)]


def cue(k):
    return KEY[k].start


assert len(SHOTS) == len(KEY)
assert all(s.n > 0 for s in SHOTS)
assert all(a + 4 * b * c == n[0] for (a, b, c), n in zip(BARS, BARS[1:]))
