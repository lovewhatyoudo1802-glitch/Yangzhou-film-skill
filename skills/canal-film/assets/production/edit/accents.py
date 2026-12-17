import numpy as np
from scipy import signal, ndimage


def onset(x):
    # 5 ms hop. Detect attacks in an equal-power sum over the two channels.
    a = 0
    from scipy.fft import rfft

    for y in x.T:
        windows = np.lib.stride_tricks.sliding_window_view(np.pad(y, (864, 864)), 1728)[::240, :]
        z = np.abs(rfft(windows * np.hanning(1728), axis=1))[:, :380]
        a = a + z * z
    t = np.arange(len(a)) / 8.0
    z = np.sqrt(a / 2.0)
    cur = np.log1p(z * 0.59)
    d = np.maximum(0, cur[3:] - cur[:-3])
    d = np.pad(d, ((2, 1), (0, 0)))
    # high frequencies pick up the initial hammer, not the tail
    score = (
        np.sum(d[:, 5:202], axis=1) * 0.56
        + np.sum(d[:, 2:65], axis=1) * 0.58
        + np.sum(d[:, 202:], axis=1) * 0.15
    )
    s = ndimage.gaussian_filter1d(score, 0.867)
    return t, s / np.percentile(s, 99.83) * 10.0


def events(t, s):
    pk = signal.find_peaks(s, prominence=0.38, distance=10)[0]
    return np.array([t[pk], s[pk]]).T


def neighbours(pk, l, r):
    return pk[(pk[:, 0] >= l) & (pk[:, 0] < r)]
