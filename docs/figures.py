"""Figures for docs/options.md: what each option sees, where it works and where it fails.

Run with ``uv run python -m docs.figures``. Every figure is drawn here, from small synthetic
images or from crops of the benchmark's generated charts, and written to ``docs/figures/``.

Each figure shows the reference, the current image, then what clusterdiff sees with one or more
settings, drawn by the library's :func:`clusterdiff.highlight.highlight`.
"""

from dataclasses import replace
from pathlib import Path
from typing import Literal

import numpy as np
from matplotlib.backends.backend_agg import FigureCanvasAgg
from matplotlib.figure import Figure
from numpy.typing import NDArray

from benchmark.charts import NOISE, REGRESSIONS, base_chart, render
from benchmark.wafers import WAFER_REGRESSIONS, base_wafer, render_wafer
from clusterdiff.compare import Options, RGBImage, compare, diff_mask
from clusterdiff.highlight import highlight

OUT = Path(__file__).parent / "figures"

WHITE = (255, 255, 255)
BLACK = (0, 0, 0)

type Colour = tuple[int, int, int]
type Change = Literal["noise", "real change"]


# --- what clusterdiff sees ---------------------------------------------------------------------


def seen(reference: RGBImage, current: RGBImage, opts: Options) -> tuple[RGBImage, bool]:
    """What clusterdiff sees: the library's own highlight image, and its answer."""
    result = compare(reference, current, opts)
    return highlight(current, result), result.matches


def verdict(matches: bool, change: Change) -> tuple[str, bool]:
    """Panel caption, and whether clusterdiff gave the right answer."""
    if change == "noise":
        return ("matches: tolerated", True) if matches else ("fails: false alarm", False)
    return ("matches: missed", False) if matches else ("fails: caught", True)


type Box = tuple[int, int, int, int]
"""A crop as (top, left, height, width)."""


def figure(
    name: str,
    change: Change,
    reference: RGBImage,
    current: RGBImage,
    settings: dict[str, Options],
    box: Box | None = None,
) -> None:
    """Reference, current, then one 'seen' panel per setting, in one row.

    ``change`` says what the pair is, so each panel can say whether the answer was right.
    The comparison always runs on the whole images; ``box`` only crops what is shown, so a
    long line keeps its full length even when the figure shows a piece of it.
    """
    def shown(image: RGBImage) -> RGBImage:
        return image if box is None else crop(image, *box)

    panels: list[tuple[str, RGBImage, bool | None]] = [
        ("Reference", shown(reference), None),
        (f"Current ({change})", shown(current), None),
    ]
    for label, opts in settings.items():
        image, matches = seen(reference, current, opts)
        caption, right = verdict(matches, change)
        panels.append((f"{label}\n{caption}", shown(image), right))

    height, width = panels[0][1].shape[:2]
    panel_w = 2.4
    fig = Figure(figsize=(panel_w * len(panels), panel_w * height / width + 0.6), dpi=100)
    canvas = FigureCanvasAgg(fig)
    for i, (title, image, right) in enumerate(panels):
        ax = fig.add_subplot(1, len(panels), i + 1)
        ax.imshow(image, interpolation="nearest")
        ax.set_xticks([])
        ax.set_yticks([])
        for spine in ax.spines.values():
            spine.set_edgecolor("#bbbbbb")
        colour = "#222222" if right is None else ("#1d7a3a" if right else "#b01e2d")
        ax.set_title(title, fontsize=10, color=colour)
    fig.tight_layout()
    OUT.mkdir(exist_ok=True)
    canvas.print_png(OUT / f"{name}.png")


# --- synthetic images ---------------------------------------------------------------------------


def blank(height: int = 24, width: int = 24) -> RGBImage:
    image = np.empty((height, width, 3), dtype=np.uint8)
    image[:, :] = WHITE
    return image


def block(image: RGBImage, y: int, x: int, h: int, w: int, colour: Colour = BLACK) -> RGBImage:
    out = image.copy()
    out[y : y + h, x : x + w] = colour
    return out


def glyph(rows: list[str], scale: int = 4) -> RGBImage:
    image = blank()
    for row, line in enumerate(rows):
        for col, cell in enumerate(line):
            if cell == "#":
                image = block(image, 2 + row * scale, 2 + col * scale, scale, scale)
    return image


def ring(outer: float = 6.5, inner: float = 4.0) -> RGBImage:
    yy, xx = np.mgrid[0:24, 0:24]
    distance: NDArray[np.float64] = np.hypot(yy - 12, xx - 12)
    image = blank()
    image[(distance <= outer) & (distance >= inner)] = (30, 100, 180)
    return image


def crop(image: RGBImage, top: int, left: int, height: int, width: int) -> RGBImage:
    return image[top : top + height, left : left + width].copy()


# --- figures ------------------------------------------------------------------------------------


def window_rule() -> None:
    """Scattered noise is tolerated, a solid block fails."""
    rng = np.random.default_rng(3)
    current = blank()
    noise = rng.random((24, 24)) < 0.15
    current[noise] = (120, 120, 120)
    current = block(current, 14, 14, 5, 5)
    figure("window_rule", "real change", blank(), current, {"Default": Options()})


def strip_width() -> None:
    """A removed 1 px line: strip 1 catches it, strip 2 lets it through."""
    reference = block(blank(), 11, 0, 1, 24, (180, 180, 180))
    figure("strip_width", "real change", reference, blank(), {"strip_width=1 (default)": Options(), "strip_width=2": Options(strip_width=2)})


def color_tolerance() -> None:
    """A light grid line is 38 levels from white: seen at 25, invisible at 40."""
    reference = block(blank(), 11, 0, 1, 24, (217, 217, 217))
    figure(
        "color_tolerance",
        "real change",
        reference,
        blank(),
        {"color_tolerance=25 (default)": Options(), "color_tolerance=40": Options(color_tolerance=40)},
    )


def gradient_step() -> None:
    """One die moved 5% along a gradient colour scale."""
    wafer = base_wafer("wafer gradient", 1)
    reference = render_wafer(wafer)
    current = render_wafer(WAFER_REGRESSIONS["die value +5% of scale"](wafer))
    ys, xs = np.nonzero(diff_mask(reference, current, 0))
    top, left = int(ys.mean()) - 20, int(xs.mean()) - 20
    figure(
        "gradient_step",
        "real change",
        reference,
        current,
        {"color_tolerance=25 (default)": Options(), "color_tolerance=10": Options(color_tolerance=10)},
        box=(top, left, 40, 40),
    )


def small_die() -> None:
    """A 4 px die changes bin: too small for the default 4 x 4 square once its border is drawn."""
    wafer = base_wafer("wafer bins, small dies", 0)
    reference = render_wafer(wafer)
    current = render_wafer(WAFER_REGRESSIONS["small die changed bin"](wafer))
    ys, xs = np.nonzero(diff_mask(reference, current, 0))
    top, left = int(ys.mean()) - 12, int(xs.mean()) - 12
    figure(
        "small_die",
        "real change",
        reference,
        current,
        {"square=4 (default)": Options(), "square=2": Options(square=2)},
        box=(top, left, 24, 24),
    )


def shift_tolerance() -> None:
    """A line moved by 1 px is forgiven; a 4 turned into an 8 is not."""
    reference = block(blank(), 11, 0, 1, 24, (110, 110, 110))
    current = block(blank(), 12, 0, 1, 24, (110, 110, 110))
    shift = {"shift_tolerance=0 (default)": Options(), "shift_tolerance=1": Options(shift_tolerance=1)}
    figure("shift_moved_line", "noise", reference, current, shift)
    four = glyph([".#.#.", ".#.#.", ".###.", "...#.", "...#."])
    eight = glyph([".###.", ".#.#.", ".###.", ".#.#.", ".###."])
    figure("shift_changed_digit", "real change", four, eight, shift)


def connected_rule() -> None:
    """A hollow marker removed: no straight strip fits in it, a connected group does."""
    figure(
        "connected_ring",
        "real change",
        ring(),
        blank(),
        {
            "strip_width=3": Options(strip_width=3),
            'cluster_rule="connected"': Options(cluster_rule="connected", min_group_pixels=20),
        },
    )


def diagonals() -> None:
    """A checkerboard: single pixels for windows, one big group with diagonals."""
    current = blank()
    current[::2, ::2] = (120, 120, 120)
    current[1::2, 1::2] = (120, 120, 120)
    connected = Options(cluster_rule="connected", min_group_pixels=20)
    figure(
        "group_diagonals",
        "noise",
        blank(),
        current,
        {
            "windows (default)": Options(),
            "connected, 8 neighbours": connected,
            "connected, 4 neighbours": replace(connected, group_diagonals=False),
        },
    )


def text_noise() -> None:
    """Real chart crops: text jitter forgiven, a removed grid line kept, changed text forgiven."""
    chart = base_chart("bars", 0)
    reference = render(chart)
    settings = {"Default": Options(), "text_noise=True": Options(text_noise=True)}

    label_area = (154, 34, 22, 44)
    jittered = render(chart, replace(NOISE["text jitter 0.5 px"], jitter_seed=1))
    figure("text_noise_jitter", "noise", reference, jittered, settings, box=label_area)

    no_grid = render(REGRESSIONS["missing grid line"](chart))
    figure("text_noise_grid_line", "real change", reference, no_grid, settings, box=label_area)

    tick_area = (356, 364, 18, 30)
    renamed = render(REGRESSIONS["tick label changed"](chart))
    figure("text_noise_changed_text", "real change", reference, renamed, settings, box=tick_area)


def main() -> None:
    window_rule()
    strip_width()
    color_tolerance()
    gradient_step()
    small_die()
    shift_tolerance()
    connected_rule()
    diagonals()
    text_noise()
    print(f"Figures written to {OUT}")


if __name__ == "__main__":
    main()
