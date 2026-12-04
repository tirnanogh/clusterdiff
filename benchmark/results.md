# Benchmark results

50 generated images (bars, lines, wafer bins, wafer bins, small dies, wafer gradient), 300 noise pairs, 180 regression pairs.

## Summary

Regressions (caught, want all): **core** regressions must always be caught. Missing a removed **thin line**, a removed **marker** or a **text change** is a trade-off, named in the verdict, for images without them or with noise nothing else tolerates. A **small die** or a **gradient step** on a wafer map depends on the image type: it shows which `square` or `color_tolerance` that type needs, and is left out of the verdict. Noise (passed): **anti-aliasing** matters most, **text** only for text-tolerant settings, a **whole-image shift** is a bonus.

| Method | Usable | core | thin line | marker | text change | small die | gradient step | anti-aliasing | text | whole-image shift |
|---|---|---|---|---|---|---|---|---|---|---|
| clusterdiff default (square 4, strip 1) | yes | 70/70 | 40/40 | 10/10 | 20/20 | 0/10 | 2/30 | 12/200 | 0/50 | 0/50 |
| clusterdiff strip 2 | trade-off: misses thin lines | 70/70 | 0/40 | 10/10 | 20/20 | 0/10 | 2/30 | 36/200 | 0/50 | 0/50 |
| clusterdiff strip 3 | trade-off: misses thin lines, markers | 70/70 | 0/40 | 9/10 | 20/20 | 0/10 | 2/30 | 164/200 | 0/50 | 0/50 |
| clusterdiff strip 1, shift 1 | yes | 70/70 | 40/40 | 10/10 | 20/20 | 0/10 | 2/30 | 12/200 | 0/50 | 50/50 |
| clusterdiff strip 2, shift 1 | trade-off: misses thin lines | 70/70 | 0/40 | 10/10 | 20/20 | 0/10 | 2/30 | 36/200 | 0/50 | 50/50 |
| clusterdiff strip 3, shift 1 | trade-off: misses thin lines, markers | 70/70 | 0/40 | 9/10 | 20/20 | 0/10 | 2/30 | 166/200 | 0/50 | 50/50 |
| clusterdiff group 20 px, shift 1 | yes | 70/70 | 40/40 | 10/10 | 20/20 | 0/10 | 2/30 | 9/200 | 0/50 | 50/50 |
| clusterdiff group 40 px, shift 1 | yes | 70/70 | 40/40 | 10/10 | 20/20 | 0/10 | 2/30 | 34/200 | 0/50 | 50/50 |
| clusterdiff group 20 px, 4 neighbours, shift 1 | yes | 70/70 | 40/40 | 10/10 | 20/20 | 0/10 | 2/30 | 18/200 | 0/50 | 50/50 |
| clusterdiff group 40 px, 4 neighbours, shift 1 | yes | 70/70 | 40/40 | 10/10 | 20/20 | 0/10 | 2/30 | 55/200 | 0/50 | 50/50 |
| clusterdiff strip 4, shift 1 | trade-off: misses thin lines, markers | 70/70 | 0/40 | 9/10 | 20/20 | 0/10 | 2/30 | 200/200 | 0/50 | 50/50 |
| clusterdiff square 2, shift 1 | yes | 70/70 | 40/40 | 10/10 | 20/20 | 10/10 | 2/30 | 4/200 | 0/50 | 50/50 |
| clusterdiff colour 10, shift 1 | yes | 70/70 | 40/40 | 10/10 | 20/20 | 9/10 | 20/30 | 5/200 | 0/50 | 50/50 |
| clusterdiff text noise | trade-off: misses text changes | 70/70 | 40/40 | 10/10 | 0/20 | 0/10 | 2/30 | 100/200 | 0/50 | 0/50 |
| clusterdiff text noise, shift 1 | trade-off: misses text changes | 70/70 | 40/40 | 10/10 | 0/20 | 0/10 | 2/30 | 126/200 | 34/50 | 50/50 |
| clusterdiff text noise, strip 4, shift 1 | trade-off: misses thin lines, markers, text changes | 70/70 | 0/40 | 9/10 | 0/20 | 0/10 | 2/30 | 200/200 | 50/50 | 50/50 |
| pixelmatch maxDiffPixels=0 | no: misses core regressions | 61/70 | 20/40 | 10/10 | 20/20 | 1/10 | 0/30 | 13/200 | 0/50 | 0/50 |
| pixelmatch maxDiffPixels=100 | no: misses core regressions | 61/70 | 20/40 | 0/10 | 0/20 | 0/10 | 0/30 | 70/200 | 0/50 | 0/50 |
| pixelmatch maxDiffPixels=500 | no: misses core regressions | 49/70 | 0/40 | 0/10 | 0/20 | 0/10 | 0/30 | 109/200 | 20/50 | 0/50 |
| pixelmatch maxDiffPixels=2000 | no: misses core regressions | 10/70 | 0/40 | 0/10 | 0/20 | 0/10 | 0/30 | 140/200 | 50/50 | 0/50 |
| pixel budget 0 | yes | 70/70 | 40/40 | 10/10 | 20/20 | 10/10 | 2/30 | 4/200 | 0/50 | 0/50 |
| pixel budget 65 | yes | 70/70 | 40/40 | 10/10 | 20/20 | 0/10 | 2/30 | 6/200 | 0/50 | 0/50 |
| RMS 1.3 | yes | 70/70 | 40/40 | 10/10 | 20/20 | 0/10 | 0/30 | 10/200 | 0/50 | 0/50 |
| RMS 2 (pytest-mpl default) | trade-off: misses thin lines | 70/70 | 20/40 | 10/10 | 20/20 | 0/10 | 0/30 | 35/200 | 0/50 | 0/50 |
| SSIM 0.9998 | yes | 70/70 | 40/40 | 10/10 | 20/20 | 0/10 | 0/30 | 8/200 | 0/50 | 0/50 |
| SSIM 0.999 | no: misses core regressions | 60/70 | 40/40 | 0/10 | 0/20 | 0/10 | 0/30 | 49/200 | 0/50 | 0/50 |

## Correct answers per variant

| Variant | Group | clusterdiff default (square 4, strip 1) | clusterdiff strip 2 | clusterdiff strip 3 | clusterdiff strip 1, shift 1 | clusterdiff strip 2, shift 1 | clusterdiff strip 3, shift 1 | clusterdiff group 20 px, shift 1 | clusterdiff group 40 px, shift 1 | clusterdiff group 20 px, 4 neighbours, shift 1 | clusterdiff group 40 px, 4 neighbours, shift 1 | clusterdiff strip 4, shift 1 | clusterdiff square 2, shift 1 | clusterdiff colour 10, shift 1 | clusterdiff text noise | clusterdiff text noise, shift 1 | clusterdiff text noise, strip 4, shift 1 | pixelmatch maxDiffPixels=0 | pixelmatch maxDiffPixels=100 | pixelmatch maxDiffPixels=500 | pixelmatch maxDiffPixels=2000 | pixel budget 0 | pixel budget 65 | RMS 1.3 | RMS 2 (pytest-mpl default) | SSIM 0.9998 | SSIM 0.999 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| regression: value +2% | core | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 | 9/20 | 0/20 | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 |
| regression: tick label changed | text change | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 | 0/20 | 0/20 | 0/20 | 20/20 | 0/20 | 0/20 | 0/20 | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 | 0/20 |
| regression: legend moved | core | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 | 0/20 | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 |
| regression: series colour changed | core | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 | 10/20 | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 |
| regression: missing marker | marker | 10/10 | 10/10 | 9/10 | 10/10 | 10/10 | 9/10 | 10/10 | 10/10 | 10/10 | 10/10 | 9/10 | 10/10 | 10/10 | 10/10 | 10/10 | 9/10 | 10/10 | 0/10 | 0/10 | 0/10 | 10/10 | 10/10 | 10/10 | 10/10 | 10/10 | 0/10 |
| regression: missing grid line | thin line | 20/20 | 0/20 | 0/20 | 20/20 | 0/20 | 0/20 | 20/20 | 20/20 | 20/20 | 20/20 | 0/20 | 20/20 | 20/20 | 20/20 | 20/20 | 0/20 | 0/20 | 0/20 | 0/20 | 0/20 | 20/20 | 20/20 | 20/20 | 0/20 | 20/20 | 20/20 |
| regression: missing axis line | thin line | 20/20 | 0/20 | 0/20 | 20/20 | 0/20 | 0/20 | 20/20 | 20/20 | 20/20 | 20/20 | 0/20 | 20/20 | 20/20 | 20/20 | 20/20 | 0/20 | 20/20 | 20/20 | 0/20 | 0/20 | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 |
| regression: die changed bin | core | 10/10 | 10/10 | 10/10 | 10/10 | 10/10 | 10/10 | 10/10 | 10/10 | 10/10 | 10/10 | 10/10 | 10/10 | 10/10 | 10/10 | 10/10 | 10/10 | 1/10 | 1/10 | 0/10 | 0/10 | 10/10 | 10/10 | 10/10 | 10/10 | 10/10 | 0/10 |
| regression: small die changed bin | small die | 0/10 | 0/10 | 0/10 | 0/10 | 0/10 | 0/10 | 0/10 | 0/10 | 0/10 | 0/10 | 0/10 | 10/10 | 9/10 | 0/10 | 0/10 | 0/10 | 1/10 | 0/10 | 0/10 | 0/10 | 10/10 | 0/10 | 0/10 | 0/10 | 0/10 | 0/10 |
| regression: die value +3% of scale | gradient step | 0/10 | 0/10 | 0/10 | 0/10 | 0/10 | 0/10 | 0/10 | 0/10 | 0/10 | 0/10 | 0/10 | 0/10 | 0/10 | 0/10 | 0/10 | 0/10 | 0/10 | 0/10 | 0/10 | 0/10 | 0/10 | 0/10 | 0/10 | 0/10 | 0/10 | 0/10 |
| regression: die value +5% of scale | gradient step | 0/10 | 0/10 | 0/10 | 0/10 | 0/10 | 0/10 | 0/10 | 0/10 | 0/10 | 0/10 | 0/10 | 0/10 | 10/10 | 0/10 | 0/10 | 0/10 | 0/10 | 0/10 | 0/10 | 0/10 | 0/10 | 0/10 | 0/10 | 0/10 | 0/10 | 0/10 |
| regression: die value +10% of scale | gradient step | 2/10 | 2/10 | 2/10 | 2/10 | 2/10 | 2/10 | 2/10 | 2/10 | 2/10 | 2/10 | 2/10 | 2/10 | 10/10 | 2/10 | 2/10 | 2/10 | 0/10 | 0/10 | 0/10 | 0/10 | 2/10 | 2/10 | 0/10 | 0/10 | 0/10 | 0/10 |
| noise: font hinting off | text | 0/50 | 0/50 | 0/50 | 0/50 | 0/50 | 0/50 | 0/50 | 0/50 | 0/50 | 0/50 | 0/50 | 0/50 | 0/50 | 0/50 | 34/50 | 50/50 | 0/50 | 0/50 | 20/50 | 50/50 | 0/50 | 0/50 | 0/50 | 0/50 | 0/50 | 0/50 |
| noise: pixel snapping off | anti-aliasing | 0/50 | 0/50 | 48/50 | 0/50 | 0/50 | 49/50 | 0/50 | 0/50 | 0/50 | 0/50 | 50/50 | 0/50 | 0/50 | 0/50 | 0/50 | 50/50 | 0/50 | 0/50 | 0/50 | 20/50 | 0/50 | 0/50 | 0/50 | 0/50 | 0/50 | 0/50 |
| noise: plot shifted 0.3 px | anti-aliasing | 0/50 | 0/50 | 36/50 | 0/50 | 0/50 | 37/50 | 0/50 | 0/50 | 0/50 | 0/50 | 50/50 | 0/50 | 0/50 | 0/50 | 26/50 | 50/50 | 0/50 | 0/50 | 10/50 | 20/50 | 0/50 | 0/50 | 0/50 | 0/50 | 0/50 | 0/50 |
| noise: whole image shifted 1 px | whole-image shift | 0/50 | 0/50 | 0/50 | 50/50 | 50/50 | 50/50 | 50/50 | 50/50 | 50/50 | 50/50 | 50/50 | 50/50 | 50/50 | 0/50 | 50/50 | 50/50 | 0/50 | 0/50 | 0/50 | 0/50 | 0/50 | 0/50 | 0/50 | 0/50 | 0/50 | 0/50 |
| noise: text jitter 0.2 px | anti-aliasing | 10/50 | 30/50 | 50/50 | 10/50 | 30/50 | 50/50 | 7/50 | 31/50 | 16/50 | 47/50 | 50/50 | 2/50 | 3/50 | 50/50 | 50/50 | 50/50 | 11/50 | 49/50 | 50/50 | 50/50 | 2/50 | 4/50 | 8/50 | 31/50 | 6/50 | 45/50 |
| noise: text jitter 0.5 px | anti-aliasing | 2/50 | 6/50 | 30/50 | 2/50 | 6/50 | 30/50 | 2/50 | 3/50 | 2/50 | 8/50 | 50/50 | 2/50 | 2/50 | 50/50 | 50/50 | 50/50 | 2/50 | 21/50 | 49/50 | 50/50 | 2/50 | 2/50 | 2/50 | 4/50 | 2/50 | 4/50 |
