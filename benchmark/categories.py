"""Categories of test cases, and the verdict rules that weigh them.

Not every case deserves the same weight:

* **core** regressions must always be caught;
* a removed **thin line** must be caught too, except by a setting that tolerates text noise
  (text and thin lines are both grey strokes, so tolerating one costs the other);
* **anti-aliasing** noise is what the library exists to tolerate;
* **text** noise (another font engine) only matters for text-tolerant settings;
* a **whole-image shift** of 1 px is a specific case: passing it is a bonus, failing it is fine.
"""

from typing import Literal

type Group = Literal["core", "thin line", "anti-aliasing", "text", "whole-image shift"]

REGRESSION_GROUPS: tuple[Group, ...] = ("core", "thin line")
NOISE_GROUPS: tuple[Group, ...] = ("anti-aliasing", "text", "whole-image shift")

GROUP: dict[str, Group] = {
    "value +2%": "core",
    "tick label changed": "core",
    "legend moved": "core",
    "series colour changed": "core",
    "missing marker": "core",
    "missing grid line": "thin line",
    "pixel snapping off": "anti-aliasing",
    "plot shifted 0.3 px": "anti-aliasing",
    "font hinting off": "text",
    "whole image shifted 1 px": "whole-image shift",
}


def verdict(correct: dict[Group, int], total: dict[Group, int]) -> str:
    """Whether a setting is usable, from its correct answers per group."""
    if correct["core"] < total["core"]:
        return "no: misses core regressions"
    if correct["thin line"] < total["thin line"]:
        if correct["text"] > 0:
            return "text only: misses thin lines"
        return "no: misses thin lines"
    return "yes"
