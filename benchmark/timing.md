# Cost per comparison

Median of 7 runs, in ms, one 640 x 400 chart, single-threaded. The `matches()` rows stop at the first cluster: fast when the images fail, the same cost when they pass.

| Option | regression: value +2% (238 px differ) | noise: font hinting off (2586 px differ) | noise: pixel snapping off (7062 px differ) | noise: whole image shifted 1 px (13984 px differ) |
|---|---|---|---|---|
| default (scan) | 8 | 21 | 48 | 86 |
| method="vectorized" | 32 | 33 | 31 | 33 |
| strip_width=3 | 9 | 22 | 48 | 88 |
| text_noise=True | 44 | 46 | 85 | 105 |
| shift_tolerance=1 | 25 | 36 | 410 | 478 |
| shift_tolerance=2 | 55 | 65 | 1151 | 894 |
| cluster_rule="connected" | 7 | 13 | 23 | 39 |
| cluster_rule="connected", shift_tolerance=1 | 7 | 14 | 25 | 41 |
| matches(), default | 6 | 7 | 6 | 7 |
| matches(), shift_tolerance=1 | 6 | 8 | 6 | 475 |
| matches(), text_noise=True, shift_tolerance=1 | 42 | 50 | 42 | 459 |
