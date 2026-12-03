"""Option sweep: which settings pass the most noise while missing the fewest regressions.

Run with ``uv run python -m benchmark.sweep``. Results are printed and written to
``benchmark/sweep.md``. Uses the same generated pairs as the benchmark.
"""

import itertools
from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass
from pathlib import Path

from benchmark.charts import NOISE, REGRESSIONS, base_chart, render
from benchmark.run import Pair, all_pairs
from clusterdiff.compare import Options, compare


def settings() -> dict[str, Options]:
    found: dict[str, Options] = {}
    for strip, length, square, shift, tol in itertools.product((1, 2, 3, 4), (8, 12), (4, 6), (0, 1, 2), (25, 50)):
        name = f"windows: strip {strip}x{length}, square {square}, shift {shift}, colour {tol}"
        found[name] = Options(
            strip_width=strip, strip_length=length, square=square, shift_tolerance=shift, color_tolerance=tol
        )
    for size, diagonals, shift, tol in itertools.product((10, 20, 40, 80), (True, False), (0, 1, 2), (25, 50)):
        name = f"connected: {size} px, {8 if diagonals else 4} neighbours, shift {shift}, colour {tol}"
        found[name] = Options(
            cluster_rule="connected",
            min_group_pixels=size,
            group_diagonals=diagonals,
            shift_tolerance=shift,
            color_tolerance=tol,
        )
    return found


SETTINGS = settings()


@dataclass(frozen=True, slots=True)
class Score:
    name: str
    regressions_caught: int
    noise_passed: int
    noise_passed_per_variant: dict[str, int]
    missed_variants: dict[str, int]


def evaluate(pair: Pair) -> tuple[Pair, dict[str, bool]]:
    """For one pair, whether each setting says the images match."""
    chart = base_chart(pair.kind, pair.seed)
    reference = render(chart)
    if pair.category == "noise":
        current = render(chart, NOISE[pair.variant])
    else:
        current = render(REGRESSIONS[pair.variant](chart))
    return pair, {name: compare(reference, current, opts).matches for name, opts in SETTINGS.items()}


def score(results: list[tuple[Pair, dict[str, bool]]]) -> list[Score]:
    scores: list[Score] = []
    for name in SETTINGS:
        noise = [(p, m[name]) for p, m in results if p.category == "noise"]
        regressions = [(p, m[name]) for p, m in results if p.category == "regression"]
        per_variant = {v: sum(matches for p, matches in noise if p.variant == v) for v in NOISE}
        missed: dict[str, int] = {}
        for p, matches in regressions:
            if matches:
                missed[p.variant] = missed.get(p.variant, 0) + 1
        scores.append(
            Score(
                name=name,
                regressions_caught=sum(not matches for _, matches in regressions),
                noise_passed=sum(matches for _, matches in noise),
                noise_passed_per_variant=per_variant,
                missed_variants=missed,
            )
        )
    return scores


def report(scores: list[Score], n_regressions: int, n_noise: int) -> str:
    # Best trade-offs: no other setting catches as many regressions AND passes more noise.
    frontier = [
        s
        for s in scores
        if not any(
            o.regressions_caught >= s.regressions_caught
            and o.noise_passed >= s.noise_passed
            and (o.regressions_caught, o.noise_passed) != (s.regressions_caught, s.noise_passed)
            for o in scores
        )
    ]
    frontier.sort(key=lambda s: (-s.regressions_caught, -s.noise_passed, s.name))
    variants = list(NOISE)
    lines = [
        "# Option sweep",
        "",
        f"{len(scores)} settings on {n_regressions} regression pairs and {n_noise} noise pairs.",
        "",
        "## Best trade-offs",
        "",
        "For each number of missed regressions, the settings that pass the most noise "
        "(no other setting does better on both counts).",
        "",
        "| Regressions caught | Noise passed | " + " | ".join(variants) + " | Missed | Setting |",
        "|---|---|" + "---|" * len(variants) + "---|---|",
    ]
    for s in frontier:
        per = " | ".join(str(s.noise_passed_per_variant[v]) for v in variants)
        missed = ", ".join(f"{v} {n}" for v, n in sorted(s.missed_variants.items())) or "none"
        lines.append(
            f"| {s.regressions_caught}/{n_regressions} | {s.noise_passed}/{n_noise} | {per} | {missed} | {s.name} |"
        )

    all_caught = sorted(
        (s for s in scores if s.regressions_caught == n_regressions), key=lambda s: (-s.noise_passed, s.name)
    )
    lines += [
        "",
        "## Settings that catch every regression",
        "",
        "| Noise passed | " + " | ".join(variants) + " | Setting |",
        "|---|" + "---|" * len(variants) + "---|",
    ]
    for s in all_caught:
        per = " | ".join(str(s.noise_passed_per_variant[v]) for v in variants)
        lines.append(f"| {s.noise_passed}/{n_noise} | {per} | {s.name} |")
    return "\n".join(lines) + "\n"


def main() -> None:
    pairs = all_pairs()
    with ProcessPoolExecutor() as pool:
        results = list(pool.map(evaluate, pairs, chunksize=2))
    n_regressions = sum(p.category == "regression" for p in pairs)
    text = report(score(results), n_regressions, len(pairs) - n_regressions)
    print(text)
    (Path(__file__).parent / "sweep.md").write_text(text)


if __name__ == "__main__":
    main()
