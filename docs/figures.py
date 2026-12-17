"""Figures for docs/options.md: what each option sees, where it works and where it fails.

Run with ``uv run python -m docs.figures``. Every figure is drawn here, from small synthetic
images or from crops of the benchmark's generated charts, and written to ``docs/figures/``.

Each figure shows the reference, the current image, then what clusterdiff sees with one or more
settings, drawn by the library's :func:`clusterdiff.highlight.highlight`."""

from dataclasses import replace
from pathlib import Path
from typing import Literal

import numpy as np
from matplotlib.backends.backend_agg import FigureCanvasAgg
from matplotlib.figure import Figure
from matplotlib.patches import Patch
from numpy.typing import NDArray

from benchmark.charts import NOISE, REGRESSIONS, base_chart, render
from benchmark.wafers import WAFER_REGRESSIONS, base_wafer, render_wafer
from clusterdiff.compare import Options, RGBImage, compare, diff_mask
from clusterdiff.highlight import AMBER, RED, highlight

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
    The comparison always runs on the whole images. ``box`` only crops what is shown, so a
    long line keeps its full length even when the figure shows a piece of it."""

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
    """A line moved by 1 px is forgiven, a 4 turned into an 8 is not."""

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


HERO_OPTIONS = Options(cluster_rule="connected", min_group_pixels=40, group_diagonals=False, shift_tolerance=1)
"""The setting the README's opening cites: connected 40 px, 4 neighbours, shift 1."""


def hero() -> None:
    """The README's first figure: a whole chart with text jitter and one bar 2% taller.

    It shows both halves of the claim in one image: the jittered text is tolerated, the bar
    is caught. The jitter is the benchmark's own 0.2 px variant, no seed picked."""

    chart = base_chart("bars", 0)
    reference = render(chart)
    current = render(REGRESSIONS["value +2%"](chart), NOISE["text jitter 0.2 px"])
    image, matches = seen(reference, current, HERO_OPTIONS)
    assert not matches, "the taller bar must fail the comparison"

    fig = Figure(figsize=(8, 5.6), dpi=100)
    canvas = FigureCanvasAgg(fig)
    ax = fig.add_axes((0.02, 0.1, 0.96, 0.84))
    ax.imshow(image, interpolation="nearest")
    ax.set_xticks([])
    ax.set_yticks([])
    for spine in ax.spines.values():
        spine.set_edgecolor("#bbbbbb")
    ax.set_title("Text redrawn 0.2 px away and one bar 2% taller, as the connected rule sees them", fontsize=11, color=TEXT)

    # Legend colours are the ones highlight() paints, written as hex for matplotlib
    handles = [
        Patch(color="#{:02x}{:02x}{:02x}".format(*RED), label="real change, the test fails"),
        Patch(color="#{:02x}{:02x}{:02x}".format(*AMBER), label="text jitter, tolerated"),
        Patch(color="#e2e2e2", label="unchanged"),
    ]
    fig.legend(handles=handles, loc="lower center", ncol=3, frameon=False, fontsize=10)
    OUT.mkdir(exist_ok=True)
    canvas.print_png(OUT / "hero.png")


RESULTS = Path(__file__).parent.parent / "benchmark" / "results.md"

COMPARED: dict[str, str] = {
    "pixelmatch maxDiffPixels=0": "pixelmatch, Playwright defaults",
    "pixel budget 19": "Pixel budget, 19 px",
    "RMS 0.89": "RMS 0.89",
    "SSIM 0.99993": "SSIM 0.99993",
    "RMS 2 (pytest-mpl default)": "RMS 2 (pytest-mpl default)",
    "clusterdiff default (square 4, strip 1)": "clusterdiff default",
    "clusterdiff group 10 px, 4 neighbours": "clusterdiff connected, 10 px",
    "clusterdiff group 40 px, 4 neighbours, shift 1": "clusterdiff connected, 40 px",
    "clusterdiff text noise, shift 1": "clusterdiff text_noise, shift 1 (trade-off)",
    "clusterdiff strip 4, shift 1": "clusterdiff strip 4 (trade-off)",
}
"""Benchmark rows shown in the README comparison, and their labels."""

CLUSTERDIFF_BLUE = "#257de0"
OTHER_ORANGE = "#f47230"
TEXT = "#222222"
MUTED = "#6b6b6b"


def benchmark_summary() -> dict[str, dict[str, int]]:
    """Correct answers per group, for every method of the benchmark's summary table."""

    lines = RESULTS.read_text().splitlines()
    header = next(line for line in lines if line.startswith("| Method | Usable |"))
    groups = [cell.strip() for cell in header.strip("|").split("|")][2:]
    summary: dict[str, dict[str, int]] = {}
    for line in lines[lines.index(header) + 2 :]:
        if not line.startswith("|"):
            break
        cells = [cell.strip() for cell in line.strip("|").split("|")]
        summary[cells[0]] = {g: int(c.split("/")[0]) for g, c in zip(groups, cells[2:], strict=True)}
    return summary


def benchmark_variants() -> dict[str, dict[str, int]]:
    """Correct answers per noise variant, for every method of the benchmark's per-variant table."""

    lines = RESULTS.read_text().splitlines()
    header = next(line for line in lines if line.startswith("| Variant | Group |"))
    methods = [cell.strip() for cell in header.strip("|").split("|")][2:]
    variants: dict[str, dict[str, int]] = {}
    for line in lines[lines.index(header) + 2 :]:
        if not line.startswith("| noise: "):
            continue
        cells = [cell.strip() for cell in line.strip("|").split("|")]
        variants[cells[0].removeprefix("noise: ")] = {
            m: int(c.split("/")[0]) for m, c in zip(methods, cells[2:], strict=True)
        }
    return variants


COMPARISON_PANELS: tuple[tuple[str, str | None, int], ...] = (
    ("Real changes caught (of 200)", None, 200),
    ("Slight text jitter, 0.2 px (of 50)", "text jitter 0.2 px", 50),
    ("Heavier text jitter, 0.5 px (of 50)", "text jitter 0.5 px", 50),
    ("Edges, pixel snapping off (of 50)", "pixel snapping off", 50),
)
"""Panel title, noise variant shown (None: real changes caught) and the total."""


def comparison() -> None:
    """Changes caught, then noise tolerated per kind, per method, read from benchmark/results.md."""

    summary = benchmark_summary()
    variants = benchmark_variants()
    names = list(COMPARED)
    colours = [CLUSTERDIFF_BLUE if n.startswith("clusterdiff") else OTHER_ORANGE for n in names]

    fig = Figure(figsize=(13, 4.4), dpi=100)
    canvas = FigureCanvasAgg(fig)
    rows = list(range(len(names)))[::-1]
    for i, (title, variant, total) in enumerate(COMPARISON_PANELS):
        if variant is None:
            values = [sum(summary[n][g] for g in ("core", "thin line", "marker", "text change")) for n in names]
        else:
            values = [variants[variant][n] for n in names]
        ax = fig.add_subplot(1, len(COMPARISON_PANELS), i + 1)
        ax.barh(rows, values, height=0.6, color=colours)
        for row, value in zip(rows, values, strict=True):
            ax.text(value + total * 0.02, row, str(value), va="center", fontsize=9, color=TEXT)
        ax.set_xlim(0, total * 1.18)
        ax.set_yticks(rows)
        ax.set_yticklabels([COMPARED[n] for n in names] if i == 0 else [], fontsize=9, color=TEXT)
        ax.set_title(title, fontsize=10, color=TEXT, loc="left")
        ax.tick_params(axis="x", colors=MUTED, labelsize=8)
        ax.tick_params(axis="y", length=0)
        ax.grid(axis="x", color="#e6e6e6", linewidth=0.8)
        ax.set_axisbelow(True)
        for side in ("top", "right", "left"):
            ax.spines[side].set_visible(False)
        ax.spines["bottom"].set_color("#cccccc")
    handles = [Patch(color=CLUSTERDIFF_BLUE, label="clusterdiff"), Patch(color=OTHER_ORANGE, label="other methods")]
    fig.legend(handles=handles, loc="lower center", ncol=2, frameon=False, fontsize=9)
    fig.tight_layout(rect=(0, 0.06, 1, 1))
    OUT.mkdir(exist_ok=True)
    canvas.print_png(OUT / "comparison.png")


TEXT_AMOUNT = Path(__file__).parent.parent / "benchmark" / "text_amount.md"

TEXT_AMOUNT_SERIES: tuple[tuple[str, tuple[str, ...], str, str], ...] = (
    ("pixel budget, RMS or SSIM (best of the three)", ("pixel budget 19", "RMS 0.89", "SSIM 0.99993"), OTHER_ORANGE, "o"),
    ("clusterdiff default", ("clusterdiff default",), CLUSTERDIFF_BLUE, "s"),
    ("clusterdiff strip 3", ("clusterdiff strip 3",), "#00b894", "^"),
    ("clusterdiff connected, 40 px", ("clusterdiff connected, 40 px, 4 neighbours",), "#f2a600", "D"),
    ("clusterdiff text_noise", ("clusterdiff text_noise",), "#ee7fac", "v"),
)
"""Label, benchmark columns (the best of them is shown), colour and marker of each line."""


def text_amount_tables() -> dict[str, dict[int, dict[str, int]]]:
    """Per jitter section of benchmark/text_amount.md: labels -> method -> images that matched."""

    tables: dict[str, dict[int, dict[str, int]]] = {}
    section = ""
    header: list[str] = []
    for line in TEXT_AMOUNT.read_text().splitlines():
        if line.startswith("## "):
            section = line[3:]
            tables[section] = {}
        elif line.startswith("| Labels |"):
            header = [cell.strip() for cell in line.strip("|").split("|")]
        elif line.startswith("| ") and section and not line.startswith("|---"):
            cells = [cell.strip() for cell in line.strip("|").split("|")]
            tables[section][int(cells[0])] = {h: int(c) for h, c in zip(header[2:], cells[2:], strict=True)}
    return tables


def text_amount() -> None:
    """Images that matched, out of 20, as the amount of jittered text grows."""

    tables = text_amount_tables()
    fig = Figure(figsize=(10, 3.9), dpi=100)
    canvas = FigureCanvasAgg(fig)
    for i, (section, table) in enumerate(tables.items()):
        ax = fig.add_subplot(1, len(tables), i + 1)
        labels = sorted(table)
        for name, columns, colour, marker in TEXT_AMOUNT_SERIES:
            values = [max(table[n][c] for c in columns) for n in labels]
            ax.plot(labels, values, color=colour, marker=marker, markersize=6, linewidth=2, label=name)
        ax.set_xscale("log", base=2)
        ax.set_xticks(labels)
        ax.set_xticklabels([str(n) for n in labels])
        ax.set_ylim(-1, 21)
        ax.set_yticks([0, 5, 10, 15, 20])
        ax.set_xlabel("Labels in the image", fontsize=9, color=MUTED)
        if i == 0:
            ax.set_ylabel("Images that matched (of 20)", fontsize=9, color=MUTED)
        ax.set_title(section, fontsize=10, color=TEXT, loc="left")
        ax.tick_params(colors=MUTED, labelsize=8)
        ax.grid(axis="y", color="#e6e6e6", linewidth=0.8)
        ax.set_axisbelow(True)
        for side in ("top", "right"):
            ax.spines[side].set_visible(False)
        for side in ("left", "bottom"):
            ax.spines[side].set_color("#cccccc")
    handles, names = fig.axes[0].get_legend_handles_labels()
    fig.legend(handles, names, loc="lower center", ncol=3, frameon=False, fontsize=9)
    fig.tight_layout(rect=(0, 0.13, 1, 1))
    OUT.mkdir(exist_ok=True)
    canvas.print_png(OUT / "text_amount.png")


def main() -> None:
    text_amount()
    comparison()
    hero()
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
