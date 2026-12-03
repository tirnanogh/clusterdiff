# Benchmark results

20 generated charts (bars, lines), 80 noise pairs, 110 regression pairs.

## Summary

A method is only usable if it catches every regression; noise tolerance comes second.

| Method | Regressions caught (must be all) | Noise passed |
|---|---|---|
| clusterdiff default (square 4, strip 1) | **all** | 0/80 |
| clusterdiff strip 2 | 90/110 | 0/80 |
| clusterdiff strip 3 | 89/110 | 34/80 |
| clusterdiff strip 1, shift 1 | **all** | 20/80 |
| clusterdiff strip 2, shift 1 | 90/110 | 20/80 |
| clusterdiff strip 3, shift 1 | 89/110 | 56/80 |
| clusterdiff group 20 px, shift 1 | **all** | 20/80 |
| clusterdiff group 40 px, shift 1 | **all** | 20/80 |
| clusterdiff group 20 px, 4 neighbours, shift 1 | **all** | 20/80 |
| pixelmatch maxDiffPixels=0 | 90/110 | 0/80 |
| pixelmatch maxDiffPixels=100 | 60/110 | 0/80 |
| pixelmatch maxDiffPixels=500 | 49/110 | 10/80 |
| pixelmatch maxDiffPixels=2000 | 10/110 | 60/80 |

## Correct answers per variant

| Variant | clusterdiff default (square 4, strip 1) | clusterdiff strip 2 | clusterdiff strip 3 | clusterdiff strip 1, shift 1 | clusterdiff strip 2, shift 1 | clusterdiff strip 3, shift 1 | clusterdiff group 20 px, shift 1 | clusterdiff group 40 px, shift 1 | clusterdiff group 20 px, 4 neighbours, shift 1 | pixelmatch maxDiffPixels=0 | pixelmatch maxDiffPixels=100 | pixelmatch maxDiffPixels=500 | pixelmatch maxDiffPixels=2000 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| regression: value +2% | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 | 9/20 | 0/20 |
| regression: tick label changed | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 | 0/20 | 0/20 | 0/20 |
| regression: legend moved | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 | 0/20 |
| regression: series colour changed | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 | 10/20 |
| regression: missing marker | 10/10 | 10/10 | 9/10 | 10/10 | 10/10 | 9/10 | 10/10 | 10/10 | 10/10 | 10/10 | 0/10 | 0/10 | 0/10 |
| regression: missing grid line | 20/20 | 0/20 | 0/20 | 20/20 | 0/20 | 0/20 | 20/20 | 20/20 | 20/20 | 0/20 | 0/20 | 0/20 | 0/20 |
| noise: font hinting off | 0/20 | 0/20 | 0/20 | 0/20 | 0/20 | 0/20 | 0/20 | 0/20 | 0/20 | 0/20 | 0/20 | 0/20 | 20/20 |
| noise: pixel snapping off | 0/20 | 0/20 | 18/20 | 0/20 | 0/20 | 19/20 | 0/20 | 0/20 | 0/20 | 0/20 | 0/20 | 0/20 | 20/20 |
| noise: plot shifted 0.3 px | 0/20 | 0/20 | 16/20 | 0/20 | 0/20 | 17/20 | 0/20 | 0/20 | 0/20 | 0/20 | 0/20 | 10/20 | 20/20 |
| noise: whole image shifted 1 px | 0/20 | 0/20 | 0/20 | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 | 0/20 | 0/20 | 0/20 | 0/20 |
