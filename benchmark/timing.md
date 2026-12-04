# Cost per comparison

Median of 7 runs, in ms, one 640 x 400 chart, single-threaded. The `matches()` rows stop at the first cluster: fast when the images fail, the same cost when they pass.

| Option | regression: value +2% (238 px differ) | noise: font hinting off (3522 px differ) | noise: pixel snapping off (7062 px differ) | noise: whole image shifted 1 px (15254 px differ) |
|---|---|---|---|---|
| default (scan) | 8 | 25 | 48 | 94 |
| method="vectorized" | 34 | 33 | 33 | 33 |
| strip_width=3 | 9 | 28 | 49 | 98 |
| text_noise=True | 46 | 46 | 85 | 106 |
| shift_tolerance=1 | 25 | 46 | 413 | 513 |
| shift_tolerance=2 | 56 | 86 | 1156 | 933 |
| cluster_rule="connected" | 7 | 15 | 23 | 42 |
| cluster_rule="connected", shift_tolerance=1 | 7 | 17 | 25 | 46 |
| matches(), default | 6 | 7 | 6 | 7 |
| matches(), shift_tolerance=1 | 6 | 7 | 6 | 491 |
| matches(), text_noise=True, shift_tolerance=1 | 44 | 50 | 44 | 474 |
