# Difficulty of the tests

The difficulty of a pair is the share of the panel below that got it wrong. Real changes and noise are rated separately. The whole-image shift is left out, as a specific case.

Panel: pixelmatch (`pixelmatch maxDiffPixels=0`), budget 19 (`pixel budget 19`), RMS 0.89 (`RMS 0.89`), SSIM 0.99993 (`SSIM 0.99993`), RMS 2 (`RMS 2 (pytest-mpl default)`), SSIM 0.999 (`SSIM 0.999`), cd default (`clusterdiff default (square 4, strip 1)`), cd square 2 (`clusterdiff square 2, shift 1`), cd group 10 (`clusterdiff group 10 px, 4 neighbours`), cd group 20 (`clusterdiff group 20 px, shift 1`), cd group 40 (`clusterdiff group 40 px, 4 neighbours, shift 1`), cd strip 4 (`clusterdiff strip 4, shift 1`), cd text_noise (`clusterdiff text noise, shift 1`).

Difficulty is relative to this panel. A different set of methods would rate the pairs differently.

## Real changes

240 pairs. The test explains **96%** of the spread in difficulty, the image kind **79%**.

### Difficulty of each test

| Test | Group | Share of the panel wrong (mean) | Easiest pair | Hardest pair |
|---|---|---|---|---|
| value +2% | core | 0% | 0% | 0% |
| legend moved | core | 0% | 0% | 0% |
| series colour changed | core | 0% | 0% | 0% |
| missing axis line | thin line | 8% | 8% | 8% |
| missing marker | marker | 8% | 8% | 15% |
| die changed bin | core | 15% | 8% | 15% |
| tick label changed | text change | 15% | 15% | 15% |
| missing grid line | thin line | 23% | 23% | 23% |
| digit changed, 9 pt | text change | 30% | 15% | 46% |
| digit changed, 11 pt | text change | 30% | 15% | 46% |
| digit changed, 7 pt | text change | 45% | 38% | 54% |
| die value +10% of scale | gradient step | 88% | 38% | 100% |
| small die changed bin | small die | 92% | 85% | 92% |
| die value +3% of scale | gradient step | 100% | 100% | 100% |
| die value +5% of scale | gradient step | 100% | 100% | 100% |

### Right answers by difficulty

Each cell is the share of the pairs in that band the method got right.

| Method | none wrong (60) | 1-25% wrong (100) | 26-50% wrong (40) | 51-75% wrong (2) | 76-100% wrong (38) | Wrong |
|---|---|---|---|---|---|---|
| pixelmatch | 100% | 71% | 95% | 100% | 3% | 68 |
| budget 19 | 100% | 100% | 100% | 100% | 0% | 38 |
| RMS 0.89 | 100% | 100% | 95% | 100% | 0% | 40 |
| SSIM 0.99993 | 100% | 100% | 95% | 100% | 0% | 40 |
| RMS 2 | 100% | 80% | 5% | 0% | 0% | 98 |
| SSIM 0.999 | 100% | 40% | 0% | 0% | 0% | 140 |
| cd default | 100% | 100% | 40% | 0% | 0% | 64 |
| cd square 2 | 100% | 100% | 100% | 100% | 26% | 28 |
| cd group 10 | 100% | 100% | 100% | 100% | 0% | 38 |
| cd group 20 | 100% | 100% | 100% | 0% | 0% | 40 |
| cd group 40 | 100% | 100% | 25% | 0% | 0% | 70 |
| cd strip 4 | 100% | 45% | 5% | 0% | 0% | 133 |
| cd text_noise | 100% | 60% | 5% | 0% | 0% | 118 |

### Do the methods fail on the same pairs?

Correlation of the errors of two methods: 1 means they fail on exactly the same pairs, 0 means unrelated. A dash: the method is never wrong, or always wrong, so there is nothing to correlate.

| | pixelmatch | budget 19 | RMS 0.89 | SSIM 0.99993 | RMS 2 | SSIM 0.999 | cd default | cd square 2 | cd group 10 | cd group 20 | cd group 40 | cd strip 4 | cd text_noise |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| pixelmatch | 1.00 | 0.66 | 0.69 | 0.69 | 0.59 | 0.16 | 0.39 | 0.58 | 0.66 | 0.64 | 0.35 | 0.36 | 0.07 |
| budget 19 | 0.66 | 1.00 | 0.97 | 0.97 | 0.52 | 0.37 | 0.72 | 0.84 | 1.00 | 0.97 | 0.68 | 0.39 | 0.44 |
| RMS 0.89 | 0.69 | 0.97 | 1.00 | 1.00 | 0.54 | 0.38 | 0.69 | 0.81 | 0.97 | 0.94 | 0.65 | 0.36 | 0.41 |
| SSIM 0.99993 | 0.69 | 0.97 | 1.00 | 1.00 | 0.54 | 0.38 | 0.69 | 0.81 | 0.97 | 0.94 | 0.65 | 0.36 | 0.41 |
| RMS 2 | 0.59 | 0.52 | 0.54 | 0.54 | 1.00 | 0.36 | 0.69 | 0.44 | 0.52 | 0.54 | 0.77 | 0.71 | 0.47 |
| SSIM 0.999 | 0.16 | 0.37 | 0.38 | 0.38 | 0.36 | 1.00 | 0.51 | 0.31 | 0.37 | 0.38 | 0.54 | 0.26 | 0.83 |
| cd default | 0.39 | 0.72 | 0.69 | 0.69 | 0.69 | 0.51 | 1.00 | 0.60 | 0.72 | 0.74 | 0.82 | 0.54 | 0.61 |
| cd square 2 | 0.58 | 0.84 | 0.81 | 0.81 | 0.44 | 0.31 | 0.60 | 1.00 | 0.84 | 0.81 | 0.57 | 0.33 | 0.37 |
| cd group 10 | 0.66 | 1.00 | 0.97 | 0.97 | 0.52 | 0.37 | 0.72 | 0.84 | 1.00 | 0.97 | 0.68 | 0.39 | 0.44 |
| cd group 20 | 0.64 | 0.97 | 0.94 | 0.94 | 0.54 | 0.38 | 0.74 | 0.81 | 0.97 | 1.00 | 0.70 | 0.40 | 0.45 |
| cd group 40 | 0.35 | 0.68 | 0.65 | 0.65 | 0.77 | 0.54 | 0.82 | 0.57 | 0.68 | 0.70 | 1.00 | 0.58 | 0.65 |
| cd strip 4 | 0.36 | 0.39 | 0.36 | 0.36 | 0.71 | 0.26 | 0.54 | 0.33 | 0.39 | 0.40 | 0.58 | 1.00 | 0.45 |
| cd text_noise | 0.07 | 0.44 | 0.41 | 0.41 | 0.47 | 0.83 | 0.61 | 0.37 | 0.44 | 0.45 | 0.65 | 0.45 | 1.00 |

## Noise

250 pairs. The test explains **56%** of the spread in difficulty, the image kind **2%**.

### Difficulty of each test

| Test | Group | Share of the panel wrong (mean) | Easiest pair | Hardest pair |
|---|---|---|---|---|
| text jitter 0.2 px | anti-aliasing | 61% | 0% | 85% |
| text jitter 0.5 px | anti-aliasing | 80% | 0% | 92% |
| plot shifted 0.3 px | anti-aliasing | 88% | 85% | 92% |
| pixel snapping off | anti-aliasing | 92% | 92% | 92% |
| font hinting off | text | 97% | 92% | 100% |

### Right answers by difficulty

Each cell is the share of the pairs in that band the method got right.

| Method | none wrong (4) | 1-25% wrong (2) | 26-50% wrong (0) | 51-75% wrong (38) | 76-100% wrong (206) | Wrong |
|---|---|---|---|---|---|---|
| pixelmatch | 100% | 100% | - | 18% | 0% | 237 |
| budget 19 | 100% | 0% | - | 0% | 0% | 246 |
| RMS 0.89 | 100% | 100% | - | 0% | 0% | 244 |
| SSIM 0.99993 | 100% | 50% | - | 0% | 0% | 245 |
| RMS 2 | 100% | 100% | - | 66% | 0% | 219 |
| SSIM 0.999 | 100% | 100% | - | 100% | 1% | 204 |
| cd default | 100% | 100% | - | 5% | 0% | 242 |
| cd square 2 | 100% | 0% | - | 0% | 0% | 246 |
| cd group 10 | 100% | 100% | - | 0% | 0% | 244 |
| cd group 20 | 100% | 100% | - | 3% | 0% | 243 |
| cd group 40 | 100% | 100% | - | 100% | 4% | 197 |
| cd strip 4 | 100% | 100% | - | 100% | 75% | 52 |
| cd text_noise | 100% | 100% | - | 100% | 50% | 104 |

### Do the methods fail on the same pairs?

Correlation of the errors of two methods: 1 means they fail on exactly the same pairs, 0 means unrelated. A dash: the method is never wrong, or always wrong, so there is nothing to correlate.

| | pixelmatch | budget 19 | RMS 0.89 | SSIM 0.99993 | RMS 2 | SSIM 0.999 | cd default | cd square 2 | cd group 10 | cd group 20 | cd group 40 | cd strip 4 | cd text_noise |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| pixelmatch | 1.00 | 0.54 | 0.67 | 0.61 | 0.57 | 0.49 | 0.57 | 0.54 | 0.67 | 0.72 | 0.45 | 0.12 | 0.20 |
| budget 19 | 0.54 | 1.00 | 0.81 | 0.89 | 0.34 | 0.27 | 0.70 | 1.00 | 0.81 | 0.75 | 0.25 | 0.07 | 0.11 |
| RMS 0.89 | 0.67 | 0.81 | 1.00 | 0.91 | 0.42 | 0.33 | 0.86 | 0.81 | 1.00 | 0.92 | 0.30 | 0.08 | 0.13 |
| SSIM 0.99993 | 0.61 | 0.89 | 0.91 | 1.00 | 0.38 | 0.30 | 0.79 | 0.89 | 0.91 | 0.84 | 0.28 | 0.07 | 0.12 |
| RMS 2 | 0.57 | 0.34 | 0.42 | 0.38 | 1.00 | 0.79 | 0.35 | 0.34 | 0.42 | 0.38 | 0.73 | 0.19 | 0.32 |
| SSIM 0.999 | 0.49 | 0.27 | 0.33 | 0.30 | 0.79 | 1.00 | 0.38 | 0.27 | 0.33 | 0.36 | 0.86 | 0.24 | 0.40 |
| cd default | 0.57 | 0.70 | 0.86 | 0.79 | 0.35 | 0.38 | 1.00 | 0.70 | 0.86 | 0.80 | 0.35 | 0.09 | 0.15 |
| cd square 2 | 0.54 | 1.00 | 0.81 | 0.89 | 0.34 | 0.27 | 0.70 | 1.00 | 0.81 | 0.75 | 0.25 | 0.07 | 0.11 |
| cd group 10 | 0.67 | 0.81 | 1.00 | 0.91 | 0.42 | 0.33 | 0.86 | 0.81 | 1.00 | 0.92 | 0.30 | 0.08 | 0.13 |
| cd group 20 | 0.72 | 0.75 | 0.92 | 0.84 | 0.38 | 0.36 | 0.80 | 0.75 | 0.92 | 1.00 | 0.33 | 0.09 | 0.14 |
| cd group 40 | 0.45 | 0.25 | 0.30 | 0.28 | 0.73 | 0.86 | 0.35 | 0.25 | 0.30 | 0.33 | 1.00 | 0.27 | 0.44 |
| cd strip 4 | 0.12 | 0.07 | 0.08 | 0.07 | 0.19 | 0.24 | 0.09 | 0.07 | 0.08 | 0.09 | 0.27 | 1.00 | 0.17 |
| cd text_noise | 0.20 | 0.11 | 0.13 | 0.12 | 0.32 | 0.40 | 0.15 | 0.11 | 0.13 | 0.14 | 0.44 | 0.17 | 1.00 |
