"""Generated wafer maps for the benchmark: the original use case of the cluster rule.

A wafer map draws every die of a wafer as a small rectangle, coloured either by its **bin**
(a few distinct colours: pass, and one colour per failure class) or by a **parameter** value on
a gradient colour scale. Dies are drawn with thin borders, so anti-aliasing lives on the edges.

* Noise variants reuse the chart renderings (hinting, pixel snapping, sub-pixel and 1 px shifts).
* Regressions change one die: a different bin, or a parameter value moved along the gradient."""

from collections.abc import Callable
from dataclasses import dataclass, replace
from typing import Literal

import matplotlib as mpl
import numpy as np
from matplotlib.backends.backend_agg import FigureCanvasAgg
from matplotlib.collections import PatchCollection
from matplotlib.colors import ListedColormap, Normalize
from matplotlib.figure import Figure
from matplotlib.patches import Patch, Rectangle
from matplotlib.typing import RcKeyType

from benchmark.charts import DPI, HEIGHT_PX, WIDTH_PX, Rendering, jitter_text
from clusterdiff.compare import RGBImage

type WaferKind = Literal["wafer bins", "wafer bins, small dies", "wafer gradient"]

BIN_COLOURS = ("#2ca02c", "#d62728", "#1f77b4", "#ff7f0e", "#9467bd", "#8c564b")
"""Bin 1 (pass) is green, bins 2-6 are failure classes."""

GRADIENT = "viridis"

DIES_ACROSS: dict[WaferKind, int] = {"wafer bins": 24, "wafer bins, small dies": 90, "wafer gradient": 24}
"""Dies across the wafer diameter. The wafer is about 340 px wide: 24 dies give about 14 px per
die, 90 give about 4 px."""


@dataclass(frozen=True, slots=True)
class Wafer:
    """What a wafer map shows: one value per die. Regressions change one die."""

    kind: WaferKind
    dies: tuple[tuple[int, int], ...]
    """(column, row) of every die on the wafer."""

    values: tuple[float, ...]
    """Bin number (1-6) for bin maps, parameter value in [0, 1] for gradient maps."""

    @property
    def is_bins(self) -> bool:
        return self.kind != "wafer gradient"


def base_wafer(kind: WaferKind, seed: int) -> Wafer:
    rng = np.random.default_rng(seed)
    n = DIES_ACROSS[kind]
    centre = (n - 1) / 2
    dies = tuple((c, r) for r in range(n) for c in range(n) if np.hypot(c - centre, r - centre) <= n / 2 - 0.5)
    radius = np.array([np.hypot(c - centre, r - centre) / (n / 2) for c, r in dies])
    if kind == "wafer gradient":
        # A radial trend plus die-to-die variation, as a measured parameter often looks.
        raw = 0.3 + 0.5 * radius**2 + rng.normal(0, 0.06, len(dies))
        values = tuple(float(v) for v in np.clip(raw, 0, 1).round(3))
    else:
        # Mostly passing dies, failures more frequent near the edge.
        fail = rng.random(len(dies)) < 0.05 + 0.25 * radius**3
        classes = rng.integers(2, len(BIN_COLOURS) + 1, len(dies))
        values = tuple(float(b) if f else 1.0 for f, b in zip(fail, classes, strict=True))
    return Wafer(kind=kind, dies=dies, values=values)


PLAIN = Rendering()
"""The reference rendering, with no noise."""


def render_wafer(wafer: Wafer, rendering: Rendering = PLAIN) -> RGBImage:
    """Draw ``wafer`` and return it as an RGB array of HEIGHT_PX x WIDTH_PX."""

    rc: dict[RcKeyType, object] = {"text.hinting": rendering.hinting, "path.snap": rendering.pixel_snapping}
    n = DIES_ACROSS[wafer.kind]
    with mpl.rc_context(rc):
        fig = Figure(figsize=(WIDTH_PX / DPI, HEIGHT_PX / DPI), dpi=DPI)
        canvas = FigureCanvasAgg(fig)
        dx = rendering.subpixel_offset / WIDTH_PX
        dy = rendering.subpixel_offset / HEIGHT_PX
        ax = fig.add_axes((0.05 + dx, 0.05 - dy, 0.6, 0.85))
        ax.set_xlim(-0.5, n + 0.5)
        ax.set_ylim(-0.5, n + 0.5)
        ax.set_aspect("equal")
        ax.set_axis_off()

        boxes = [Rectangle((c, r), 1, 1) for c, r in wafer.dies]
        if wafer.is_bins:
            cmap = ListedColormap(BIN_COLOURS)
            norm = Normalize(0.5, len(BIN_COLOURS) + 0.5)
        else:
            cmap = mpl.colormaps[GRADIENT]
            norm = Normalize(0, 1)
        dies = PatchCollection(boxes, cmap=cmap, norm=norm, edgecolor="white", linewidth=0.5)
        dies.set_array(np.array(wafer.values))
        ax.add_collection(dies)

        if wafer.is_bins:
            handles = [Patch(color=colour, label=f"Bin {i}") for i, colour in enumerate(BIN_COLOURS, start=1)]
            fig.legend(handles=handles, loc="center right", bbox_to_anchor=(0.92, 0.5))
            ax.set_title("Bin map")
        else:
            fig.colorbar(dies, ax=ax, fraction=0.05, label="Threshold voltage (normalised)")
            ax.set_title("Parameter map")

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


def _middle_die(wafer: Wafer) -> int:
    """Index of the die closest to the wafer centre, so the change is never at the wafer edge."""

    centre = (DIES_ACROSS[wafer.kind] - 1) / 2
    distances = [abs(c - centre) + abs(r - centre) for c, r in wafer.dies]
    return distances.index(min(distances))


def _change_bin(wafer: Wafer) -> Wafer:
    i = _middle_die(wafer)
    values = list(wafer.values)
    values[i] = 3.0 if values[i] != 3.0 else 4.0
    return replace(wafer, values=tuple(values))


def _shift_value(step: float) -> Callable[[Wafer], Wafer]:
    def change(wafer: Wafer) -> Wafer:
        i = _middle_die(wafer)
        values = list(wafer.values)
        values[i] = values[i] + step if values[i] + step <= 1 else values[i] - step
        return replace(wafer, values=tuple(values))

    return change


WAFER_REGRESSIONS: dict[str, Callable[[Wafer], Wafer]] = {
    "die changed bin": _change_bin,
    "small die changed bin": _change_bin,
    "die value +3% of scale": _shift_value(0.03),
    "die value +5% of scale": _shift_value(0.05),
    "die value +10% of scale": _shift_value(0.10),
}

_APPLIES: dict[str, WaferKind] = {
    "die changed bin": "wafer bins",
    "small die changed bin": "wafer bins, small dies",
    "die value +3% of scale": "wafer gradient",
    "die value +5% of scale": "wafer gradient",
    "die value +10% of scale": "wafer gradient",
}


def wafer_applies(regression: str, kind: WaferKind) -> bool:
    return _APPLIES[regression] == kind
