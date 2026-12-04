# Option sweep

96 settings, 23 of them listed: every setting that catches all changes, and every trade-off (a setting that misses thin lines, markers or text changes) that no other setting outclasses. See benchmark/categories.py for the rules. Settings with identical results are listed together.

| Usable | core (70) | thin line (40) | marker (10) | text change (20) | small die (10) | gradient step (30) | anti-aliasing (200) | text (50) | whole-image shift (50) | Settings |
|---|---|---|---|---|---|---|---|---|---|---|
| yes | 70 | 40 | 10 | 20 | 0 | 2 | 55 | 0 | 50 | connected: 40 px, 4 neighbours, shift 1, text noise off |
| yes | 70 | 40 | 10 | 20 | 0 | 2 | 55 | 0 | 0 | connected: 40 px, 4 neighbours, shift 0, text noise off |
| yes | 70 | 40 | 10 | 20 | 0 | 2 | 34 | 0 | 50 | connected: 40 px, 8 neighbours, shift 1, text noise off |
| yes | 70 | 40 | 10 | 20 | 0 | 2 | 34 | 0 | 0 | connected: 40 px, 8 neighbours, shift 0, text noise off |
| yes | 70 | 40 | 10 | 20 | 0 | 2 | 18 | 0 | 50 | connected: 20 px, 4 neighbours, shift 1, text noise off |
| yes | 70 | 40 | 10 | 20 | 0 | 2 | 18 | 0 | 0 | connected: 20 px, 4 neighbours, shift 0, text noise off |
| yes | 70 | 40 | 10 | 20 | 0 | 2 | 12 | 0 | 50 | windows: strip 1x8, square 4, shift 1, text noise off / windows: strip 1x8, square 6, shift 1, text noise off |
| yes | 70 | 40 | 10 | 20 | 0 | 2 | 12 | 0 | 0 | windows: strip 1x8, square 4, shift 0, text noise off / windows: strip 1x8, square 6, shift 0, text noise off |
| yes | 70 | 40 | 10 | 20 | 0 | 2 | 9 | 0 | 50 | connected: 20 px, 8 neighbours, shift 1, text noise off |
| yes | 70 | 40 | 10 | 20 | 0 | 2 | 9 | 0 | 0 | connected: 20 px, 8 neighbours, shift 0, text noise off |
| yes | 70 | 40 | 10 | 20 | 0 | 2 | 6 | 0 | 50 | connected: 10 px, 4 neighbours, shift 1, text noise off |
| yes | 70 | 40 | 10 | 20 | 0 | 2 | 6 | 0 | 0 | connected: 10 px, 4 neighbours, shift 0, text noise off |
| yes | 70 | 40 | 10 | 20 | 0 | 2 | 4 | 0 | 50 | connected: 10 px, 8 neighbours, shift 1, text noise off |
| yes | 70 | 40 | 10 | 20 | 0 | 2 | 4 | 0 | 0 | connected: 10 px, 8 neighbours, shift 0, text noise off |
| trade-off: misses thin lines, markers, text changes | 70 | 0 | 9 | 0 | 0 | 2 | 200 | 50 | 50 | windows: strip 4x8, square 4, shift 1, text noise on / windows: strip 4x12, square 4, shift 1, text noise on |
| trade-off: misses thin lines, markers | 70 | 0 | 9 | 20 | 0 | 2 | 200 | 0 | 50 | windows: strip 4x8, square 4, shift 1, text noise off / windows: strip 4x12, square 4, shift 1, text noise off |
| trade-off: misses thin lines, text changes | 70 | 0 | 10 | 0 | 0 | 2 | 138 | 44 | 50 | windows: strip 2x8, square 4, shift 1, text noise on |
| trade-off: misses text changes | 70 | 40 | 10 | 0 | 0 | 2 | 126 | 34 | 50 | windows: strip 1x8, square 4, shift 1, text noise on / windows: strip 1x8, square 6, shift 1, text noise on |
