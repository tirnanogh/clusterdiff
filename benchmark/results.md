# Benchmark results

50 generated images (bars, lines, wafer bins, wafer bins, small dies, wafer gradient), 300 noise pairs, 240 regression pairs.

## Summary

Regressions (caught, want all): **core** regressions must always be caught. Missing a removed **thin line**, a removed **marker** or a **text change** is a trade-off, named in the verdict, for images without them or with noise nothing else tolerates. A **small die** or a **gradient step** on a wafer map depends on the image type: it shows which `square` or `color_tolerance` that type needs, and is left out of the verdict. Noise (passed): **anti-aliasing** matters most, **text** only for text-tolerant settings, a **whole-image shift** is a bonus.

| Method | Usable | core | thin line | marker | text change | small die | gradient step | anti-aliasing | text | whole-image shift |
|---|---|---|---|---|---|---|---|---|---|---|
| clusterdiff default (square 4, strip 1) | trade-off: misses text changes | 70/70 | 40/40 | 10/10 | 54/80 | 0/10 | 2/30 | 8/200 | 0/50 | 0/50 |
| clusterdiff strip 2 | trade-off: misses thin lines, text changes | 70/70 | 0/40 | 10/10 | 28/80 | 0/10 | 2/30 | 36/200 | 0/50 | 0/50 |
| clusterdiff strip 3 | trade-off: misses thin lines, markers, text changes | 70/70 | 0/40 | 9/10 | 26/80 | 0/10 | 2/30 | 163/200 | 0/50 | 0/50 |
| clusterdiff strip 1, shift 1 | trade-off: misses text changes | 70/70 | 40/40 | 10/10 | 54/80 | 0/10 | 2/30 | 8/200 | 0/50 | 50/50 |
| clusterdiff strip 2, shift 1 | trade-off: misses thin lines, text changes | 70/70 | 0/40 | 10/10 | 28/80 | 0/10 | 2/30 | 36/200 | 0/50 | 50/50 |
| clusterdiff strip 3, shift 1 | trade-off: misses thin lines, markers, text changes | 70/70 | 0/40 | 9/10 | 26/80 | 0/10 | 2/30 | 165/200 | 0/50 | 50/50 |
| clusterdiff group 10 px, 4 neighbours | yes | 70/70 | 40/40 | 10/10 | 80/80 | 0/10 | 2/30 | 6/200 | 0/50 | 0/50 |
| clusterdiff group 20 px, shift 1 | trade-off: misses text changes | 70/70 | 40/40 | 10/10 | 78/80 | 0/10 | 2/30 | 7/200 | 0/50 | 50/50 |
| clusterdiff group 40 px, shift 1 | trade-off: misses text changes | 70/70 | 40/40 | 10/10 | 48/80 | 0/10 | 2/30 | 32/200 | 0/50 | 50/50 |
| clusterdiff group 20 px, 4 neighbours, shift 1 | trade-off: misses text changes | 70/70 | 40/40 | 10/10 | 74/80 | 0/10 | 2/30 | 15/200 | 0/50 | 50/50 |
| clusterdiff group 30 px, 4 neighbours, shift 1 | trade-off: misses text changes | 70/70 | 40/40 | 10/10 | 60/80 | 0/10 | 2/30 | 44/200 | 0/50 | 50/50 |
| clusterdiff group 40 px, 4 neighbours, shift 1 | trade-off: misses text changes | 70/70 | 40/40 | 10/10 | 48/80 | 0/10 | 2/30 | 53/200 | 0/50 | 50/50 |
| clusterdiff strip 4, shift 1 | trade-off: misses thin lines, markers, text changes | 70/70 | 0/40 | 9/10 | 26/80 | 0/10 | 2/30 | 198/200 | 0/50 | 50/50 |
| clusterdiff square 2, shift 1 | yes | 70/70 | 40/40 | 10/10 | 80/80 | 10/10 | 2/30 | 4/200 | 0/50 | 50/50 |
| clusterdiff colour 10, shift 1 | trade-off: misses text changes | 70/70 | 40/40 | 10/10 | 70/80 | 9/10 | 20/30 | 5/200 | 0/50 | 50/50 |
| clusterdiff text noise | trade-off: misses text changes | 70/70 | 40/40 | 10/10 | 0/80 | 0/10 | 2/30 | 100/200 | 0/50 | 0/50 |
| clusterdiff text noise, shift 1 | trade-off: misses text changes | 70/70 | 40/40 | 10/10 | 0/80 | 0/10 | 2/30 | 126/200 | 20/50 | 50/50 |
| clusterdiff text noise, strip 4, shift 1 | trade-off: misses thin lines, markers, text changes | 70/70 | 0/40 | 9/10 | 0/80 | 0/10 | 2/30 | 200/200 | 50/50 | 50/50 |
| pixelmatch maxDiffPixels=0 | no: misses core regressions | 61/70 | 20/40 | 10/10 | 80/80 | 1/10 | 0/30 | 13/200 | 0/50 | 0/50 |
| pixelmatch maxDiffPixels=100 | no: misses core regressions | 61/70 | 20/40 | 0/10 | 0/80 | 0/10 | 0/30 | 66/200 | 0/50 | 0/50 |
| pixelmatch maxDiffPixels=500 | no: misses core regressions | 49/70 | 0/40 | 0/10 | 0/80 | 0/10 | 0/30 | 109/200 | 20/50 | 0/50 |
| pixelmatch maxDiffPixels=2000 | no: misses core regressions | 10/70 | 0/40 | 0/10 | 0/80 | 0/10 | 0/30 | 140/200 | 50/50 | 0/50 |
| pixel budget 0 | yes | 70/70 | 40/40 | 10/10 | 80/80 | 10/10 | 2/30 | 4/200 | 0/50 | 0/50 |
| pixel budget 19 | yes | 70/70 | 40/40 | 10/10 | 80/80 | 0/10 | 2/30 | 4/200 | 0/50 | 0/50 |
| RMS 0.89 | yes | 70/70 | 40/40 | 10/10 | 80/80 | 0/10 | 0/30 | 6/200 | 0/50 | 0/50 |
| RMS 2 (pytest-mpl default) | trade-off: misses thin lines, text changes | 70/70 | 20/40 | 10/10 | 42/80 | 0/10 | 0/30 | 31/200 | 0/50 | 0/50 |
| SSIM 0.99993 | yes | 70/70 | 40/40 | 10/10 | 80/80 | 0/10 | 0/30 | 5/200 | 0/50 | 0/50 |
| SSIM 0.999 | no: misses core regressions | 60/70 | 40/40 | 0/10 | 0/80 | 0/10 | 0/30 | 46/200 | 0/50 | 0/50 |

## Correct answers per variant

| Variant | Group | clusterdiff default (square 4, strip 1) | clusterdiff strip 2 | clusterdiff strip 3 | clusterdiff strip 1, shift 1 | clusterdiff strip 2, shift 1 | clusterdiff strip 3, shift 1 | clusterdiff group 10 px, 4 neighbours | clusterdiff group 20 px, shift 1 | clusterdiff group 40 px, shift 1 | clusterdiff group 20 px, 4 neighbours, shift 1 | clusterdiff group 30 px, 4 neighbours, shift 1 | clusterdiff group 40 px, 4 neighbours, shift 1 | clusterdiff strip 4, shift 1 | clusterdiff square 2, shift 1 | clusterdiff colour 10, shift 1 | clusterdiff text noise | clusterdiff text noise, shift 1 | clusterdiff text noise, strip 4, shift 1 | pixelmatch maxDiffPixels=0 | pixelmatch maxDiffPixels=100 | pixelmatch maxDiffPixels=500 | pixelmatch maxDiffPixels=2000 | pixel budget 0 | pixel budget 19 | RMS 0.89 | RMS 2 (pytest-mpl default) | SSIM 0.99993 | SSIM 0.999 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| regression: value +2% | core | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 | 9/20 | 0/20 | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 |
| regression: tick label changed | text change | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 | 0/20 | 0/20 | 0/20 | 20/20 | 0/20 | 0/20 | 0/20 | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 | 0/20 |
| regression: legend moved | core | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 | 0/20 | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 |
| regression: series colour changed | core | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 | 10/20 | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 |
| regression: missing marker | marker | 10/10 | 10/10 | 9/10 | 10/10 | 10/10 | 9/10 | 10/10 | 10/10 | 10/10 | 10/10 | 10/10 | 10/10 | 9/10 | 10/10 | 10/10 | 10/10 | 10/10 | 9/10 | 10/10 | 0/10 | 0/10 | 0/10 | 10/10 | 10/10 | 10/10 | 10/10 | 10/10 | 0/10 |
| regression: missing grid line | thin line | 20/20 | 0/20 | 0/20 | 20/20 | 0/20 | 0/20 | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 | 0/20 | 20/20 | 20/20 | 20/20 | 20/20 | 0/20 | 0/20 | 0/20 | 0/20 | 0/20 | 20/20 | 20/20 | 20/20 | 0/20 | 20/20 | 20/20 |
| regression: missing axis line | thin line | 20/20 | 0/20 | 0/20 | 20/20 | 0/20 | 0/20 | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 | 0/20 | 20/20 | 20/20 | 20/20 | 20/20 | 0/20 | 20/20 | 20/20 | 0/20 | 0/20 | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 |
| regression: digit changed, 7 pt | text change | 6/20 | 0/20 | 0/20 | 6/20 | 0/20 | 0/20 | 20/20 | 18/20 | 0/20 | 14/20 | 6/20 | 0/20 | 0/20 | 20/20 | 10/20 | 0/20 | 0/20 | 0/20 | 20/20 | 0/20 | 0/20 | 0/20 | 20/20 | 20/20 | 20/20 | 0/20 | 20/20 | 0/20 |
| regression: digit changed, 9 pt | text change | 14/20 | 4/20 | 2/20 | 14/20 | 4/20 | 2/20 | 20/20 | 20/20 | 14/20 | 20/20 | 20/20 | 14/20 | 2/20 | 20/20 | 20/20 | 0/20 | 0/20 | 0/20 | 20/20 | 0/20 | 0/20 | 0/20 | 20/20 | 20/20 | 20/20 | 12/20 | 20/20 | 0/20 |
| regression: digit changed, 11 pt | text change | 14/20 | 4/20 | 4/20 | 14/20 | 4/20 | 4/20 | 20/20 | 20/20 | 14/20 | 20/20 | 14/20 | 14/20 | 4/20 | 20/20 | 20/20 | 0/20 | 0/20 | 0/20 | 20/20 | 0/20 | 0/20 | 0/20 | 20/20 | 20/20 | 20/20 | 10/20 | 20/20 | 0/20 |
| regression: die changed bin | core | 10/10 | 10/10 | 10/10 | 10/10 | 10/10 | 10/10 | 10/10 | 10/10 | 10/10 | 10/10 | 10/10 | 10/10 | 10/10 | 10/10 | 10/10 | 10/10 | 10/10 | 10/10 | 1/10 | 1/10 | 0/10 | 0/10 | 10/10 | 10/10 | 10/10 | 10/10 | 10/10 | 0/10 |
| regression: small die changed bin | small die | 0/10 | 0/10 | 0/10 | 0/10 | 0/10 | 0/10 | 0/10 | 0/10 | 0/10 | 0/10 | 0/10 | 0/10 | 0/10 | 10/10 | 9/10 | 0/10 | 0/10 | 0/10 | 1/10 | 0/10 | 0/10 | 0/10 | 10/10 | 0/10 | 0/10 | 0/10 | 0/10 | 0/10 |
| regression: die value +3% of scale | gradient step | 0/10 | 0/10 | 0/10 | 0/10 | 0/10 | 0/10 | 0/10 | 0/10 | 0/10 | 0/10 | 0/10 | 0/10 | 0/10 | 0/10 | 0/10 | 0/10 | 0/10 | 0/10 | 0/10 | 0/10 | 0/10 | 0/10 | 0/10 | 0/10 | 0/10 | 0/10 | 0/10 | 0/10 |
| regression: die value +5% of scale | gradient step | 0/10 | 0/10 | 0/10 | 0/10 | 0/10 | 0/10 | 0/10 | 0/10 | 0/10 | 0/10 | 0/10 | 0/10 | 0/10 | 0/10 | 10/10 | 0/10 | 0/10 | 0/10 | 0/10 | 0/10 | 0/10 | 0/10 | 0/10 | 0/10 | 0/10 | 0/10 | 0/10 | 0/10 |
| regression: die value +10% of scale | gradient step | 2/10 | 2/10 | 2/10 | 2/10 | 2/10 | 2/10 | 2/10 | 2/10 | 2/10 | 2/10 | 2/10 | 2/10 | 2/10 | 2/10 | 10/10 | 2/10 | 2/10 | 2/10 | 0/10 | 0/10 | 0/10 | 0/10 | 2/10 | 2/10 | 0/10 | 0/10 | 0/10 | 0/10 |
| noise: font hinting off | text | 0/50 | 0/50 | 0/50 | 0/50 | 0/50 | 0/50 | 0/50 | 0/50 | 0/50 | 0/50 | 0/50 | 0/50 | 0/50 | 0/50 | 0/50 | 0/50 | 20/50 | 50/50 | 0/50 | 0/50 | 20/50 | 50/50 | 0/50 | 0/50 | 0/50 | 0/50 | 0/50 | 0/50 |
| noise: pixel snapping off | anti-aliasing | 0/50 | 0/50 | 48/50 | 0/50 | 0/50 | 49/50 | 0/50 | 0/50 | 0/50 | 0/50 | 0/50 | 0/50 | 50/50 | 0/50 | 0/50 | 0/50 | 0/50 | 50/50 | 0/50 | 0/50 | 0/50 | 20/50 | 0/50 | 0/50 | 0/50 | 0/50 | 0/50 | 0/50 |
| noise: plot shifted 0.3 px | anti-aliasing | 0/50 | 0/50 | 36/50 | 0/50 | 0/50 | 37/50 | 0/50 | 0/50 | 0/50 | 0/50 | 0/50 | 0/50 | 50/50 | 0/50 | 0/50 | 0/50 | 26/50 | 50/50 | 0/50 | 0/50 | 10/50 | 20/50 | 0/50 | 0/50 | 0/50 | 0/50 | 0/50 | 0/50 |
| noise: whole image shifted 1 px | whole-image shift | 0/50 | 0/50 | 0/50 | 50/50 | 50/50 | 50/50 | 0/50 | 50/50 | 50/50 | 50/50 | 50/50 | 50/50 | 50/50 | 50/50 | 50/50 | 0/50 | 50/50 | 50/50 | 0/50 | 0/50 | 0/50 | 0/50 | 0/50 | 0/50 | 0/50 | 0/50 | 0/50 | 0/50 |
| noise: text jitter 0.2 px | anti-aliasing | 6/50 | 30/50 | 50/50 | 6/50 | 30/50 | 50/50 | 4/50 | 5/50 | 29/50 | 13/50 | 40/50 | 47/50 | 50/50 | 2/50 | 3/50 | 50/50 | 50/50 | 50/50 | 11/50 | 49/50 | 50/50 | 50/50 | 2/50 | 2/50 | 4/50 | 27/50 | 3/50 | 42/50 |
| noise: text jitter 0.5 px | anti-aliasing | 2/50 | 6/50 | 29/50 | 2/50 | 6/50 | 29/50 | 2/50 | 2/50 | 3/50 | 2/50 | 4/50 | 6/50 | 48/50 | 2/50 | 2/50 | 50/50 | 50/50 | 50/50 | 2/50 | 17/50 | 49/50 | 50/50 | 2/50 | 2/50 | 2/50 | 4/50 | 2/50 | 4/50 |
