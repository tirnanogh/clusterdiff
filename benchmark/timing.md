# Cost per comparison

Median of 7 runs, in ms, one 640 x 400 chart, single-threaded.

| Option | regression: value +2% (238 px differ) | noise: font hinting off (2586 px differ) | noise: pixel snapping off (7062 px differ) | noise: whole image shifted 1 px (13984 px differ) |
|---|---|---|---|---|
| default (scan) | 8 | 20 | 48 | 86 |
| method="vectorized" | 31 | 31 | 32 | 32 |
| strip_width=3 | 8 | 22 | 49 | 88 |
| text_noise=True | 44 | 45 | 84 | 103 |
| shift_tolerance=1 | 24 | 35 | 408 | 484 |
| shift_tolerance=2 | 56 | 65 | 1159 | 902 |
| cluster_rule="connected" | 7 | 12 | 22 | 38 |
| cluster_rule="connected", shift_tolerance=1 | 7 | 14 | 24 | 40 |
