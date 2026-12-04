"""Reading images and masks from disk."""

from pathlib import Path

import numpy as np
from PIL import Image

from clusterdiff.compare import BoolMask, RGBImage

MASK_BLACK_LEVEL = 5
"""Mask pixels whose RGB channels are all below this are treated as black (ignored)."""


def load_rgb(path: str | Path) -> RGBImage:
    """Load an image as RGB. Transparency is dropped: only the visible colour is compared."""

    with Image.open(path) as img:
        return np.asarray(img.convert("RGB"), dtype=np.uint8)


def load_mask(path: str | Path) -> BoolMask:
    """Load a mask image: black pixels are ignored, anything else is compared."""

    return np.all(load_rgb(path) < MASK_BLACK_LEVEL, axis=2)


def save_rgb(image: RGBImage, path: str | Path) -> None:
    Image.fromarray(image, mode="RGB").save(path)
