"""The line between lacquer and blossom passes from the flute to silk.
The length of the measure (23 frames) is shared by the three notes of the answer.
"""

import os
from coda import session


def relay(a):
    style = os.environ.get("YZ_BRANCH", "silk")

    def i(f, n, w, d):
        a.iv(session(f), n, w, d)

    def q(f, n, w, d):
        a.q(session(f), n, w, d, 0.043)

    def v(f, n, w, d):
        a.violin(session(f), n, d, w, "b", 0.13)

    def b(f, n, w, d):
        a.fl(session(f), n, d, w, "s", -0.052, True)

    if style == "silk":
        i(601.09, 67, 0.53, 16)
        b(601.04, 79, 0.0174, 11.4)
        q(605.04, 52, 0.384, 9)
        i(608.86, 69, 0.468, 12)
        v(608.96, 69, 0.0135, 10)
        q(612.76, 57, 0.471, 7)
        i(616.54, 67, 0.48, 12)
        v(616.57, 67, 0.014, 10)
        q(620.24, 47, 0.459, 8)
    elif style == "wave":
        i(601.1, 64, 0.551, 17)
        v(601.13, 64, 0.014, 14)
        q(605.16, 52, 0.48, 10)
        i(609.03, 67, 0.473, 11)
        b(609.16, 79, 0.016, 10.5)
        v(613.02, 59, 0.0126, 8)
        i(616.7, 69, 0.489, 10)
        b(616.76, 81, 0.0146, 8.1)
        q(620.34, 55, 0.443, 7)
    elif style == "drift":
        i(601.09, 67, 0.53, 16)
        b(601.05, 79, 0.0174, 11)
        i(605.64, 59, 0.343, 9)
        q(610.34, 52, 0.672, 11)
        v(610.44, 64, 0.0155, 12)
        i(614.82, 62, 0.48, 14)
        q(619.41, 47, 0.536, 9)
        v(619.45, 59, 0.0125, 8)
    else:
        i(601.1, 67, 0.552, 14)
        b(601.12, 79, 0.018, 13)
        q(605.8, 52, 0.457, 9)
        i(610.23, 69, 0.474, 12)
        b(610.1, 81, 0.016, 9)
        i(614.82, 71, 0.41, 11)
        v(614.84, 71, 0.012, 9)
        q(619.46, 50, 0.547, 9)
        i(619.52, 62, 0.354, 9)
    a.wood(session(608.93 if style in ("silk", "wave") else 610.31), 0.174, -0.14)
    a.beat(session(616.52 if style in ("silk", "wave") else 614.82), 2, 0.272, 0.06)
