# Benchmark results

20 generated charts (bars, lines), 80 noise pairs, 110 regression pairs.

## Summary

Regressions (caught, want all): **core** must always be caught; a removed **thin line** too, except by a setting that tolerates text noise. Noise (passed): **anti-aliasing** matters most, **text** only for text-tolerant settings, a **whole-image shift** is a bonus.

| Method | Usable | core | thin line | anti-aliasing | text | whole-image shift |
|---|---|---|---|---|---|---|
| clusterdiff default (square 4, strip 1) | yes | 90/90 | 20/20 | 0/40 | 0/20 | 0/20 |
| clusterdiff strip 2 | no: misses thin lines | 90/90 | 0/20 | 0/40 | 0/20 | 0/20 |
| clusterdiff strip 3 | no: misses core regressions | 89/90 | 0/20 | 34/40 | 0/20 | 0/20 |
| clusterdiff strip 1, shift 1 | yes | 90/90 | 20/20 | 0/40 | 0/20 | 20/20 |
| clusterdiff strip 2, shift 1 | no: misses thin lines | 90/90 | 0/20 | 0/40 | 0/20 | 20/20 |
| clusterdiff strip 3, shift 1 | no: misses core regressions | 89/90 | 0/20 | 36/40 | 0/20 | 20/20 |
| clusterdiff group 20 px, shift 1 | yes | 90/90 | 20/20 | 0/40 | 0/20 | 20/20 |
| clusterdiff group 40 px, shift 1 | yes | 90/90 | 20/20 | 0/40 | 0/20 | 20/20 |
| clusterdiff group 20 px, 4 neighbours, shift 1 | yes | 90/90 | 20/20 | 0/40 | 0/20 | 20/20 |
| clusterdiff strip 4, shift 1 | no: misses core regressions | 89/90 | 0/20 | 40/40 | 0/20 | 20/20 |
| clusterdiff strip 1, shift 1, grey 120 | no: misses core regressions | 70/90 | 0/20 | 8/40 | 0/20 | 20/20 |
| clusterdiff strip 1, shift 1, grey 255 | no: misses core regressions | 70/90 | 0/20 | 8/40 | 19/20 | 20/20 |
| clusterdiff strip 4, shift 1, grey 255 | no: misses core regressions | 69/90 | 0/20 | 40/40 | 20/20 | 20/20 |
| pixelmatch maxDiffPixels=0 | no: misses thin lines | 90/90 | 0/20 | 0/40 | 0/20 | 0/20 |
| pixelmatch maxDiffPixels=100 | no: misses core regressions | 60/90 | 0/20 | 0/40 | 0/20 | 0/20 |
| pixelmatch maxDiffPixels=500 | no: misses core regressions | 49/90 | 0/20 | 10/40 | 0/20 | 0/20 |
| pixelmatch maxDiffPixels=2000 | no: misses core regressions | 10/90 | 0/20 | 40/40 | 20/20 | 0/20 |

## Correct answers per variant

| Variant | Group | clusterdiff default (square 4, strip 1) | clusterdiff strip 2 | clusterdiff strip 3 | clusterdiff strip 1, shift 1 | clusterdiff strip 2, shift 1 | clusterdiff strip 3, shift 1 | clusterdiff group 20 px, shift 1 | clusterdiff group 40 px, shift 1 | clusterdiff group 20 px, 4 neighbours, shift 1 | clusterdiff strip 4, shift 1 | clusterdiff strip 1, shift 1, grey 120 | clusterdiff strip 1, shift 1, grey 255 | clusterdiff strip 4, shift 1, grey 255 | pixelmatch maxDiffPixels=0 | pixelmatch maxDiffPixels=100 | pixelmatch maxDiffPixels=500 | pixelmatch maxDiffPixels=2000 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| regression: value +2% | core | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 | 9/20 | 0/20 |
| regression: tick label changed | core | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 | 0/20 | 0/20 | 0/20 | 20/20 | 0/20 | 0/20 | 0/20 |
| regression: legend moved | core | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 | 0/20 |
| regression: series colour changed | core | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 | 10/20 |
| regression: missing marker | core | 10/10 | 10/10 | 9/10 | 10/10 | 10/10 | 9/10 | 10/10 | 10/10 | 10/10 | 9/10 | 10/10 | 10/10 | 9/10 | 10/10 | 0/10 | 0/10 | 0/10 |
| regression: missing grid line | thin line | 20/20 | 0/20 | 0/20 | 20/20 | 0/20 | 0/20 | 20/20 | 20/20 | 20/20 | 0/20 | 0/20 | 0/20 | 0/20 | 0/20 | 0/20 | 0/20 | 0/20 |
| noise: font hinting off | text | 0/20 | 0/20 | 0/20 | 0/20 | 0/20 | 0/20 | 0/20 | 0/20 | 0/20 | 0/20 | 0/20 | 19/20 | 20/20 | 0/20 | 0/20 | 0/20 | 20/20 |
| noise: pixel snapping off | anti-aliasing | 0/20 | 0/20 | 18/20 | 0/20 | 0/20 | 19/20 | 0/20 | 0/20 | 0/20 | 20/20 | 0/20 | 0/20 | 20/20 | 0/20 | 0/20 | 0/20 | 20/20 |
| noise: plot shifted 0.3 px | anti-aliasing | 0/20 | 0/20 | 16/20 | 0/20 | 0/20 | 17/20 | 0/20 | 0/20 | 0/20 | 20/20 | 8/20 | 8/20 | 20/20 | 0/20 | 0/20 | 10/20 | 20/20 |
| noise: whole image shifted 1 px | whole-image shift | 0/20 | 0/20 | 0/20 | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 | 0/20 | 0/20 | 0/20 | 0/20 |
