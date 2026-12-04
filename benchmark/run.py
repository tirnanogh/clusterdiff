"""Benchmark: clusterdiff vs pixelmatch (Playwright's comparator) on generated charts and wafer maps.

Run with ``uv run python -m benchmark``. Results are printed and written to
``benchmark/results.md``.

For every base chart, each noise variant must match and each regression must fail.
pixelmatch runs with Playwright's ``toHaveScreenshot`` defaults (``threshold=0.2``,
anti-aliasing detection on) and fails when more pixels differ than the ``maxDiffPixels``
budget. Its count is computed once per pair and checked against several budgets.
"""

from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass, replace
from pathlib import Path
from typing import Literal

from PIL import Image
from pixelmatch.contrib.PIL import pixelmatch

from benchmark.categories import ALL_GROUPS, GROUP, Group, verdict
from benchmark.charts import NOISE, REGRESSIONS, Kind, applies, base_chart, render
from benchmark.wafers import WAFER_REGRESSIONS, WaferKind, base_wafer, render_wafer, wafer_applies
from clusterdiff.compare import Options, RGBImage, compare

type Category = Literal["noise", "regression"]

SEEDS = range(10)
KINDS: tuple[Kind, ...] = ("bars", "lines")
WAFER_KINDS: tuple[WaferKind, ...] = ("wafer bins", "wafer bins, small dies", "wafer gradient")

CLUSTERDIFF_SETTINGS: dict[str, Options] = {
    "clusterdiff default (square 4, strip 1)": Options(),
    "clusterdiff strip 2": Options(strip_width=2),
    "clusterdiff strip 3": Options(strip_width=3),
    "clusterdiff strip 1, shift 1": Options(strip_width=1, shift_tolerance=1),
    "clusterdiff strip 2, shift 1": Options(strip_width=2, shift_tolerance=1),
    "clusterdiff strip 3, shift 1": Options(strip_width=3, shift_tolerance=1),
    "clusterdiff group 20 px, shift 1": Options(cluster_rule="connected", min_group_pixels=20, shift_tolerance=1),
    "clusterdiff group 40 px, shift 1": Options(cluster_rule="connected", min_group_pixels=40, shift_tolerance=1),
    "clusterdiff group 20 px, 4 neighbours, shift 1": Options(
        cluster_rule="connected", min_group_pixels=20, group_diagonals=False, shift_tolerance=1
    ),
    "clusterdiff strip 4, shift 1": Options(strip_width=4, shift_tolerance=1),
    "clusterdiff square 2, shift 1": Options(square=2, shift_tolerance=1),
    "clusterdiff colour 10, shift 1": Options(color_tolerance=10, shift_tolerance=1),
    "clusterdiff text noise": Options(text_noise=True),
    "clusterdiff text noise, shift 1": Options(text_noise=True, shift_tolerance=1),
    "clusterdiff text noise, strip 4, shift 1": Options(text_noise=True, strip_width=4, shift_tolerance=1),
}
PIXEL_BUDGETS = (0, 100, 500, 2000)
"""maxDiffPixels values tried for pixelmatch. Playwright's default is 0."""


@dataclass(frozen=True, slots=True)
class Pair:
    kind: Kind | WaferKind
    seed: int
    category: Category
    variant: str


@dataclass(frozen=True, slots=True)
class Outcome:
    pair: Pair
    clusterdiff_matches: dict[str, bool]
    pixelmatch_count: int


def all_pairs() -> list[Pair]:
    pairs: list[Pair] = []
    for kind in KINDS:
        for seed in SEEDS:
            pairs += [Pair(kind, seed, "noise", name) for name in NOISE]
            pairs += [Pair(kind, seed, "regression", name) for name in REGRESSIONS if applies(name, kind)]
    for kind in WAFER_KINDS:
        for seed in SEEDS:
            pairs += [Pair(kind, seed, "noise", name) for name in NOISE]
            pairs += [Pair(kind, seed, "regression", name) for name in WAFER_REGRESSIONS if wafer_applies(name, kind)]
    return pairs


def images(pair: Pair) -> tuple[RGBImage, RGBImage]:
    """The reference image and the current image of ``pair``."""
    noise = replace(NOISE[pair.variant], jitter_seed=pair.seed) if pair.category == "noise" else None
    match pair.kind:
        case "bars" | "lines":
            chart = base_chart(pair.kind, pair.seed)
            if noise is not None:
                return render(chart), render(chart, noise)
            return render(chart), render(REGRESSIONS[pair.variant](chart))
        case _:
            wafer = base_wafer(pair.kind, pair.seed)
            if noise is not None:
                return render_wafer(wafer), render_wafer(wafer, noise)
            return render_wafer(wafer), render_wafer(WAFER_REGRESSIONS[pair.variant](wafer))


def evaluate(pair: Pair) -> Outcome:
    reference, current = images(pair)
    matches = {name: compare(reference, current, opts).matches for name, opts in CLUSTERDIFF_SETTINGS.items()}
    count = pixelmatch(Image.fromarray(reference), Image.fromarray(current), threshold=0.2)
    return Outcome(pair, matches, count)


def method_names() -> list[str]:
    return [*CLUSTERDIFF_SETTINGS, *(f"pixelmatch maxDiffPixels={b}" for b in PIXEL_BUDGETS)]


def passes(outcome: Outcome, method: str) -> bool:
    """Whether ``method`` says the two images match."""
    if method in outcome.clusterdiff_matches:
        return outcome.clusterdiff_matches[method]
    budget = int(method.rsplit("=", 1)[1])
    return outcome.pixelmatch_count <= budget


def is_correct(outcome: Outcome, method: str) -> bool:
    return passes(outcome, method) == (outcome.pair.category == "noise")


def group_counts(outcomes: list[Outcome], method: str) -> tuple[dict[Group, int], dict[Group, int]]:
    """Correct answers and totals per group, for one method."""
    correct: dict[Group, int] = {g: 0 for g in ALL_GROUPS}
    total: dict[Group, int] = {g: 0 for g in ALL_GROUPS}
    for o in outcomes:
        group = GROUP[o.pair.variant]
        total[group] += 1
        correct[group] += is_correct(o, method)
    return correct, total


def report(outcomes: list[Outcome]) -> str:
    methods = method_names()
    groups = ALL_GROUPS
    n_noise = sum(o.pair.category == "noise" for o in outcomes)

    lines = [
        "# Benchmark results",
        "",
        f"{len({(o.pair.kind, o.pair.seed) for o in outcomes})} generated images "
        f"({', '.join((*KINDS, *WAFER_KINDS))}), {n_noise} noise pairs, {len(outcomes) - n_noise} regression pairs.",
        "",
        "## Summary",
        "",
        "Regressions (caught, want all): **core** and a removed **thin line** must always be caught, and "
        "a **text change** too, except by a setting that tolerates text noise. "
        "A **small die** or a **gradient step** on a wafer map depends on the image type: it shows which `square` or `color_tolerance` that type needs, "
        "and is left out of the verdict. Noise (passed): **anti-aliasing** matters most, "
        "**text** only for text-tolerant settings, a **whole-image shift** is a bonus.",
        "",
        "| Method | Usable | " + " | ".join(groups) + " |",
        "|---|---|" + "---|" * len(groups),
    ]
    for m in methods:
        correct, total = group_counts(outcomes, m)
        cells = [f"{correct[g]}/{total[g]}" for g in groups]
        lines.append(f"| {m} | {verdict(correct, total)} | " + " | ".join(cells) + " |")

    lines += ["", "## Correct answers per variant", ""]
    lines.append("| Variant | Group | " + " | ".join(methods) + " |")
    lines.append("|---|---|" + "---|" * len(methods))
    for category, names in (("regression", [*REGRESSIONS, *WAFER_REGRESSIONS]), ("noise", list(NOISE))):
        for name in names:
            group = [o for o in outcomes if o.pair.category == category and o.pair.variant == name]
            cells = [f"{sum(is_correct(o, m) for o in group)}/{len(group)}" for m in methods]
            lines.append(f"| {category}: {name} | {GROUP[name]} | " + " | ".join(cells) + " |")
    return "\n".join(lines) + "\n"


def main() -> None:
    pairs = all_pairs()
    with ProcessPoolExecutor() as pool:
        outcomes = list(pool.map(evaluate, pairs, chunksize=4))
    text = report(outcomes)
    print(text)
    (Path(__file__).parent / "results.md").write_text(text)

