"""Does the answer depend on how much text the image has? Text jitter on 5 to 80 labels.

Run with ``uv run python -m benchmark.text_amount``. Results are printed and written to
``benchmark/text_amount.md``.

Each image is a grid of short labels ("Q3 2021"), drawn once, then drawn again with about half
of the labels moved by a fraction of a pixel, like text drawn client-side between two page loads.
Every pair is noise: a method gives the right answer when the images match.

A whole-image score (a pixel budget, RMS, SSIM) adds up the differences, so more text means a
higher score for the same jitter. The cluster rule judges each spot on its own."""

from collections.abc import Callable
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
from matplotlib.backends.backend_agg import FigureCanvasAgg
from matplotlib.figure import Figure

from benchmark.baselines import rms, ssim
from benchmark.charts import DPI, HEIGHT_PX, WIDTH_PX, jitter_text
from clusterdiff.compare import Options, RGBImage, diff_mask, matches

LABEL_COUNTS = (5, 10, 20, 40, 80)
JITTERS = (0.2, 0.5)
SEEDS = range(20)
COLUMNS = 8

type Check = Callable[[RGBImage, RGBImage], bool]

METHODS: dict[str, Check] = {
    "pixel budget 19": lambda a, b: int(diff_mask(a, b, 25).sum()) <= 19,
    "RMS 0.89": lambda a, b: rms(a, b) <= 0.89,
    "SSIM 0.99993": lambda a, b: ssim(a, b) >= 0.99993,
    "clusterdiff default": lambda a, b: matches(a, b),
    "clusterdiff strip 3": lambda a, b: matches(a, b, Options(strip_width=3)),
    "clusterdiff connected, 10 px, 4 neighbours": lambda a, b: matches(
        a, b, Options(cluster_rule="connected", min_group_pixels=10, group_diagonals=False)
    ),
    "clusterdiff connected, 40 px, 4 neighbours": lambda a, b: matches(
        a, b, Options(cluster_rule="connected", min_group_pixels=40, group_diagonals=False)
    ),
    "clusterdiff text_noise": lambda a, b: matches(a, b, Options(text_noise=True)),
}
"""The whole-image thresholds are the benchmark's loosest that still catch every change of the verdict."""


def draw(labels: int, seed: int, jitter: float) -> RGBImage:
    """A grid of ``labels`` short labels, then (if ``jitter``) about half of them moved."""

    rng = np.random.default_rng(seed)
    fig = Figure(figsize=(WIDTH_PX / DPI, HEIGHT_PX / DPI), dpi=DPI)
    canvas = FigureCanvasAgg(fig)
    for i in range(labels):
        x = 0.03 + (i % COLUMNS) * 0.12
        y = 0.94 - (i // COLUMNS) * 0.09
        fig.text(x, y, f"Q{rng.integers(1, 5)} {rng.integers(2015, 2026)}", fontsize=9)
    canvas.draw()
    if jitter:
        jitter_text(fig, jitter, seed)
        canvas.draw()
    return np.asarray(canvas.buffer_rgba())[:, :, :3].astype(np.uint8)


def evaluate(case: tuple[int, int, float]) -> tuple[int, float, int, dict[str, bool]]:
    labels, seed, jitter = case
    reference, current = draw(labels, seed, 0.0), draw(labels, seed, jitter)
    differing = int(diff_mask(reference, current, 25).sum())
    return labels, jitter, differing, {name: check(reference, current) for name, check in METHODS.items()}


def report(results: list[tuple[int, float, int, dict[str, bool]]]) -> str:
    lines = [
        "# Text jitter and the amount of text",
        "",
        f"Images of {', '.join(map(str, LABEL_COUNTS))} labels, about half of them moved by up to the "
        f"jitter. {len(SEEDS)} images per cell, all noise: each cell counts the images that matched.",
    ]
    for jitter in JITTERS:
        lines += [
            "",
            f"## Jitter {jitter} px",
            "",
            "| Labels | Pixels that differ (mean) | " + " | ".join(METHODS) + " |",
            "|---|---|" + "---|" * len(METHODS),
        ]
        for labels in LABEL_COUNTS:
            cell = [r for r in results if r[0] == labels and r[1] == jitter]
            mean = sum(r[2] for r in cell) / len(cell)
            counts = [str(sum(r[3][name] for r in cell)) for name in METHODS]
            lines.append(f"| {labels} | {mean:.0f} | " + " | ".join(counts) + " |")
    return "\n".join(lines) + "\n"


def main() -> None:
    cases = [(labels, seed, jitter) for labels in LABEL_COUNTS for seed in SEEDS for jitter in JITTERS]
    with ProcessPoolExecutor() as pool:
        results = list(pool.map(evaluate, cases, chunksize=4))
    text = report(results)
    print(text)
    (Path(__file__).parent / "text_amount.md").write_text(text)


if __name__ == "__main__":
    main()
