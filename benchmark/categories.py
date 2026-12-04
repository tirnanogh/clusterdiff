"""Categories of test cases, and the verdict rules that weigh them.

Not every case deserves the same weight:

* **Core** regressions must always be caught.
* A removed **thin line** must be caught too.
* A **text change** must be caught, except by a setting that tolerates text noise (to such a
  setting, changed text and redrawn text look the same).
* **Anti-aliasing** noise is what the library exists to tolerate.
* **Text** noise (another font engine) only matters for text-tolerant settings.
* A **whole-image shift** of 1 px is a specific case: passing it is a bonus, failing it is fine.
* A **small die** or a **gradient step** on a wafer map is a real change that depends on the image
  type, not on the noise: it shows which ``square`` or ``color_tolerance`` that type needs. It is
  reported, but left out of the verdict, as such images get their own setting.
"""

from typing import Literal

type Group = Literal["core", "thin line", "text change", "small die", "gradient step", "anti-aliasing", "text", "whole-image shift"]

REGRESSION_GROUPS: tuple[Group, ...] = ("core", "thin line", "text change", "small die", "gradient step")
NOISE_GROUPS: tuple[Group, ...] = ("anti-aliasing", "text", "whole-image shift")
ALL_GROUPS: tuple[Group, ...] = (*REGRESSION_GROUPS, *NOISE_GROUPS)

GROUP: dict[str, Group] = {
    "value +2%": "core",
    "tick label changed": "text change",
    "legend moved": "core",
    "series colour changed": "core",
    "missing marker": "core",
    "missing grid line": "thin line",
    "missing axis line": "thin line",
    "die changed bin": "core",
    "small die changed bin": "small die",
    "die value +3% of scale": "gradient step",
    "die value +5% of scale": "gradient step",
    "die value +10% of scale": "gradient step",
    "pixel snapping off": "anti-aliasing",
    "plot shifted 0.3 px": "anti-aliasing",
    "text jitter 0.2 px": "anti-aliasing",
    "text jitter 0.5 px": "anti-aliasing",
    "font hinting off": "text",
    "whole image shifted 1 px": "whole-image shift",
}


def verdict(correct: dict[Group, int], total: dict[Group, int]) -> str:
    """Whether a setting is usable, from its correct answers per group."""
    if correct["core"] < total["core"]:
        return "no: misses core regressions"
    if correct["thin line"] < total["thin line"]:
        return "no: misses thin lines"
    if correct["text change"] < total["text change"]:
        return "text only: misses text changes"
    return "yes"
