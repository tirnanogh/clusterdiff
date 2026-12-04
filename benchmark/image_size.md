# Image size

The same pairs, grown up to 8 times: blank space added below the chart (more space), or the chart repeated (more content). A cell says whether the method passed (the images match) or failed. Real changes must fail, noise should pass.

## regression: value +2% (bars, seed 0), should fail

| Growth | Size | Pixels that differ | RMS | SSIM | pixel budget 19 | pixel budget 500 | RMS 0.89 | RMS 2 (pytest-mpl default) | SSIM 0.99993 | clusterdiff default | clusterdiff connected, 40 px, 4 neighbours |
|---|---|---|---|---|---|---|---|---|---|---|---|
| More space | x1 | 238 | 4.80 | 0.998248 | fail | **pass** | fail | fail | fail | fail | fail |
| More space | x2 | 238 | 3.39 | 0.999131 | fail | **pass** | fail | fail | fail | fail | fail |
| More space | x4 | 238 | 2.40 | 0.999567 | fail | **pass** | fail | fail | fail | fail | fail |
| More space | x8 | 238 | 1.70 | 0.999784 | fail | **pass** | fail | **pass** | fail | fail | fail |
| More content | x1 | 238 | 4.80 | 0.998248 | fail | **pass** | fail | fail | fail | fail | fail |
| More content | x2 | 476 | 4.80 | 0.998261 | fail | **pass** | fail | fail | fail | fail | fail |
| More content | x4 | 952 | 4.80 | 0.998268 | fail | fail | fail | fail | fail | fail | fail |
| More content | x8 | 1904 | 4.80 | 0.998271 | fail | fail | fail | fail | fail | fail | fail |

## regression: tick label changed (bars, seed 0), should fail

| Growth | Size | Pixels that differ | RMS | SSIM | pixel budget 19 | pixel budget 500 | RMS 0.89 | RMS 2 (pytest-mpl default) | SSIM 0.99993 | clusterdiff default | clusterdiff connected, 40 px, 4 neighbours |
|---|---|---|---|---|---|---|---|---|---|---|---|
| More space | x1 | 66 | 2.25 | 0.999563 | fail | **pass** | fail | fail | fail | fail | fail |
| More space | x2 | 66 | 1.59 | 0.999783 | fail | **pass** | fail | **pass** | fail | fail | fail |
| More space | x4 | 66 | 1.12 | 0.999892 | fail | **pass** | fail | **pass** | fail | fail | fail |
| More space | x8 | 66 | 0.79 | 0.999946 | fail | **pass** | **pass** | **pass** | **pass** | fail | fail |
| More content | x1 | 66 | 2.25 | 0.999563 | fail | **pass** | fail | fail | fail | fail | fail |
| More content | x2 | 132 | 2.25 | 0.999566 | fail | **pass** | fail | fail | fail | fail | fail |
| More content | x4 | 264 | 2.25 | 0.999568 | fail | **pass** | fail | fail | fail | fail | fail |
| More content | x8 | 528 | 2.25 | 0.999569 | fail | fail | fail | fail | fail | fail | fail |

## noise: text jitter 0.2 px (bars, seed 3), should pass

| Growth | Size | Pixels that differ | RMS | SSIM | pixel budget 19 | pixel budget 500 | RMS 0.89 | RMS 2 (pytest-mpl default) | SSIM 0.99993 | clusterdiff default | clusterdiff connected, 40 px, 4 neighbours |
|---|---|---|---|---|---|---|---|---|---|---|---|
| More space | x1 | 434 | 1.70 | 0.999610 | **fail** | pass | **fail** | pass | **fail** | **fail** | pass |
| More space | x2 | 434 | 1.21 | 0.999806 | **fail** | pass | **fail** | pass | **fail** | **fail** | pass |
| More space | x4 | 434 | 0.85 | 0.999903 | **fail** | pass | pass | pass | **fail** | **fail** | pass |
| More space | x8 | 434 | 0.60 | 0.999952 | **fail** | pass | pass | pass | pass | **fail** | pass |
| More content | x1 | 434 | 1.70 | 0.999610 | **fail** | pass | **fail** | pass | **fail** | **fail** | pass |
| More content | x2 | 868 | 1.70 | 0.999612 | **fail** | **fail** | **fail** | pass | **fail** | **fail** | pass |
| More content | x4 | 1736 | 1.70 | 0.999614 | **fail** | **fail** | **fail** | pass | **fail** | **fail** | pass |
| More content | x8 | 3472 | 1.70 | 0.999615 | **fail** | **fail** | **fail** | pass | **fail** | **fail** | pass |

Wrong answers are in bold.
