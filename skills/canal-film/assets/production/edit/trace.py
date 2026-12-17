"""Trace one physical fracture into a pair of abutting shells. Row-wise dynamic programming
keeps the path in the split instead of jumping to a surface pore."""

from PIL import Image
import numpy as np


def fracture():
    a = np.asarray(Image.open("../一線/plates/shell.png")).astype("f4")
    goal = a[:, 761:873, :3].mean(2)
    cost = goal.copy()
    links = np.zeros_like(cost, dtype="i4")
    for j in range(1, len(goal)):
        last = np.pad(cost[j - 1], (4, 4), constant_values=1e6)
        blocks = np.stack([last[4 + d : 4 + d + len(goal[0])] + d * d * 2.9 for d in range(-4, 5)], 0)
        links[j] = np.argmin(blocks, axis=0) - 4
        cost[j] = goal[j] + blocks.min(0)
    x = np.argmin(cost[-1])
    edge = [x]
    for j in range(len(goal) - 1, 0, -1):
        x = x + links[j, x]
        edge.insert(0, x)
    edge = np.array(edge)
    return ((761.5 + edge) / a.shape[1]).reshape(-1, 1).astype("f4")
