"""How hard is each test, and do the methods fail on the same ones?

Written by :mod:`benchmark.run` to ``benchmark/difficulty.md``, from the same outcomes as
``results.md``.

The difficulty of a pair is the share of a panel of methods that got it wrong. Real changes and
noise are rated separately. If the methods fail on the same pairs, difficulty is a property of
the test, and a better method is one that also gets the harder ones right. If each method fails
on its own pairs, the methods differ in kind, not in strength.

The difficulty depends on the panel: it is relative to these methods, not absolute."""

from collections.abc import Callable, Sequence
from math import sqrt
from statistics import fmean

from benchmark.categories import GROUP

PANEL: dict[str, str] = {
    "pixelmatch maxDiffPixels=0": "pixelmatch",
    "pixel budget 19": "budget 19",
    "RMS 0.89": "RMS 0.89",
    "SSIM 0.99993": "SSIM 0.99993",
    "RMS 2 (pytest-mpl default)": "RMS 2",
    "SSIM 0.999": "SSIM 0.999",
    "clusterdiff default (square 4, strip 1)": "cd default",
    "clusterdiff square 2, shift 1": "cd square 2",
    "clusterdiff group 10 px, 4 neighbours": "cd group 10",
    "clusterdiff group 20 px, shift 1": "cd group 20",
    "clusterdiff group 40 px, 4 neighbours, shift 1": "cd group 40",
    "clusterdiff strip 4, shift 1": "cd strip 4",
    "clusterdiff text noise, shift 1": "cd text_noise",
}
"""Methods that rate the pairs, with short labels: the strict and the usual thresholds of the
whole-image scores, and clusterdiff from its strictest to its most tolerant settings."""

BINS: tuple[tuple[str, float, float], ...] = (
    ("none wrong", 0.0, 0.0),
    ("1-25% wrong", 0.01, 0.25),
    ("26-50% wrong", 0.26, 0.5),
    ("51-75% wrong", 0.51, 0.75),
    ("76-100% wrong", 0.76, 1.0),
)

type Rated = tuple[str, str, list[bool]]
"""A pair's variant, its image kind, and for each method of the panel whether it was wrong."""


def difficulty(wrong: Sequence[bool]) -> float:
    return sum(wrong) / len(wrong)


def in_bin(d: float, low: float, high: float) -> bool:
    return low - 1e-9 <= d <= high + 1e-9


def explained(rated: Sequence[Rated], key: Callable[[Rated], str]) -> float:
    """Share of the variance of difficulty explained by ``key`` (eta squared)."""

    ds = [difficulty(r[2]) for r in rated]
    mean = fmean(ds)
    total = sum((d - mean) ** 2 for d in ds)
    groups: dict[str, list[float]] = {}
    for r, d in zip(rated, ds, strict=True):
        groups.setdefault(key(r), []).append(d)
    between = sum(len(g) * (fmean(g) - mean) ** 2 for g in groups.values())
    return between / total if total else 0.0


def phi(a: Sequence[bool], b: Sequence[bool]) -> float | None:
    """Correlation of two methods' errors. None when one is never or always wrong."""

    n = len(a)
    pa, pb = sum(a) / n, sum(b) / n
    if pa in (0, 1) or pb in (0, 1):
        return None
    both = sum(x and y for x, y in zip(a, b, strict=True)) / n
    return (both - pa * pb) / sqrt(pa * (1 - pa) * pb * (1 - pb))


def section(title: str, rated: list[Rated]) -> list[str]:
    labels = list(PANEL.values())
    ds = [difficulty(r[2]) for r in rated]
    lines = [
        f"## {title}",
        "",
        f"{len(rated)} pairs. The test explains **{explained(rated, lambda r: r[0]):.0%}** of the spread "
        f"in difficulty, the image kind **{explained(rated, lambda r: r[1]):.0%}**.",
        "",
        "### Difficulty of each test",
        "",
        "| Test | Group | Share of the panel wrong (mean) | Easiest pair | Hardest pair |",
        "|---|---|---|---|---|",
    ]
    variants: dict[str, list[float]] = {}
    for r, d in zip(rated, ds, strict=True):
        variants.setdefault(r[0], []).append(d)
    for variant, vd in sorted(variants.items(), key=lambda kv: fmean(kv[1])):
        lines.append(f"| {variant} | {GROUP[variant]} | {fmean(vd):.0%} | {min(vd):.0%} | {max(vd):.0%} |")

    counts = [sum(in_bin(d, low, high) for d in ds) for _, low, high in BINS]
    lines += [
        "",
        "### Right answers by difficulty",
        "",
        "Each cell is the share of the pairs in that band the method got right.",
        "",
        "| Method | " + " | ".join(f"{name} ({n})" for (name, _, _), n in zip(BINS, counts, strict=True)) + " | Wrong |",
        "|---|" + "---|" * (len(BINS) + 1),
    ]
    for j, label in enumerate(labels):
        cells: list[str] = []
        for _, low, high in BINS:
            band = [r[2][j] for r, d in zip(rated, ds, strict=True) if in_bin(d, low, high)]
            cells.append(f"{1 - sum(band) / len(band):.0%}" if band else "-")
        lines.append(f"| {label} | " + " | ".join(cells) + f" | {sum(r[2][j] for r in rated)} |")

    lines += [
        "",
        "### Do the methods fail on the same pairs?",
        "",
        "Correlation of the errors of two methods: 1 means they fail on exactly the same pairs, 0 means "
        "unrelated. A dash: the method is never wrong, or always wrong, so there is nothing to correlate.",
        "",
        "| | " + " | ".join(labels) + " |",
        "|---|" + "---|" * len(labels),
    ]
    for j, label in enumerate(labels):
        row: list[str] = []
        for k in range(len(labels)):
            value = phi([r[2][j] for r in rated], [r[2][k] for r in rated])
            row.append("-" if value is None else f"{value:.2f}")
        lines.append(f"| {label} | " + " | ".join(row) + " |")
    return lines


def report(changes: list[Rated], noise: list[Rated]) -> str:
    lines = [
        "# Difficulty of the tests",
        "",
        "The difficulty of a pair is the share of the panel below that got it wrong. Real changes and "
        "noise are rated separately. The whole-image shift is left out, as a specific case.",
        "",
        "Panel: " + ", ".join(f"{label} (`{name}`)" for name, label in PANEL.items()) + ".",
        "",
        "Difficulty is relative to this panel. A different set of methods would rate the pairs differently.",
        "",
        *section("Real changes", changes),
        "",
        *section("Noise", noise),
    ]
    return "\n".join(lines) + "\n"
