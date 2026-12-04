"""Generated chart images for the benchmark: base charts, noise variants and real regressions.

Every image is drawn here with matplotlib, so the benchmark needs no image files.

* A **noise** variant renders the same chart with different rendering details, the kind of
  change that happens between machines, browsers or library versions. It must still match.
* A **regression** variant changes what the chart shows, even slightly. It must fail.
"""

from collections.abc import Callable
from dataclasses import dataclass, replace
from typing import Literal

import matplotlib as mpl
import numpy as np
from matplotlib.backends.backend_agg import FigureCanvasAgg
from matplotlib.figure import Figure
from matplotlib.text import Text
from matplotlib.transforms import Affine2D
from matplotlib.typing import LegendLocType, RcKeyType

from clusterdiff.compare import RGBImage

type Kind = Literal["bars", "lines"]

WIDTH_PX = 640
HEIGHT_PX = 400
DPI = 100
CATEGORIES = ("Q1", "Q2", "Q3", "Q4", "Q5", "Q6")


@dataclass(frozen=True, slots=True)
class Chart:
    """What a chart shows. Regressions change one field."""

    kind: Kind
    series_a: tuple[float, ...]
    series_b: tuple[float, ...]
    labels: tuple[str, ...] = CATEGORIES
    legend_loc: LegendLocType = "upper left"
    color_b: str = "tab:orange"
    hidden_marker: int | None = None
    """Index of a point of series A drawn without its marker (lines only)."""
    hidden_grid_line: int | None = None
    """Index of a horizontal grid line left out."""
    left_axis_line: bool = True


@dataclass(frozen=True, slots=True)
class Rendering:
    """How a chart is drawn. Noise variants change one field."""

    hinting: str = "default"
    pixel_snapping: bool = True
    subpixel_offset: float = 0.0
    """Shift of the plot area, in pixels (a fraction moves every anti-aliased edge)."""
    shift_whole_image: bool = False
    """Move the whole image 1 px right and down."""
    text_jitter: float = 0.0
    """Move each text item by a random offset of up to this many pixels, or leave it in place
    (one item in two), as a chart drawn client-side can between two loads of the same page."""
    jitter_seed: int = 0
    """Seed of those random offsets, so each chart jitters differently but reproducibly."""


def base_chart(kind: Kind, seed: int) -> Chart:
    rng = np.random.default_rng(seed)
    a = tuple(float(v) for v in rng.uniform(20, 90, len(CATEGORIES)).round(1))
    b = tuple(float(v) for v in rng.uniform(20, 90, len(CATEGORIES)).round(1))
    return Chart(kind=kind, series_a=a, series_b=b)


def render(chart: Chart, rendering: Rendering = Rendering()) -> RGBImage:
    """Draw ``chart`` and return it as an RGB array of HEIGHT_PX x WIDTH_PX."""
    rc: dict[RcKeyType, object] = {"text.hinting": rendering.hinting, "path.snap": rendering.pixel_snapping}
    with mpl.rc_context(rc):
        fig = Figure(figsize=(WIDTH_PX / DPI, HEIGHT_PX / DPI), dpi=DPI)
        canvas = FigureCanvasAgg(fig)
        dx = rendering.subpixel_offset / WIDTH_PX
        dy = rendering.subpixel_offset / HEIGHT_PX
        ax = fig.add_axes((0.1 + dx, 0.12 - dy, 0.85, 0.78))

        x = np.arange(len(chart.labels))
        if chart.kind == "bars":
            ax.bar(x - 0.2, chart.series_a, width=0.4, label="Series A", color="tab:blue")
            ax.bar(x + 0.2, chart.series_b, width=0.4, label="Series B", color=chart.color_b)
        else:
            shown = [i for i in range(len(x)) if i != chart.hidden_marker]
            ax.plot(x, chart.series_a, marker="o", markevery=shown, label="Series A", color="tab:blue")
            ax.plot(x, chart.series_b, marker="s", label="Series B", color=chart.color_b)

        ax.set_xticks(x, chart.labels)
        ax.set_ylim(0, 100)
        ax.set_title("Quarterly yield (%)")
        ax.legend(loc=chart.legend_loc)
        ax.yaxis.grid(True, linewidth=1, color="0.85")
        ax.set_axisbelow(True)
        ax.spines["left"].set_visible(chart.left_axis_line)
        if chart.hidden_grid_line is not None:
            ax.yaxis.get_gridlines()[chart.hidden_grid_line].set_visible(False)

        canvas.draw()
        if rendering.text_jitter:
            jitter_text(fig, rendering.text_jitter, rendering.jitter_seed)
            canvas.draw()
        image = np.asarray(canvas.buffer_rgba())[:, :, :3].astype(np.uint8)

    if rendering.shift_whole_image:
        shifted = np.full_like(image, 255)
        shifted[1:, 1:] = image[:-1, :-1]
        image = shifted
    return image


def jitter_text(fig: Figure, amount: float, seed: int) -> None:
    """Offset the texts of an already drawn ``fig`` (tick labels exist only after a first draw)."""
    rng = np.random.default_rng(seed)
    for text in fig.findobj(Text):
        if rng.random() < 0.5:
            continue
        dx, dy = rng.uniform(-amount, amount, 2)
        text.set_transform(text.get_transform() + Affine2D().translate(dx, dy))


NOISE: dict[str, Rendering] = {
    "font hinting off": Rendering(hinting="no_hinting"),
    "pixel snapping off": Rendering(pixel_snapping=False),
    "plot shifted 0.3 px": Rendering(subpixel_offset=0.3),
    "whole image shifted 1 px": Rendering(shift_whole_image=True),
    "text jitter 0.2 px": Rendering(text_jitter=0.2),
    "text jitter 0.5 px": Rendering(text_jitter=0.5),
}


def _bump_value(chart: Chart) -> Chart:
    """One value of series A up by 2 points out of 100 (about 6 px)."""
    a = list(chart.series_a)
    a[2] += 2
    return replace(chart, series_a=tuple(a))


def _hide_marker(chart: Chart) -> Chart:
    """Hide the series A marker where the two series are furthest apart, so nothing covers it."""
    gaps = [abs(a - b) for a, b in zip(chart.series_a, chart.series_b, strict=True)]
    return replace(chart, hidden_marker=gaps.index(max(gaps)))


def _rename_label(chart: Chart) -> Chart:
    labels = list(chart.labels)
    labels[3] = "Q8"
    return replace(chart, labels=tuple(labels))


REGRESSIONS: dict[str, Callable[[Chart], Chart]] = {
    "value +2%": _bump_value,
    "tick label changed": _rename_label,
    "legend moved": lambda c: replace(c, legend_loc="upper right"),
    "series colour changed": lambda c: replace(c, color_b="tab:red"),
    "missing marker": _hide_marker,
    "missing grid line": lambda c: replace(c, hidden_grid_line=3),
    "missing axis line": lambda c: replace(c, left_axis_line=False),
}
"""Real changes. "missing marker" only applies to line charts."""


def applies(regression: str, kind: Kind) -> bool:
    return not (regression == "missing marker" and kind != "lines")
