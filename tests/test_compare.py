"""Behaviour of the comparison, on small synthetic images written in the tests themselves."""

from collections.abc import Callable
from dataclasses import replace

import numpy as np
import pytest

from clusterdiff.compare import (
    BoolMask,
    Method,
    Options,
    RGBImage,
    clusters_scan,
    clusters_vectorized,
    compare,
    matches,
    solid_windows,
)
from clusterdiff.highlight import AMBER, RED, highlight

WHITE = (255, 255, 255)
BLACK = (0, 0, 0)


def blank(height: int = 32, width: int = 32, color: tuple[int, int, int] = WHITE) -> RGBImage:
    img = np.empty((height, width, 3), dtype=np.uint8)
    img[:, :] = color
    return img


def with_block(
    img: RGBImage, y: int, x: int, h: int, w: int, color: tuple[int, int, int] = BLACK
) -> RGBImage:
    out = img.copy()
    out[y : y + h, x : x + w] = color
    return out


# --- identical and noisy images --------------------------------------------------------------


def test_identical_images_match() -> None:
    img = blank()
    result = compare(img, img)
    assert result.matches
    assert result.diff_pixels == 0


def test_small_color_shift_within_tolerance_matches() -> None:
    result = compare(blank(), blank(color=(235, 240, 250)), Options(color_tolerance=25))
    assert result.matches
    assert result.diff_pixels == 0


def test_scattered_noise_matches_even_with_many_differing_pixels() -> None:
    """A checkerboard differs on half the pixels, but never forms a solid block."""

    current = blank()
    current[::2, ::2] = BLACK
    current[1::2, 1::2] = BLACK
    result = compare(blank(), current)
    assert result.diff_pixels == 32 * 32 // 2
    assert result.matches


def test_one_pixel_edge_shift_fails_by_default_but_matches_when_tolerated() -> None:
    """An edge moved by one pixel leaves thin lines of differences.

    The default catches every 1 px line, so it fails. Tolerating it is an explicit choice."""

    reference = with_block(blank(), 8, 8, 16, 10)
    current = with_block(blank(), 8, 9, 16, 10)
    assert not compare(reference, current).matches
    assert compare(reference, current, Options(shift_tolerance=1)).matches
    assert compare(reference, current, Options(strip_width=2)).matches


# --- real changes ------------------------------------------------------------------------------


@pytest.mark.parametrize("method", ["scan", "vectorized"])
def test_solid_square_fails(method: Method) -> None:
    result = compare(blank(), with_block(blank(), 10, 10, 4, 4), Options(method=method))
    assert not result.matches
    assert result.cluster_pixels == 16


def test_square_one_pixel_too_small_matches() -> None:
    assert compare(blank(), with_block(blank(), 10, 10, 3, 3)).matches


@pytest.mark.parametrize(("h", "w"), [(2, 8), (8, 2)], ids=["horizontal", "vertical"])
def test_thin_strip_fails(h: int, w: int) -> None:
    assert not compare(blank(), with_block(blank(), 5, 5, h, w)).matches


def test_one_pixel_line_fails_by_default_but_passes_with_strip_width_2() -> None:
    """The trade-off of strip_width, documented as a test: 2 is blind to 1-pixel lines."""

    current = with_block(blank(), 16, 0, 1, 32)
    assert not compare(blank(), current).matches
    assert compare(blank(), current, Options(strip_width=2)).matches


def test_cluster_mask_points_at_the_change() -> None:
    result = compare(blank(), with_block(blank(), 20, 3, 5, 5))
    ys, xs = np.nonzero(result.cluster_mask)
    assert (ys.min(), ys.max(), xs.min(), xs.max()) == (20, 24, 3, 7)


# --- sizes and masks ---------------------------------------------------------------------------


def test_size_difference_within_tolerance_compares_shared_area() -> None:
    assert compare(blank(32, 32), blank(34, 33)).matches


def test_size_difference_beyond_tolerance_fails() -> None:
    result = compare(blank(32, 32), blank(35, 32))
    assert result.size_mismatch
    assert not result.matches


def test_ignored_region_is_not_compared() -> None:
    ignore: BoolMask = np.zeros((32, 32), dtype=np.bool_)
    ignore[0:10, 0:10] = True
    current = with_block(blank(), 2, 2, 6, 6)
    assert not compare(blank(), current).matches
    assert compare(blank(), current, ignore=ignore).matches


def test_ignore_mask_of_wrong_shape_is_rejected() -> None:
    with pytest.raises(ValueError, match="ignore mask shape"):
        compare(blank(), blank(), ignore=np.zeros((5, 5), dtype=np.bool_))


# --- input validation --------------------------------------------------------------------------


def test_non_rgb_input_is_rejected() -> None:
    with pytest.raises(ValueError, match="reference must be"):
        compare(np.zeros((4, 4), dtype=np.uint8), blank(4, 4))


@pytest.mark.parametrize(
    "make_options",
    [
        lambda: Options(color_tolerance=256),
        lambda: Options(size_tolerance=-1),
        lambda: Options(square=0),
    ],
    ids=["color_tolerance", "size_tolerance", "square"],
)
def test_invalid_options_are_rejected(make_options: Callable[[], Options]) -> None:
    with pytest.raises(ValueError):
        make_options()


# --- the window search itself ------------------------------------------------------------------


def test_solid_windows_finds_exact_full_windows_only() -> None:
    mask: BoolMask = np.zeros((6, 6), dtype=np.bool_)
    mask[1:4, 1:4] = True  # a 3x3 block
    assert solid_windows(mask, 3, 3).sum() == 9
    assert solid_windows(mask, 4, 4).sum() == 0


def test_solid_windows_larger_than_image_finds_nothing() -> None:
    assert not solid_windows(np.ones((3, 3), dtype=np.bool_), 4, 4).any()


@pytest.mark.parametrize("density", [0.1, 0.5, 0.8, 0.95])
def test_scan_and_vectorized_find_the_same_clusters(density: float) -> None:
    """The two methods are interchangeable: same clusters on random masks of any density."""

    rng = np.random.default_rng(seed=0)
    windows = [(4, 4), (2, 8), (8, 2), (1, 1), (1, 30)]
    for _ in range(20):
        mask: BoolMask = rng.random((24, 30)) < density
        assert np.array_equal(clusters_scan(mask, windows), clusters_vectorized(mask, windows))


def test_scan_finds_windows_touching_the_image_borders() -> None:
    mask: BoolMask = np.zeros((6, 6), dtype=np.bool_)
    mask[0:4, 0:4] = True  # top-left corner
    mask[4:6, 0:6] = True  # bottom edge, full width
    found = clusters_scan(mask, [(4, 4), (2, 6)])
    assert found.sum() == 16 + 12


# --- shift tolerance ---------------------------------------------------------------------------

THIN_LINES = Options(strip_width=1, shift_tolerance=1)
"""Catches 1-pixel lines, but forgives pixels that only moved by 1 px."""


def test_line_moved_by_one_pixel_matches_with_shift_tolerance() -> None:
    reference = with_block(blank(), 10, 0, 1, 32, color=(128, 128, 128))
    current = with_block(blank(), 11, 0, 1, 32, color=(128, 128, 128))
    assert not compare(reference, current, Options(strip_width=1)).matches
    assert compare(reference, current, THIN_LINES).matches


def test_removed_line_fails_even_with_shift_tolerance() -> None:
    reference = with_block(blank(), 10, 0, 1, 32, color=(200, 200, 200))
    assert not compare(reference, blank(), THIN_LINES).matches


def test_added_line_fails_even_with_shift_tolerance() -> None:
    current = with_block(blank(), 10, 0, 1, 32, color=(200, 200, 200))
    assert not compare(blank(), current, THIN_LINES).matches


def test_whole_image_shifted_by_one_pixel_matches_with_shift_tolerance() -> None:
    reference = with_block(with_block(blank(), 4, 4, 1, 20), 8, 8, 10, 10, color=(0, 90, 200))
    current = blank()
    current[1:, 1:] = reference[:-1, :-1]
    assert compare(reference, current, THIN_LINES).matches


def test_change_in_a_shifted_image_still_fails_with_shift_tolerance() -> None:
    """The moved content is forgiven, the changed content is not."""

    reference = with_block(with_block(blank(), 4, 4, 1, 20), 8, 8, 10, 10, color=(0, 90, 200))
    changed = with_block(reference, 8, 8, 10, 10, color=(200, 30, 30))
    current = blank()
    current[1:, 1:] = changed[:-1, :-1]
    result = compare(reference, current, THIN_LINES)
    assert not result.matches
    assert result.shifted_mask[5, 5:24].all()  # the moved line


def test_solid_change_still_fails_with_shift_tolerance() -> None:
    """Inside a new block, no pixel has a match nearby in the old image."""

    assert not compare(blank(), with_block(blank(), 10, 10, 6, 6), THIN_LINES).matches


def test_negative_shift_tolerance_is_rejected() -> None:
    with pytest.raises(ValueError, match="shift_tolerance"):
        Options(shift_tolerance=-1)


def glyph(rows: list[str], scale: int = 4) -> RGBImage:
    """A blocky glyph from a text pattern (# = ink), each cell drawn as scale x scale pixels."""

    img = blank()
    for row, line in enumerate(rows):
        for col, cell in enumerate(line):
            if cell == "#":
                img = with_block(img, 2 + row * scale, 2 + col * scale, scale, scale)
    return img


def test_changed_digit_fails_even_with_shift_tolerance() -> None:
    """Each new ink pixel of the 8 has old ink within 1 px, but no single offset turns 4 into 8."""

    four = glyph([".#.#.", ".#.#.", ".###.", "...#.", "...#."])
    eight = glyph([".###.", ".#.#.", ".###.", ".#.#.", ".###."])
    assert not compare(four, eight, THIN_LINES).matches


# --- connected-group rule ----------------------------------------------------------------------

CONNECTED = Options(cluster_rule="connected", min_group_pixels=20)


def ring(outer: float = 5.5, inner: float = 3.0) -> RGBImage:
    """A dark ring, like a hollow marker: curved, never 3 px wide in a straight line."""

    yy, xx = np.mgrid[0:32, 0:32]
    distance = np.hypot(yy - 16, xx - 16)
    img = blank()
    img[(distance <= outer) & (distance >= inner)] = BLACK
    return img


def test_curved_change_fails_with_connected_rule_but_not_with_strip_3() -> None:
    removed_marker = ring()
    assert compare(removed_marker, blank(), Options(strip_width=3)).matches
    assert not compare(removed_marker, blank(), CONNECTED).matches


def test_group_smaller_than_min_group_pixels_matches() -> None:
    current = with_block(blank(), 10, 10, 4, 4)  # 16 connected pixels
    assert compare(blank(), current, CONNECTED).matches
    assert not compare(blank(), current, Options(cluster_rule="connected", min_group_pixels=16)).matches


def test_solid_change_of_39_pixels_is_missed_by_40_px_groups_but_caught_by_default() -> None:
    """The trade-off of big groups: a real change one pixel under the size passes."""

    current = with_block(blank(), 10, 10, 3, 13)  # 39 connected pixels, like a changed small digit
    big_groups = Options(cluster_rule="connected", min_group_pixels=40, group_diagonals=False)
    assert compare(blank(), current, big_groups).matches
    assert matches(blank(), current, big_groups)
    assert not compare(blank(), current).matches


def test_diagonal_pixels_belong_to_the_same_group() -> None:
    """Diagonals count as touching: a checkerboard is one big group, unlike with windows."""

    current = blank()
    current[::2, ::2] = BLACK
    current[1::2, 1::2] = BLACK
    assert compare(blank(), current).matches
    assert not compare(blank(), current, CONNECTED).matches


def test_checkerboard_is_single_pixels_without_diagonals() -> None:
    current = blank()
    current[::2, ::2] = BLACK
    current[1::2, 1::2] = BLACK
    assert compare(blank(), current, replace(CONNECTED, group_diagonals=False)).matches


def test_solid_block_is_one_group_with_or_without_diagonals() -> None:
    current = with_block(blank(), 10, 10, 5, 5)  # 25 pixels
    assert not compare(blank(), current, replace(CONNECTED, group_diagonals=False)).matches


def test_line_moved_by_one_pixel_matches_with_connected_rule_and_shift_tolerance() -> None:
    reference = with_block(blank(), 10, 0, 1, 32, color=(128, 128, 128))
    current = with_block(blank(), 11, 0, 1, 32, color=(128, 128, 128))
    assert not compare(reference, current, CONNECTED).matches
    assert compare(reference, current, replace(CONNECTED, shift_tolerance=1)).matches


def test_min_group_pixels_below_one_is_rejected() -> None:
    with pytest.raises(ValueError, match="min_group_pixels"):
        Options(min_group_pixels=0)



# --- text noise --------------------------------------------------------------------------------

TEXT_NOISE = Options(text_noise=True)
GREY = (150, 150, 150)
DARK_GREY = (70, 70, 70)


def test_grey_text_redrawn_differently_matches_with_text_noise() -> None:
    """Anti-aliased text redrawn darker: grey to grey, forgiven as text noise."""

    reference = with_block(blank(), 8, 8, 10, 10, color=GREY)
    current = with_block(blank(), 8, 8, 10, 10, color=DARK_GREY)
    assert not compare(reference, current).matches
    assert compare(reference, current, TEXT_NOISE).matches


def test_coloured_change_of_the_same_size_still_fails_with_text_noise() -> None:
    reference = with_block(blank(), 8, 8, 10, 10, color=(150, 150, 220))
    current = with_block(blank(), 8, 8, 10, 10, color=(70, 70, 140))
    assert not compare(reference, current, TEXT_NOISE).matches


def test_grey_to_colour_change_still_fails_with_text_noise() -> None:
    reference = with_block(blank(), 8, 8, 10, 10, color=GREY)
    current = with_block(blank(), 8, 8, 10, 10, color=(150, 150, 220))
    assert not compare(reference, current, TEXT_NOISE).matches


def test_removed_light_grid_line_still_fails_with_text_noise() -> None:
    """A line is longer than any glyph: the line guard keeps it."""

    grid_line = with_block(blank(), 10, 0, 1, 32, color=(217, 217, 217))
    assert not compare(grid_line, blank(), TEXT_NOISE).matches
    assert not compare(blank(), grid_line, TEXT_NOISE).matches


def test_grey_line_shorter_than_line_guard_is_taken_as_text() -> None:
    short_line = with_block(blank(), 10, 0, 1, 12, color=(217, 217, 217))
    assert compare(short_line, blank(), TEXT_NOISE).matches
    assert not compare(short_line, blank(), replace(TEXT_NOISE, line_guard=8)).matches


def test_text_noise_also_forgives_changed_text() -> None:
    """The caveat, documented as a test: a "4" turned into an "8" is forgiven too."""

    four = glyph([".#.#.", ".#.#.", ".###.", "...#.", "...#."])
    eight = glyph([".###.", ".#.#.", ".###.", ".#.#.", ".###."])
    assert not compare(four, eight).matches
    assert compare(four, eight, TEXT_NOISE).matches


def test_line_guard_below_one_is_rejected() -> None:
    with pytest.raises(ValueError, match="line_guard"):
        Options(line_guard=0)


# --- what the result explains ------------------------------------------------------------------


def test_every_differing_pixel_is_in_exactly_one_result_mask() -> None:
    reference = with_block(blank(), 10, 0, 1, 32, color=(110, 110, 110))
    current = with_block(blank(), 11, 0, 1, 32, color=(110, 110, 110))
    current = with_block(current, 20, 20, 6, 6)
    current[2::2, 2:12:2] = (90, 90, 90)
    result = compare(reference, current, Options(shift_tolerance=1))
    masks = [result.cluster_mask, result.shifted_mask, result.text_noise_mask, result.tolerated_mask]
    assert (np.stack(masks).sum(axis=0) == result.diff_mask).all()
    assert result.cluster_mask.any() and result.shifted_mask.any() and result.tolerated_mask.any()


def test_shifted_mask_shows_the_line_forgiven_as_moved() -> None:
    reference = with_block(blank(), 10, 0, 1, 32, color=(110, 110, 110))
    current = with_block(blank(), 11, 0, 1, 32, color=(110, 110, 110))
    assert not compare(reference, current).shifted_mask.any()
    result = compare(reference, current, Options(shift_tolerance=1))
    assert (result.shifted_mask == result.diff_mask).all()
    assert not result.cluster_mask.any()


def test_text_noise_mask_shows_the_grey_pixels_forgiven() -> None:
    reference = with_block(blank(), 8, 8, 10, 10, color=GREY)
    current = with_block(blank(), 8, 8, 10, 10, color=DARK_GREY)
    result = compare(reference, current, TEXT_NOISE)
    assert (result.text_noise_mask == result.diff_mask).all()
    assert result.diff_pixels == 100


def test_scattered_noise_is_all_tolerated() -> None:
    current = blank()
    current[::2, ::2] = BLACK
    result = compare(blank(), current)
    assert (result.tolerated_mask == result.diff_mask).all()


def test_highlight_colours_each_pixel_by_the_decision() -> None:
    current = with_block(blank(), 20, 20, 6, 6)  # a solid block: a cluster
    current[2, 2] = BLACK  # a lone pixel: tolerated
    result = compare(blank(), current)
    image = highlight(current, result)
    assert tuple(image[22, 22]) == RED
    assert tuple(image[2, 2]) == AMBER
    assert tuple(image[10, 10]) == (255, 255, 255)  # unchanged white stays white


# --- matches: the fast pass or fail ------------------------------------------------------------


def _scattered_noise() -> RGBImage:
    rng = np.random.default_rng(1)
    img = blank()
    img[rng.random((32, 32)) < 0.15] = (120, 120, 120)
    return img


AGREEMENT_PAIRS: dict[str, tuple[RGBImage, RGBImage]] = {
    "identical": (blank(), blank()),
    "scattered noise": (blank(), _scattered_noise()),
    "solid block": (blank(), with_block(blank(), 10, 10, 6, 6)),
    "line moved by 1 px": (
        with_block(blank(), 10, 0, 1, 32, color=(128, 128, 128)),
        with_block(blank(), 11, 0, 1, 32, color=(128, 128, 128)),
    ),
    "line removed": (with_block(blank(), 10, 0, 1, 32, color=(200, 200, 200)), blank()),
    "grey block redrawn": (with_block(blank(), 8, 8, 6, 6, color=(90, 90, 90)), with_block(blank(), 8, 9, 6, 6, color=(90, 90, 90))),
    "size mismatch": (blank(), blank(40, 40)),
}

AGREEMENT_OPTIONS: dict[str, Options] = {
    "default": Options(),
    "vectorized": Options(method="vectorized"),
    "strip 3": Options(strip_width=3),
    "shift 1": Options(shift_tolerance=1),
    "connected": Options(cluster_rule="connected"),
    "connected, 4 neighbours, shift 1": Options(cluster_rule="connected", group_diagonals=False, shift_tolerance=1),
    "text noise": Options(text_noise=True),
}


@pytest.mark.parametrize("pair", AGREEMENT_PAIRS)
@pytest.mark.parametrize("setting", AGREEMENT_OPTIONS)
def test_matches_gives_the_same_answer_as_compare(pair: str, setting: str) -> None:
    reference, current = AGREEMENT_PAIRS[pair]
    opts = AGREEMENT_OPTIONS[setting]
    assert matches(reference, current, opts) == compare(reference, current, opts).matches


def test_matches_applies_the_ignore_mask() -> None:
    current = with_block(blank(), 10, 10, 6, 6)
    ignore = np.zeros((32, 32), dtype=np.bool_)
    ignore[8:20, 8:20] = True
    assert not matches(blank(), current)
    assert matches(blank(), current, ignore=ignore)
