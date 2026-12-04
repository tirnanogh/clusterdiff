"""An image that explains a comparison: what changed, and what clusterdiff did with it.

Plain diff images show *where* pixels differ. This one also shows the decision, on top of the
current image dimmed:

* red: the clusters that made the comparison fail;
* amber: differences tolerated because they never formed a cluster;
* blue: differences forgiven by ``shift_tolerance`` or ``text_noise``;
* dimmed: pixels that did not change (or are below ``color_tolerance``).
"""

import numpy as np

from clusterdiff.compare import RGBImage, Result

RED = (200, 30, 45)
AMBER = (242, 165, 25)
BLUE = (40, 110, 200)

DIM = 0.2
"""How much of the current image's contrast is kept under the colours (0 = blank, 1 = as is)."""


def highlight(current: RGBImage, result: Result) -> RGBImage:
    """Colour ``current`` by what ``result`` decided for each pixel (see the module docstring).

    The image covers the area both compared images share, like the masks of ``result``.
    """
    height, width = result.diff_mask.shape
    grey = current[:height, :width].astype(np.float64).mean(axis=2, keepdims=True)
    image = (255 - (255 - grey) * DIM).repeat(3, axis=2).astype(np.uint8)
    image[result.text_noise_mask | result.shifted_mask] = BLUE
    image[result.tolerated_mask] = AMBER
    image[result.cluster_mask] = RED
    return image
