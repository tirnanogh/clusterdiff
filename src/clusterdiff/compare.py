"""Core comparison: tolerate scattered differences, reject solid clusters.

Anti-aliasing and font smoothing change pixels along edges: the differences are thin and
scattered. A real change (moved element, missing bar, different text) changes a solid area.
So two images match unless the differing pixels fill, completely, at least one of these
windows somewhere in the image:

* a ``square`` x ``square`` block,
* a ``strip_length`` x ``strip_width`` horizontal strip,
* a ``strip_width`` x ``strip_length`` vertical strip.

Optionally (``Options.shift_tolerance``), a solid window is forgiven when its content only
moved: one single offset, the same for the whole window, makes it match the other image (see
:func:`window_moved`). A line moved by 1 px is then forgiven, while a line that disappeared or
a digit that changed is still caught, so thin regressions can be caught with a thin strip.

Alternatively (``Options.cluster_rule = "connected"``), the shape is ignored: images do not
match if a connected group of at least ``min_group_pixels`` differing pixels exists (see
:func:`clusters_connected`). This also catches curved or irregular changes that no straight
strip fits in, such as a small marker removed from a line. Anti-aliasing noise along an edge
forms long connected lines, though, so this rule fails on edge noise. Text noise breaks into
small groups, and passes.

:func:`compare` explains every differing pixel. :func:`matches` gives the same answer and stops
at the first cluster found: use it for the regression check, and ``compare`` to see why.

Two interchangeable methods find those windows (``Options.method``). They always give the
same result:

``"scan"`` (default): :func:`clusters_scan`
    Visits each differing pixel and checks whether a window ending there is entirely made of
    differences. Plain loops, easy to follow. Its cost grows with the number of differing
    pixels: around 10 ms per 1000 of them. Typical anti-aliasing noise on a chart of 800 px
    or less is a few thousand pixels, so a comparison takes tens of milliseconds.

``"vectorized"``: :func:`clusters_vectorized`
    Tests every window position of the image at once with NumPy and a summed-area table.
    Its cost depends only on the image size, about 70 ms for 1200 x 800, however many pixels
    differ. Use it for large or very noisy images (tens of thousands of differing pixels),
    where the scan becomes slower."""

from collections.abc import Callable, Iterator
from dataclasses import dataclass
from typing import Literal

import numpy as np
from numpy.typing import NDArray

type RGBImage = NDArray[np.uint8]
"""An image as an array of shape (height, width, 3).

Standard image convention, as in Pillow and NumPy: the origin (0, 0) is the top-left pixel,
y grows downwards, and arrays are indexed row first: ``image[y, x]``."""

type BoolMask = NDArray[np.bool_]
"""A per-pixel flag array of shape (height, width), indexed ``mask[y, x]`` like images."""

type Method = Literal["scan", "vectorized"]
"""How solid windows of differences are searched: see the module docstring."""

type ClusterRule = Literal["windows", "connected"]
"""What makes a cluster of differences: a solid window, or a big connected group."""

type Window = tuple[int, int]
"""A window size as (height, width)."""


@dataclass(frozen=True, slots=True)
class Options:
    """How tolerant the comparison is.

    The defaults catch every change that fills a 4 x 4 square or a 1 x 8 strip, including
    1-pixel lines. A change smaller than that (one character in small text) can pass. Every
    extra tolerance (``shift_tolerance``, a wider strip...) is opt-in. See "Choosing the
    options" in the README."""

    color_tolerance: int = 25
    """A pixel differs if any RGB channel differs by more than this (0-255)."""

    text_noise: bool = False
    """Ignore text noise: forgive every grey-to-grey change, except on straight lines.

    For charts whose text anti-aliasing changes between runs (a client-side renderer, another
    font engine) and cannot be pinned. Text is drawn in greys (black and white included), so a
    differing pixel that is neutral grey in both images is forgiven, unless it lies on a
    straight run of at least ``line_guard`` differing pixels: no glyph is that long, so a
    removed grid line or axis is still caught. See ``GREY_SPREAD`` for what counts as grey.
    Caveat: changed text is forgiven too, and so is any other grey element that changes
    without forming a line. Check the text that matters as text (DOM, OCR)."""

    line_guard: int = 16
    """With ``text_noise``: length of a straight run of differences that is a line, not text."""

    size_tolerance: int = 2
    """Images whose width or height differ by more than this many pixels never match."""

    square: int = 4
    """Side of the solid square of differences that makes images not match."""

    strip_length: int = 8
    """Length of the solid strip of differences that makes images not match."""

    strip_width: int = 1
    """Thickness of that strip. 1 (the default) catches changes 1 pixel thick, such as a removed
    grid line. 2 or more tolerates thin noise but misses those changes."""

    cluster_rule: ClusterRule = "windows"
    """``"windows"``: a solid square or strip fails. ``"connected"``: a connected group of at
    least ``min_group_pixels`` differing pixels fails, whatever its shape."""

    min_group_pixels: int = 20
    """Size of the connected group that makes images not match (``cluster_rule="connected"``)."""

    group_diagonals: bool = True
    """Whether diagonal neighbours touch (8 neighbours) or only up/down/left/right (4).

    With diagonals, a checkerboard of scattered differences is one big group. Without, it is
    single pixels, but an anti-aliased diagonal line may also break into small pieces."""

    shift_tolerance: int = 0
    """Forgive a cluster whose content only moved by up to this many pixels (0 = off).

    See ``window_moved``. Each window needs its own check, so this always uses the scan method."""

    method: Method = "scan"
    """Search method. Same results, only the speed differs (see the module docstring)."""

    def __post_init__(self) -> None:
        if not 0 <= self.color_tolerance <= 255:
            raise ValueError(f"color_tolerance must be in 0..255, got {self.color_tolerance}")
        if self.size_tolerance < 0:
            raise ValueError(f"size_tolerance must be >= 0, got {self.size_tolerance}")
        if self.shift_tolerance < 0:
            raise ValueError(f"shift_tolerance must be >= 0, got {self.shift_tolerance}")
        for name in ("square", "strip_length", "strip_width", "min_group_pixels", "line_guard"):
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
    """Pixels that differ by more than ``color_tolerance``, over the area both images share
    (minus ``ignore``). Every pixel of it is in exactly one of the masks below."""

    cluster_mask: BoolMask
    """Pixels of the clusters (solid windows or big groups) that made the images fail."""

    text_noise_mask: BoolMask
    """Differing pixels forgiven as text noise (``Options.text_noise``)."""

    shifted_mask: BoolMask
    """Differing pixels of clusters forgiven because their content only moved
    (``Options.shift_tolerance``)."""

    @property
    def tolerated_mask(self) -> BoolMask:
        """Differing pixels that never formed a cluster: scattered noise."""

        return self.diff_mask & ~self.cluster_mask & ~self.text_noise_mask & ~self.shifted_mask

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
    """Compare two RGB images, and explain every differing pixel.

    ``ignore`` marks pixels to skip (True = ignored), in reference image coordinates.

    For a plain pass or fail, :func:`matches` gives the same answer and stops at the first
    cluster. Use ``compare`` to see why, for instance with :func:`clusterdiff.highlight.highlight`."""

    opts = options if options is not None else Options()
    p = _prepare(reference, current, opts, ignore)
    reference, current, diff, text, candidates = p.reference, p.current, p.diff, p.text, p.candidates

    shifted = np.zeros_like(diff)

    def moved(top: int, left: int, win_h: int, win_w: int) -> bool:
        """``window_moved``, also recording the forgiven window for ``Result.shifted_mask``."""

        box = (top, left, win_h, win_w)
        if not window_moved(reference, current, box, opts.color_tolerance, opts.shift_tolerance):
            return False
        shifted[top : top + win_h, left : left + win_w] = True
        return True

    forgive = moved if opts.shift_tolerance > 0 else None
    windows = _windows(opts)
    if opts.cluster_rule == "connected":
        clusters = clusters_connected(candidates, opts.min_group_pixels, forgive, diagonals=opts.group_diagonals)
    elif forgive is not None:
        clusters = clusters_scan(candidates, windows, forgive)
    elif opts.method == "vectorized":
        clusters = clusters_vectorized(candidates, windows)
    else:
        clusters = clusters_scan(candidates, windows)

    return Result(
        matches=not p.size_mismatch and not clusters.any(),
        size_mismatch=p.size_mismatch,
        diff_mask=diff,
        cluster_mask=clusters,
        text_noise_mask=text,
        # A forgiven window (or a group's bounding box) can cover unchanged pixels, and overlap
        # a cluster that failed: keep only differing pixels that are not in a cluster.
        shifted_mask=shifted & candidates & ~clusters,
    )


def matches(
    reference: RGBImage,
    current: RGBImage,
    options: Options | None = None,
    ignore: BoolMask | None = None,
) -> bool:
    """Whether two RGB images match, stopping at the first cluster found.

    The regression check: same answer as ``compare(...).matches``, but it does not build the
    masks that explain the result, and returns as soon as one cluster is found. When it fails,
    call :func:`compare` to see why."""

    opts = options if options is not None else Options()
    p = _prepare(reference, current, opts, ignore)
    if p.size_mismatch:
        return False

    def moved(top: int, left: int, win_h: int, win_w: int) -> bool:
        box = (top, left, win_h, win_w)
        return window_moved(p.reference, p.current, box, opts.color_tolerance, opts.shift_tolerance)

    forgive = moved if opts.shift_tolerance > 0 else None
    if opts.cluster_rule == "connected":
        found = find_groups(p.candidates, opts.min_group_pixels, forgive, diagonals=opts.group_diagonals)
        return next(found, None) is None
    if forgive is None and opts.method == "vectorized":
        return not clusters_vectorized(p.candidates, _windows(opts)).any()
    return next(find_windows(p.candidates, _windows(opts), forgive), None) is None


@dataclass(frozen=True, slots=True)
class _Prepared:
    """What :func:`compare` and :func:`matches` share: the area both images cover, and the
    differences left once ``ignore`` and ``text_noise`` are applied."""

    reference: RGBImage
    current: RGBImage
    size_mismatch: bool
    diff: BoolMask
    text: BoolMask
    candidates: BoolMask
    """Differences that can form a cluster: ``diff`` minus ``text``."""


def _prepare(reference: RGBImage, current: RGBImage, opts: Options, ignore: BoolMask | None) -> _Prepared:
    """Crop both images to the area they share, then find the differences left to judge.

    Why crop: ``size_tolerance`` lets the sizes differ by a few pixels, and everything after
    this needs equal shapes."""

    _check_image(reference, "reference")
    _check_image(current, "current")

    reference_shape = reference.shape[:2]
    height = min(reference.shape[0], current.shape[0])
    width = min(reference.shape[1], current.shape[1])
    size_mismatch = (
        abs(reference.shape[0] - current.shape[0]) > opts.size_tolerance
        or abs(reference.shape[1] - current.shape[1]) > opts.size_tolerance
    )

    reference = reference[:height, :width]
    current = current[:height, :width]
    diff = diff_mask(reference, current, opts.color_tolerance)
    if ignore is not None:
        if ignore.shape[:2] != reference_shape:
            raise ValueError(f"ignore mask shape {ignore.shape[:2]} != reference shape {reference_shape}")
        diff &= ~ignore[:height, :width]

    text = text_noise(reference, current, diff, opts.line_guard) if opts.text_noise else np.zeros_like(diff)
    return _Prepared(reference, current, size_mismatch, diff, text, diff & ~text)


GREY_SPREAD = 16
"""A pixel is neutral grey when its R, G and B values are within this of each other."""


def diff_mask(a: RGBImage, b: RGBImage, color_tolerance: int) -> BoolMask:
    """Pixels where any channel differs by more than ``color_tolerance``.

    Why the largest channel: a change in one channel alone (red to orange) counts in full, like
    the original's per-channel check."""

    # int16 so that the subtraction cannot wrap around like uint8 would.
    # Then the largest change of R, G and B, per pixel.
    delta = np.abs(a.astype(np.int16) - b.astype(np.int16)).max(axis=2)
    return delta > color_tolerance


def is_grey(image: NDArray[np.int16]) -> BoolMask:
    """Pixels whose R, G and B are within ``GREY_SPREAD`` of each other (white and black included)."""

    # largest channel minus smallest channel, per pixel
    return (image.max(axis=2) - image.min(axis=2)) <= GREY_SPREAD


def text_noise(a: RGBImage, b: RGBImage, diff: BoolMask, line_guard: int) -> BoolMask:
    """Differing pixels taken as text noise (see ``Options.text_noise``).

    Grey in both images, and not on a horizontal or vertical run of ``line_guard`` differing
    pixels: such a run is a line (grid, axis, border), never a glyph.

    Why grey: it's a shortcut aimed at black text, which is what the images this library targets
    use. It isn't a general text detector."""

    # grey in the reference and in the current image
    both_grey = is_grey(a.astype(np.int16)) & is_grey(b.astype(np.int16))

    # differing, grey in both, and not on a long straight run (a line)
    return diff & both_grey & ~straight_lines(diff, line_guard)


def straight_lines(diff: BoolMask, length: int) -> BoolMask:
    """Pixels on a horizontal or vertical run of at least ``length`` differing pixels."""

    # a full 1 x length strip across, or a full length x 1 strip down
    return solid_windows(diff, 1, length) | solid_windows(diff, length, 1)


def window_moved(
    reference: RGBImage, current: RGBImage, box: tuple[int, int, int, int], color_tolerance: int, shift: int
) -> bool:
    """Whether the window's content only moved: one offset makes it match, in both directions.

    ``box`` is (top, left, height, width). The window is forgiven if, for one single offset
    (dy, dx) of at most ``shift`` pixels, the reference window matches the current image moved
    by (dy, dx), and the current window matches the reference moved back by (dy, dx).

    * A line moved by 1 px: both match at that offset, so it is forgiven.
    * A line removed: the reference line has no match at any offset in the current image.
    * A line added: the current line has no match at any offset in the reference.
    * A "4" changed into an "8": no single offset turns one into the other.

    Why one offset for the whole window: if each pixel could look for its own match nearby, a
    changed digit would pass. Why both directions: checking only one way forgives an added line,
    because the blank reference window finds a blank spot 1 px away."""

    top, left, win_h, win_w = box
    height, width = reference.shape[:2]

    # every offset (dy, dx) of up to shift pixels, except no move at all
    for dy in range(-shift, shift + 1):
        for dx in range(-shift, shift + 1):
            if dy == 0 and dx == 0:
                continue

            # the window moved forward and moved back must both stay inside the image
            fits_forward  = 0 <= top + dy and top + dy + win_h <= height and 0 <= left + dx and left + dx + win_w <= width
            fits_backward = 0 <= top - dy and top - dy + win_h <= height and 0 <= left - dx and left - dx + win_w <= width
            if not (fits_forward and fits_backward):
                continue

            # the window, the window moved by (dy, dx), and the window moved back
            here = (slice(top, top + win_h), slice(left, left + win_w))
            forward = (slice(top + dy, top + dy + win_h), slice(left + dx, left + dx + win_w))
            backward = (slice(top - dy, top - dy + win_h), slice(left - dx, left - dx + win_w))

            # reference matches current moved forward, and current matches reference moved back
            if _same(reference[here], current[forward], color_tolerance) and _same(
                current[here], reference[backward], color_tolerance
            ):
                return True
    return False


def _same(a: RGBImage, b: RGBImage, color_tolerance: int) -> bool:
    """Whether every pixel of ``a`` matches ``b`` within ``color_tolerance``."""

    # every channel of every pixel within the tolerance
    return bool((np.abs(a.astype(np.int16) - b.astype(np.int16)) <= color_tolerance).all())


def clusters_scan(
    diff: BoolMask, windows: list[Window], forgive: Callable[[int, int, int, int], bool] | None = None
) -> BoolMask:
    """Pixels covered by a window full of differences, found pixel by pixel.

    Each differing pixel is taken as the bottom-right corner of every window: if all pixels
    of that window differ, the window is a cluster. Every full window has exactly one
    bottom-right corner, and that corner is a differing pixel, so none is missed.

    ``forgive(top, left, height, width)``, if given, can excuse a full window (see
    ``Options.shift_tolerance``)."""

    clusters = np.zeros_like(diff)
    for top, left, win_h, win_w in find_windows(diff, windows, forgive):
        clusters[top : top + win_h, left : left + win_w] = True
    return clusters


def find_windows(
    diff: BoolMask, windows: list[Window], forgive: Callable[[int, int, int, int], bool] | None = None
) -> Iterator[tuple[int, int, int, int]]:
    """Each window full of differences, as (top, left, height, width), as soon as it is found.

    The search behind :func:`clusters_scan`. :func:`matches` stops at the first one."""

    # every differing pixel, as row numbers and column numbers
    ys, xs = np.nonzero(diff)

    # one (y, x) per differing pixel, top to bottom, left to right
    for y, x in zip(ys.tolist(), xs.tolist(), strict=True):
        # the square and the two strips
        for win_h, win_w in windows:
            # this pixel as the bottom-right corner of the window
            top = y - win_h + 1
            left = x - win_w + 1

            # off the image, or one pixel of the window does not differ
            if top < 0 or left < 0 or not diff[top : y + 1, left : x + 1].all():
                continue

            # the content only moved (shift_tolerance)
            if forgive is not None and forgive(top, left, win_h, win_w):
                continue

            # a full window: a cluster
            yield top, left, win_h, win_w


def clusters_connected(
    diff: BoolMask,
    min_pixels: int,
    forgive: Callable[[int, int, int, int], bool] | None = None,
    diagonals: bool = True,
) -> BoolMask:
    """Pixels of connected groups of at least ``min_pixels`` differing pixels.

    ``forgive(top, left, height, width)``, if given, can excuse a group, judged on its
    bounding box (see ``Options.shift_tolerance``).

    Why the bounding box: the shift check can then treat a group like any other window, the
    same as the square and strips."""

    clusters = np.zeros_like(diff)
    for group in find_groups(diff, min_pixels, forgive, diagonals):
        for y, x in group:
            clusters[y, x] = True
    return clusters


def find_groups(
    diff: BoolMask,
    min_pixels: int,
    forgive: Callable[[int, int, int, int], bool] | None = None,
    diagonals: bool = True,
) -> Iterator[list[tuple[int, int]]]:
    """Each connected group of at least ``min_pixels`` differing pixels, as soon as it is found.

    The search behind :func:`clusters_connected`. :func:`matches` stops at the first one."""

    for group in connected_groups(diff, diagonals):
        if len(group) < min_pixels:
            continue
        ys = [y for y, _ in group]
        xs = [x for _, x in group]
        top, left = min(ys), min(xs)
        if forgive is not None and forgive(top, left, max(ys) - top + 1, max(xs) - left + 1):
            continue
        yield group


NEIGHBOURS_4 = ((-1, 0), (1, 0), (0, -1), (0, 1))
NEIGHBOURS_8 = (*NEIGHBOURS_4, (-1, -1), (-1, 1), (1, -1), (1, 1))


def connected_groups(mask: BoolMask, diagonals: bool = True) -> Iterator[list[tuple[int, int]]]:
    """Groups of True pixels that touch, as (y, x) lists, one group at a time.

    A flood fill: start from a pixel not yet seen, then keep adding its touching neighbours.
    With ``diagonals`` (8 neighbours) a checkerboard of differences is one single group,
    without (4 neighbours) it is single pixels."""

    neighbours = NEIGHBOURS_8 if diagonals else NEIGHBOURS_4
    height, width = mask.shape
    seen = np.zeros_like(mask)
    starts_y, starts_x = np.nonzero(mask)
    for start in zip(starts_y.tolist(), starts_x.tolist(), strict=True):
        if seen[start]:
            continue
        seen[start] = True
        to_visit = [start]
        group: list[tuple[int, int]] = []
        while to_visit:
            y, x = to_visit.pop()
            group.append((y, x))
            for dy, dx in neighbours:
                ny, nx = y + dy, x + dx
                if 0 <= ny < height and 0 <= nx < width and mask[ny, nx] and not seen[ny, nx]:
                    seen[ny, nx] = True
                    to_visit.append((ny, nx))
        yield group


def clusters_vectorized(diff: BoolMask, windows: list[Window]) -> BoolMask:
    """Pixels covered by a window full of differences, found for all positions at once."""

    clusters = np.zeros_like(diff)
    for win_h, win_w in windows:
        clusters |= solid_windows(diff, win_h, win_w)
    return clusters


def solid_windows(mask: BoolMask, win_h: int, win_w: int) -> BoolMask:
    """Pixels covered by at least one ``win_h`` x ``win_w`` window that is entirely True.

    How it works, in two steps of the same trick:

    1. A summed-area table gives, for every window position, how many True pixels it holds
       (four lookups per window, see :func:`_window_sums`). A window is full when that count
       equals ``win_h * win_w``. This marks each full window by its top-left corner.
    2. A pixel is covered if some full window has its top-left corner up to ``win_h - 1``
       rows above and ``win_w - 1`` columns left of it. Counting the marked corners in that
       range is again a window sum, over the corner map padded back to the image size."""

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
    """Number of True values in every ``win_h`` x ``win_w`` window (summed-area table).

    ``table[y, x]`` holds the number of True values above and left of ``(y, x)``. The count
    inside any rectangle is then its bottom-right total, minus the strip above, minus the
    strip to the left, plus the top-left corner that was subtracted twice."""

    # one extra row and column of zeros on top and left, so the first windows need no special case
    table = np.zeros((mask.shape[0] + 1, mask.shape[1] + 1), dtype=np.int64)

    # running total down each column, then along each row: the count above and left of each pixel
    table[1:, 1:] = mask.cumsum(axis=0, dtype=np.int64).cumsum(axis=1)

    # each slice is one corner of every window at once:
    # bottom-right, minus above, minus left, plus top-left (subtracted twice)
    return (
        table[win_h:, win_w:]
        - table[:-win_h, win_w:]
        - table[win_h:, :-win_w]
        + table[:-win_h, :-win_w]
    )


def _windows(opts: Options) -> list[Window]:
    return [
        (opts.square, opts.square),
        (opts.strip_width, opts.strip_length),  # horizontal strip
        (opts.strip_length, opts.strip_width),  # vertical strip
    ]


def _check_image(image: RGBImage, name: str) -> None:
    if image.ndim != 3 or image.shape[2] != 3 or image.dtype != np.uint8:
        raise ValueError(
            f"{name} must be a uint8 array of shape (height, width, 3), "
            f"got {image.dtype} {image.shape}"
        )
