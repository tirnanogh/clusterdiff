"""Core comparison: tolerate scattered differences, reject solid clusters.

Anti-aliasing and font smoothing change pixels along edges: the differences are thin and
scattered. A real change (moved element, missing bar, different text) changes a solid area.
So two images match unless the differing pixels fill, completely, at least one of these
windows somewhere in the image:

* a ``square`` x ``square`` block,
* a ``strip_length`` x ``strip_width`` horizontal strip,
* a ``strip_width`` x ``strip_length`` vertical strip.

Every window position is tested at once with a summed-area table, so the cost is a few
passes of NumPy over the image whatever the number of differences.
"""

from dataclasses import dataclass

import numpy as np
from numpy.typing import NDArray

type RGBImage = NDArray[np.uint8]
"""An image as an array of shape (height, width, 3)."""

type BoolMask = NDArray[np.bool_]
"""A per-pixel flag array of shape (height, width)."""


@dataclass(frozen=True, slots=True)
class Options:
    """How tolerant the comparison is. The defaults suit anti-aliased charts and text."""

    color_tolerance: int = 25
    """A pixel differs if any RGB channel differs by more than this (0-255)."""

    size_tolerance: int = 2
    """Images whose width or height differ by more than this many pixels never match."""

    square: int = 4
    """Side of the solid square of differences that makes images not match."""

    strip_length: int = 8
    """Length of the solid strip of differences that makes images not match."""

    strip_width: int = 2
    """Thickness of that strip. 1 also catches 1-pixel lines, at the cost of more noise."""

    def __post_init__(self) -> None:
        if not 0 <= self.color_tolerance <= 255:
            raise ValueError(f"color_tolerance must be in 0..255, got {self.color_tolerance}")
        if self.size_tolerance < 0:
            raise ValueError(f"size_tolerance must be >= 0, got {self.size_tolerance}")
        for name in ("square", "strip_length", "strip_width"):
            if getattr(self, name) < 1:
                raise ValueError(f"{name} must be >= 1, got {getattr(self, name)}")


@dataclass(frozen=True, slots=True)
class Result:
    """Outcome of a comparison."""

    matches: bool
    """True if the images are considered the same."""

    size_mismatch: bool
    """True if the sizes differ by more than ``Options.size_tolerance``."""

    diff_mask: BoolMask
    """Pixels that differ, over the area both images share."""

    cluster_mask: BoolMask
    """Pixels inside at least one solid window of differences: the reason for a failure."""

    @property
    def diff_pixels(self) -> int:
        return int(np.count_nonzero(self.diff_mask))

    @property
    def cluster_pixels(self) -> int:
        return int(np.count_nonzero(self.cluster_mask))


def compare(
    reference: RGBImage,
    current: RGBImage,
    options: Options | None = None,
    ignore: BoolMask | None = None,
) -> Result:
    """Compare two RGB images.

    ``ignore`` marks pixels to skip (True = ignored), in reference image coordinates.
    """
    opts = options if options is not None else Options()
    _check_image(reference, "reference")
    _check_image(current, "current")

    height = min(reference.shape[0], current.shape[0])
    width = min(reference.shape[1], current.shape[1])
    size_mismatch = (
        abs(reference.shape[0] - current.shape[0]) > opts.size_tolerance
        or abs(reference.shape[1] - current.shape[1]) > opts.size_tolerance
    )

    diff = diff_mask(reference[:height, :width], current[:height, :width], opts.color_tolerance)
    if ignore is not None:
        if ignore.shape[:2] != reference.shape[:2]:
            raise ValueError(
                f"ignore mask shape {ignore.shape[:2]} != reference shape {reference.shape[:2]}"
            )
        diff &= ~ignore[:height, :width]

    clusters = np.zeros_like(diff)
    for win_h, win_w in _windows(opts):
        clusters |= solid_windows(diff, win_h, win_w)

    return Result(
        matches=not size_mismatch and not clusters.any(),
        size_mismatch=size_mismatch,
        diff_mask=diff,
        cluster_mask=clusters,
    )


def diff_mask(a: RGBImage, b: RGBImage, color_tolerance: int) -> BoolMask:
    """Pixels where any channel differs by more than ``color_tolerance``."""
    # int16 so that the subtraction cannot wrap around like uint8 would.
    delta = np.abs(a.astype(np.int16) - b.astype(np.int16))
    return np.any(delta > color_tolerance, axis=2)


def solid_windows(mask: BoolMask, win_h: int, win_w: int) -> BoolMask:
    """Pixels covered by at least one ``win_h`` x ``win_w`` window that is entirely True."""
    height, width = mask.shape
    if win_h > height or win_w > width:
        return np.zeros_like(mask)

    # starts[y, x] is True if the window whose top-left corner is (y, x) is full.
    starts = _window_sums(mask, win_h, win_w) == win_h * win_w

    # A pixel is covered if a full window starts within (win_h, win_w) above-left of it.
    # Pad `starts` back to the image size, then reuse the same window-sum trick.
    padded = np.zeros((height + win_h - 1, width + win_w - 1), dtype=np.bool_)
    padded[win_h - 1 : win_h - 1 + starts.shape[0], win_w - 1 : win_w - 1 + starts.shape[1]] = (
        starts
    )
    return _window_sums(padded, win_h, win_w) > 0


def _window_sums(mask: BoolMask, win_h: int, win_w: int) -> NDArray[np.int64]:
    """Number of True values in every ``win_h`` x ``win_w`` window (summed-area table)."""
    table = np.zeros((mask.shape[0] + 1, mask.shape[1] + 1), dtype=np.int64)
    table[1:, 1:] = mask.cumsum(axis=0, dtype=np.int64).cumsum(axis=1)
    return (
        table[win_h:, win_w:]
        - table[:-win_h, win_w:]
        - table[win_h:, :-win_w]
        + table[:-win_h, :-win_w]
    )


def _windows(opts: Options) -> tuple[tuple[int, int], ...]:
    return (
        (opts.square, opts.square),
        (opts.strip_width, opts.strip_length),  # horizontal strip
        (opts.strip_length, opts.strip_width),  # vertical strip
    )


def _check_image(image: RGBImage, name: str) -> None:
    if image.ndim != 3 or image.shape[2] != 3 or image.dtype != np.uint8:
        raise ValueError(
            f"{name} must be a uint8 array of shape (height, width, 3), "
            f"got {image.dtype} {image.shape}"
        )
