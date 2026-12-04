# Text jitter and the amount of text

Images of 5, 10, 20, 40, 80 labels, about half of them moved by up to the jitter. 20 images per cell, all noise: each cell counts the images that matched.

## Jitter 0.2 px

| Labels | Pixels that differ (mean) | pixel budget 19 | RMS 0.89 | SSIM 0.99993 | clusterdiff default | clusterdiff strip 3 | clusterdiff connected, 10 px, 4 neighbours | clusterdiff connected, 40 px, 4 neighbours | clusterdiff text_noise |
|---|---|---|---|---|---|---|---|---|---|
| 5 | 283 | 0 | 4 | 2 | 10 | 20 | 1 | 20 | 20 |
| 10 | 576 | 0 | 1 | 0 | 3 | 20 | 1 | 20 | 20 |
| 20 | 1124 | 0 | 0 | 0 | 0 | 20 | 0 | 19 | 20 |
| 40 | 2140 | 0 | 0 | 0 | 0 | 20 | 0 | 19 | 20 |
| 80 | 4159 | 0 | 0 | 0 | 0 | 20 | 0 | 18 | 20 |

## Jitter 0.5 px

| Labels | Pixels that differ (mean) | pixel budget 19 | RMS 0.89 | SSIM 0.99993 | clusterdiff default | clusterdiff strip 3 | clusterdiff connected, 10 px, 4 neighbours | clusterdiff connected, 40 px, 4 neighbours | clusterdiff text_noise |
|---|---|---|---|---|---|---|---|---|---|
| 5 | 537 | 0 | 0 | 0 | 3 | 16 | 0 | 13 | 20 |
| 10 | 1092 | 0 | 0 | 0 | 0 | 15 | 0 | 6 | 20 |
| 20 | 2171 | 0 | 0 | 0 | 0 | 12 | 0 | 3 | 20 |
| 40 | 4140 | 0 | 0 | 0 | 0 | 9 | 0 | 1 | 18 |
| 80 | 8071 | 0 | 0 | 0 | 0 | 4 | 0 | 0 | 16 |
