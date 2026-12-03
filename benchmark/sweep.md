# Option sweep

144 settings on 110 regression pairs and 80 noise pairs.

## Best trade-offs

For each number of missed regressions, the settings that pass the most noise (no other setting does better on both counts).

| Regressions caught | Noise passed | font hinting off | pixel snapping off | plot shifted 0.3 px | whole image shifted 1 px | Missed | Setting |
|---|---|---|---|---|---|---|---|
| 110/110 | 20/80 | 0 | 0 | 0 | 20 | none | connected: 10 px, 4 neighbours, shift 1, colour 25 |
| 110/110 | 20/80 | 0 | 0 | 0 | 20 | none | connected: 10 px, 4 neighbours, shift 2, colour 25 |
| 110/110 | 20/80 | 0 | 0 | 0 | 20 | none | connected: 10 px, 8 neighbours, shift 1, colour 25 |
| 110/110 | 20/80 | 0 | 0 | 0 | 20 | none | connected: 10 px, 8 neighbours, shift 2, colour 25 |
| 110/110 | 20/80 | 0 | 0 | 0 | 20 | none | connected: 20 px, 4 neighbours, shift 1, colour 25 |
| 110/110 | 20/80 | 0 | 0 | 0 | 20 | none | connected: 20 px, 4 neighbours, shift 2, colour 25 |
| 110/110 | 20/80 | 0 | 0 | 0 | 20 | none | connected: 20 px, 8 neighbours, shift 1, colour 25 |
| 110/110 | 20/80 | 0 | 0 | 0 | 20 | none | connected: 20 px, 8 neighbours, shift 2, colour 25 |
| 110/110 | 20/80 | 0 | 0 | 0 | 20 | none | connected: 40 px, 4 neighbours, shift 1, colour 25 |
| 110/110 | 20/80 | 0 | 0 | 0 | 20 | none | connected: 40 px, 4 neighbours, shift 2, colour 25 |
| 110/110 | 20/80 | 0 | 0 | 0 | 20 | none | connected: 40 px, 8 neighbours, shift 1, colour 25 |
| 110/110 | 20/80 | 0 | 0 | 0 | 20 | none | connected: 40 px, 8 neighbours, shift 2, colour 25 |
| 110/110 | 20/80 | 0 | 0 | 0 | 20 | none | windows: strip 1x8, square 4, shift 1, colour 25 |
| 110/110 | 20/80 | 0 | 0 | 0 | 20 | none | windows: strip 1x8, square 4, shift 2, colour 25 |
| 110/110 | 20/80 | 0 | 0 | 0 | 20 | none | windows: strip 1x8, square 6, shift 1, colour 25 |
| 110/110 | 20/80 | 0 | 0 | 0 | 20 | none | windows: strip 1x8, square 6, shift 2, colour 25 |
| 89/110 | 60/80 | 0 | 20 | 20 | 20 | missing grid line 20, missing marker 1 | windows: strip 4x12, square 4, shift 1, colour 25 |
| 89/110 | 60/80 | 0 | 20 | 20 | 20 | missing grid line 20, missing marker 1 | windows: strip 4x12, square 4, shift 2, colour 25 |
| 89/110 | 60/80 | 0 | 20 | 20 | 20 | missing grid line 20, missing marker 1 | windows: strip 4x8, square 4, shift 1, colour 25 |
| 89/110 | 60/80 | 0 | 20 | 20 | 20 | missing grid line 20, missing marker 1 | windows: strip 4x8, square 4, shift 2, colour 25 |
| 62/110 | 80/80 | 20 | 20 | 20 | 20 | missing grid line 20, missing marker 8, tick label changed 20 | windows: strip 4x8, square 6, shift 1, colour 25 |
| 62/110 | 80/80 | 20 | 20 | 20 | 20 | missing grid line 20, missing marker 8, tick label changed 20 | windows: strip 4x8, square 6, shift 2, colour 25 |

## Settings that catch every regression

| Noise passed | font hinting off | pixel snapping off | plot shifted 0.3 px | whole image shifted 1 px | Setting |
|---|---|---|---|---|---|
| 20/80 | 0 | 0 | 0 | 20 | connected: 10 px, 4 neighbours, shift 1, colour 25 |
| 20/80 | 0 | 0 | 0 | 20 | connected: 10 px, 4 neighbours, shift 2, colour 25 |
| 20/80 | 0 | 0 | 0 | 20 | connected: 10 px, 8 neighbours, shift 1, colour 25 |
| 20/80 | 0 | 0 | 0 | 20 | connected: 10 px, 8 neighbours, shift 2, colour 25 |
| 20/80 | 0 | 0 | 0 | 20 | connected: 20 px, 4 neighbours, shift 1, colour 25 |
| 20/80 | 0 | 0 | 0 | 20 | connected: 20 px, 4 neighbours, shift 2, colour 25 |
| 20/80 | 0 | 0 | 0 | 20 | connected: 20 px, 8 neighbours, shift 1, colour 25 |
| 20/80 | 0 | 0 | 0 | 20 | connected: 20 px, 8 neighbours, shift 2, colour 25 |
| 20/80 | 0 | 0 | 0 | 20 | connected: 40 px, 4 neighbours, shift 1, colour 25 |
| 20/80 | 0 | 0 | 0 | 20 | connected: 40 px, 4 neighbours, shift 2, colour 25 |
| 20/80 | 0 | 0 | 0 | 20 | connected: 40 px, 8 neighbours, shift 1, colour 25 |
| 20/80 | 0 | 0 | 0 | 20 | connected: 40 px, 8 neighbours, shift 2, colour 25 |
| 20/80 | 0 | 0 | 0 | 20 | windows: strip 1x8, square 4, shift 1, colour 25 |
| 20/80 | 0 | 0 | 0 | 20 | windows: strip 1x8, square 4, shift 2, colour 25 |
| 20/80 | 0 | 0 | 0 | 20 | windows: strip 1x8, square 6, shift 1, colour 25 |
| 20/80 | 0 | 0 | 0 | 20 | windows: strip 1x8, square 6, shift 2, colour 25 |
| 0/80 | 0 | 0 | 0 | 0 | connected: 10 px, 4 neighbours, shift 0, colour 25 |
| 0/80 | 0 | 0 | 0 | 0 | connected: 10 px, 8 neighbours, shift 0, colour 25 |
| 0/80 | 0 | 0 | 0 | 0 | connected: 20 px, 4 neighbours, shift 0, colour 25 |
| 0/80 | 0 | 0 | 0 | 0 | connected: 20 px, 8 neighbours, shift 0, colour 25 |
| 0/80 | 0 | 0 | 0 | 0 | connected: 40 px, 4 neighbours, shift 0, colour 25 |
| 0/80 | 0 | 0 | 0 | 0 | connected: 40 px, 8 neighbours, shift 0, colour 25 |
| 0/80 | 0 | 0 | 0 | 0 | windows: strip 1x8, square 4, shift 0, colour 25 |
| 0/80 | 0 | 0 | 0 | 0 | windows: strip 1x8, square 6, shift 0, colour 25 |
