"""Whole-image scores used by the common comparison tools, for the benchmark's baselines.

Written here with NumPy and full types, so pyright strict can check them. Each one follows a
reference implementation, named in its docstring, and gives the same values.
"""

import numpy as np
from numpy.typing import NDArray

from clusterdiff.compare import RGBImage

type Floats = NDArray[np.float64]


def rms(a: RGBImage, b: RGBImage) -> float:
    """Root mean square of the channel differences, the score behind pytest-mpl's ``tol``.

    Same formula as matplotlib's ``matplotlib.testing.compare.calculate_rms``.
    """
    delta = a.astype(np.float64) - b.astype(np.float64)
    return float(np.sqrt((delta**2).mean()))


SSIM_WINDOW = 7
SSIM_K1 = 0.01
SSIM_K2 = 0.03


def ssim(a: RGBImage, b: RGBImage) -> float:
    """Mean structural similarity, 1.0 for identical images.

    Same result as scikit-image's ``structural_similarity(a, b, channel_axis=2,
    data_range=255)`` with its defaults: 7 x 7 uniform windows, sample covariance, the border
    left out, then the mean over the three channels.
    """
    c1 = (SSIM_K1 * 255) ** 2
    c2 = (SSIM_K2 * 255) ** 2
    n = SSIM_WINDOW * SSIM_WINDOW
    sample = n / (n - 1)
    per_channel: list[float] = []
    for channel in range(3):
        x = a[:, :, channel].astype(np.float64)
        y = b[:, :, channel].astype(np.float64)
        mx, my = _window_mean(x), _window_mean(y)
        vx = sample * (_window_mean(x * x) - mx * mx)
        vy = sample * (_window_mean(y * y) - my * my)
        vxy = sample * (_window_mean(x * y) - mx * my)
        s = ((2 * mx * my + c1) * (2 * vxy + c2)) / ((mx * mx + my * my + c1) * (vx + vy + c2))
        per_channel.append(float(s.mean()))
    return sum(per_channel) / 3


def _window_mean(image: Floats) -> Floats:
    """Mean of every SSIM_WINDOW x SSIM_WINDOW window that fits in the image (summed-area table)."""
    w = SSIM_WINDOW
    table = np.zeros((image.shape[0] + 1, image.shape[1] + 1))
    table[1:, 1:] = image.cumsum(axis=0).cumsum(axis=1)
    sums = table[w:, w:] - table[:-w, w:] - table[w:, :-w] + table[:-w, :-w]
    return sums / (w * w)
