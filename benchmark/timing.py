"""Cost of each option: time per comparison on generated 640 x 400 charts.

Run with ``uv run python -m benchmark.timing`` on an otherwise idle machine. Results are printed
and written to ``benchmark/timing.md``. Each figure is the median of several runs, in
milliseconds, single-threaded.
"""

import statistics
import time
from collections.abc import Callable
from pathlib import Path

from benchmark.charts import HEIGHT_PX, NOISE, REGRESSIONS, WIDTH_PX, base_chart, render
from clusterdiff.compare import Options, RGBImage, compare, matches

REPEATS = 7

SETTINGS: dict[str, Options] = {
    "default (scan)": Options(),
    'method="vectorized"': Options(method="vectorized"),
    "strip_width=3": Options(strip_width=3),
    "text_noise=True": Options(text_noise=True),
    "shift_tolerance=1": Options(shift_tolerance=1),
    "shift_tolerance=2": Options(shift_tolerance=2),
    'cluster_rule="connected"': Options(cluster_rule="connected"),
    'cluster_rule="connected", shift_tolerance=1': Options(cluster_rule="connected", shift_tolerance=1),
}

FAST: dict[str, Options] = {
    "matches(), default": Options(),
    "matches(), shift_tolerance=1": Options(shift_tolerance=1),
    "matches(), text_noise=True, shift_tolerance=1": Options(text_noise=True, shift_tolerance=1),
}
"""The same comparisons with :func:`matches`, which stops at the first cluster found."""


def pairs() -> dict[str, tuple[RGBImage, RGBImage]]:
    chart = base_chart("bars", 0)
    reference = render(chart)
    return {
        "regression: value +2%": (reference, render(REGRESSIONS["value +2%"](chart))),
        "noise: font hinting off": (reference, render(chart, NOISE["font hinting off"])),
        "noise: pixel snapping off": (reference, render(chart, NOISE["pixel snapping off"])),
        "noise: whole image shifted 1 px": (reference, render(chart, NOISE["whole image shifted 1 px"])),
    }


def median_ms(
    reference: RGBImage, current: RGBImage, options: Options, run: Callable[[RGBImage, RGBImage, Options], object] = compare
) -> float:
    runs: list[float] = []
    for _ in range(REPEATS):
        start = time.perf_counter()
        run(reference, current, options)
        runs.append((time.perf_counter() - start) * 1000)
    return statistics.median(runs)


def main() -> None:
    images = pairs()
    columns = list(images)
    lines = [
        "# Cost per comparison",
        "",
        f"Median of {REPEATS} runs, in ms, one {WIDTH_PX} x {HEIGHT_PX} chart, single-threaded. "
        "The `matches()` rows stop at the first cluster: fast when the images fail, the same cost when they pass.",
        "",
        "| Option | " + " | ".join(f"{c} ({compare(*images[c]).diff_pixels} px differ)" for c in columns) + " |",
        "|---|" + "---|" * len(columns),
    ]
    for name, opts in SETTINGS.items():
        cells = [f"{median_ms(*images[c], opts):.0f}" for c in columns]
        lines.append(f"| {name} | " + " | ".join(cells) + " |")
    for name, opts in FAST.items():
        cells = [f"{median_ms(*images[c], opts, matches):.0f}" for c in columns]
        lines.append(f"| {name} | " + " | ".join(cells) + " |")
    text = "\n".join(lines) + "\n"
    print(text)
    (Path(__file__).parent / "timing.md").write_text(text)


if __name__ == "__main__":
    main()
