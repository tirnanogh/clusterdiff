"""Does the answer depend on the size of the image? The same pairs, grown two ways.

Run with ``uv run python -m benchmark.image_size``. Results are printed and written to
``benchmark/image_size.md``.

* **More space**: blank rows added below the chart, up to 8 times its height. The difference
  stays the same, the image gets bigger (one chart in a full-page screenshot, say).
* **More content**: the chart repeated, up to 8 times. Changes and noise grow with the image, at
  the same density (a dashboard of charts, say).

A pixel budget counts differing pixels, so it grows with the content. RMS and SSIM average over
the image, so they shrink with the space. The cluster rule judges each spot on its own, so
neither moves it."""

from collections.abc import Callable
from pathlib import Path

import numpy as np

from benchmark.baselines import rms, ssim
from benchmark.run import Pair, images
from clusterdiff.compare import Options, RGBImage, diff_mask, matches

FACTORS = (1, 2, 4, 8)
PAIRS = (
    Pair("bars", 0, "regression", "value +2%"),
    Pair("bars", 0, "regression", "tick label changed"),
    Pair("bars", 3, "noise", "text jitter 0.2 px"),
)

type Check = Callable[[RGBImage, RGBImage], bool]

METHODS: dict[str, Check] = {
    "pixel budget 19": lambda a, b: int(diff_mask(a, b, 25).sum()) <= 19,
    "pixel budget 500": lambda a, b: int(diff_mask(a, b, 25).sum()) <= 500,
    "RMS 0.89": lambda a, b: rms(a, b) <= 0.89,
    "RMS 2 (pytest-mpl default)": lambda a, b: rms(a, b) <= 2,
    "SSIM 0.99993": lambda a, b: ssim(a, b) >= 0.99993,
    "clusterdiff default": lambda a, b: matches(a, b),
    "clusterdiff connected, 40 px, 4 neighbours": lambda a, b: matches(
        a, b, Options(cluster_rule="connected", min_group_pixels=40, group_diagonals=False)
    ),
}
"""The whole-image thresholds are the benchmark's (the loosest that catch every change on its
640 x 400 charts), pytest-mpl's default, and a budget loose enough to pass the jitter at x1."""


def more_space(image: RGBImage, factor: int) -> RGBImage:
    blank = np.full((image.shape[0] * (factor - 1), image.shape[1], 3), 255, dtype=np.uint8)
    return np.concatenate([image, blank])


def more_content(image: RGBImage, factor: int) -> RGBImage:
    return np.concatenate([image] * factor)


GROWTHS: dict[str, Callable[[RGBImage, int], RGBImage]] = {
    "More space": more_space,
    "More content": more_content,
}


def report() -> str:
    lines = [
        "# Image size",
        "",
        "The same pairs, grown up to 8 times: blank space added below the chart (more space), or "
        "the chart repeated (more content). A cell says whether the method passed (the images "
        "match) or failed. Real changes must fail, noise should pass.",
    ]
    for pair in PAIRS:
        reference, current = images(pair)
        want = "pass" if pair.category == "noise" else "fail"
        lines += [
            "",
            f"## {pair.category}: {pair.variant} ({pair.kind}, seed {pair.seed}), should {want}",
            "",
            "| Growth | Size | Pixels that differ | RMS | SSIM | " + " | ".join(METHODS) + " |",
            "|---|---|---|---|---|" + "---|" * len(METHODS),
        ]
        for growth, grow in GROWTHS.items():
            for factor in FACTORS:
                a, b = grow(reference, factor), grow(current, factor)
                answers = ["pass" if check(a, b) else "fail" for check in METHODS.values()]
                answers = [f"**{x}**" if x != want else x for x in answers]
                lines.append(
                    f"| {growth} | x{factor} | {int(diff_mask(a, b, 25).sum())} | {rms(a, b):.2f} "
                    f"| {ssim(a, b):.6f} | " + " | ".join(answers) + " |"
                )
    lines += ["", "Wrong answers are in bold."]
    return "\n".join(lines) + "\n"


def main() -> None:
    text = report()
    print(text)
    (Path(__file__).parent / "image_size.md").write_text(text)


if __name__ == "__main__":
    main()
