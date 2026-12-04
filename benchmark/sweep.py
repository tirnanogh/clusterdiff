"""Option sweep: which settings pass the most noise while missing the fewest regressions.

Run with ``uv run python -m benchmark.sweep``. Results are printed and written to
``benchmark/sweep.md``. Uses the same generated pairs as the benchmark.
"""

import itertools
from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass
from pathlib import Path

from benchmark.categories import ALL_GROUPS, GROUP, NOISE_GROUPS, Group, verdict
from benchmark.run import Pair, all_pairs, images
from clusterdiff.compare import Options, compare


def settings() -> dict[str, Options]:
    found: dict[str, Options] = {}
    texts = (False, True)
    for strip, length, square, shift, text in itertools.product((1, 2, 3, 4), (8, 12), (4, 6), (0, 1), texts):
        name = f"windows: strip {strip}x{length}, square {square}, shift {shift}, text noise {'on' if text else 'off'}"
        found[name] = Options(
            strip_width=strip, strip_length=length, square=square, shift_tolerance=shift, text_noise=text
        )
    for size, diagonals, shift, text in itertools.product((10, 20, 40, 80), (True, False), (0, 1), texts):
        name = f"connected: {size} px, {8 if diagonals else 4} neighbours, shift {shift}, text noise {'on' if text else 'off'}"
        found[name] = Options(
            cluster_rule="connected",
            min_group_pixels=size,
            group_diagonals=diagonals,
            shift_tolerance=shift,
            text_noise=text,
        )
    return found


SETTINGS = settings()
GROUPS: tuple[Group, ...] = ALL_GROUPS


@dataclass(frozen=True, slots=True)
class Score:
    name: str
    correct: dict[Group, int]
    total: dict[Group, int]

    @property
    def verdict(self) -> str:
        return verdict(self.correct, self.total)


def evaluate(pair: Pair) -> tuple[Pair, dict[str, bool]]:
    """For one pair, whether each setting says the images match."""
    reference, current = images(pair)
    return pair, {name: compare(reference, current, opts).matches for name, opts in SETTINGS.items()}


def score(results: list[tuple[Pair, dict[str, bool]]]) -> list[Score]:
    scores: list[Score] = []
    for name in SETTINGS:
        correct: dict[Group, int] = {g: 0 for g in GROUPS}
        total: dict[Group, int] = {g: 0 for g in GROUPS}
        for pair, matches in results:
            group = GROUP[pair.variant]
            total[group] += 1
            correct[group] += matches[name] == (pair.category == "noise")
        scores.append(Score(name, correct, total))
    return scores


JUDGED: tuple[Group, ...] = ("core", "thin line", "marker", "text change", *NOISE_GROUPS)
"""Groups a setting is judged on. Small dies and gradient steps need their own setting."""


def outclassed(s: Score, scores: list[Score]) -> bool:
    """Whether another setting does at least as well on every judged group, and better on one.

    A trade-off (a setting that misses thin lines, markers or text changes) is only worth
    choosing if it tolerates noise that no setting missing less can tolerate.
    """
    return any(
        all(t.correct[g] >= s.correct[g] for g in JUDGED) and any(t.correct[g] > s.correct[g] for g in JUDGED)
        for t in scores
    )


def report(scores: list[Score]) -> str:
    """Usable settings, grouped by identical outcome, best noise tolerance first.

    Trade-off settings are listed only when no other setting outclasses them.
    """
    usable = [
        s for s in scores
        if s.verdict == "yes" or (not s.verdict.startswith("no") and not outclassed(s, scores))
    ]
    outcomes: dict[tuple[str, tuple[int, ...]], list[str]] = {}
    for s in usable:
        key = (s.verdict, tuple(s.correct[g] for g in GROUPS))
        outcomes.setdefault(key, []).append(s.name)
    order = sorted(
        outcomes,
        key=lambda k: (k[0] != "yes", -k[1][GROUPS.index("anti-aliasing")], -k[1][GROUPS.index("text")], -sum(k[1])),
    )
    first = scores[0]
    lines = [
        "# Option sweep",
        "",
        f"{len(scores)} settings, {len(usable)} of them listed: every setting that catches all changes, "
        "and every trade-off (a setting that misses thin lines, markers or text changes) that no other "
        "setting outclasses. See benchmark/categories.py for the rules. "
        "Settings with identical results are listed together.",
        "",
        "| Usable | " + " | ".join(f"{g} ({first.total[g]})" for g in GROUPS) + " | Settings |",
        "|---|" + "---|" * len(GROUPS) + "---|",
    ]
    for key in order:
        names = outcomes[key]
        shown = " / ".join(names[:3]) + (f" / and {len(names) - 3} more" if len(names) > 3 else "")
        lines.append(f"| {key[0]} | " + " | ".join(str(c) for c in key[1]) + f" | {shown} |")
    return "\n".join(lines) + "\n"


def main() -> None:
    pairs = all_pairs()
    with ProcessPoolExecutor() as pool:
        results = list(pool.map(evaluate, pairs, chunksize=2))
    text = report(score(results))
    print(text)
    (Path(__file__).parent / "sweep.md").write_text(text)


if __name__ == "__main__":
    main()
