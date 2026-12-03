"""Benchmark: clusterdiff vs pixelmatch (Playwright's comparator) on generated charts.

Run with ``uv run python -m benchmark``. Results are printed and written to
``benchmark/results.md``.

For every base chart, each noise variant must match and each regression must fail.
pixelmatch runs with Playwright's ``toHaveScreenshot`` defaults (``threshold=0.2``,
anti-aliasing detection on) and fails when more pixels differ than the ``maxDiffPixels``
budget. Its count is computed once per pair and checked against several budgets.
"""

from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass
from pathlib import Path
from typing import Literal

from PIL import Image
from pixelmatch.contrib.PIL import pixelmatch

from benchmark.charts import NOISE, REGRESSIONS, Kind, applies, base_chart, render
from clusterdiff.compare import Options, compare

type Category = Literal["noise", "regression"]

SEEDS = range(10)
KINDS: tuple[Kind, ...] = ("bars", "lines")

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
}
PIXEL_BUDGETS = (0, 100, 500, 2000)
"""maxDiffPixels values tried for pixelmatch. Playwright's default is 0."""


@dataclass(frozen=True, slots=True)
class Pair:
    kind: Kind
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
    return pairs


def evaluate(pair: Pair) -> Outcome:
    chart = base_chart(pair.kind, pair.seed)
    reference = render(chart)
    if pair.category == "noise":
        current = render(chart, NOISE[pair.variant])
    else:
        current = render(REGRESSIONS[pair.variant](chart))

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


def report(outcomes: list[Outcome]) -> str:
    methods = method_names()
    noise = [o for o in outcomes if o.pair.category == "noise"]
    regressions = [o for o in outcomes if o.pair.category == "regression"]

    lines = [
        "# Benchmark results",
        "",
        f"{len({(o.pair.kind, o.pair.seed) for o in outcomes})} generated charts "
        f"({', '.join(KINDS)}), {len(noise)} noise pairs, {len(regressions)} regression pairs.",
        "",
        "## Summary",
        "",
        "A method is only usable if it catches every regression; noise tolerance comes second.",
        "",
        "| Method | Regressions caught (must be all) | Noise passed |",
        "|---|---|---|",
    ]
    for m in methods:
        ok_regr = sum(is_correct(o, m) for o in regressions)
        ok_noise = sum(is_correct(o, m) for o in noise)
        verdict = "**all**" if ok_regr == len(regressions) else f"{ok_regr}/{len(regressions)}"
        lines.append(f"| {m} | {verdict} | {ok_noise}/{len(noise)} |")

    lines += ["", "## Correct answers per variant", ""]
    lines.append("| Variant | " + " | ".join(methods) + " |")
    lines.append("|---|" + "---|" * len(methods))
    for category, names in (("regression", list(REGRESSIONS)), ("noise", list(NOISE))):
        for name in names:
            group = [o for o in outcomes if o.pair.category == category and o.pair.variant == name]
            cells = [f"{sum(is_correct(o, m) for o in group)}/{len(group)}" for m in methods]
            lines.append(f"| {category}: {name} | " + " | ".join(cells) + " |")
    return "\n".join(lines) + "\n"


def main() -> None:
    pairs = all_pairs()
    with ProcessPoolExecutor() as pool:
        outcomes = list(pool.map(evaluate, pairs, chunksize=4))
    text = report(outcomes)
    print(text)
    (Path(__file__).parent / "results.md").write_text(text)

