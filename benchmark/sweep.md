# Option sweep

104 settings, 20 of them listed: every setting that catches all changes, and every trade-off (a setting that misses thin lines, markers or text changes) that no other setting outclasses. See benchmark/categories.py for the rules. Settings with identical results are listed together.

| Usable | core (70) | thin line (40) | marker (10) | text change (80) | small die (10) | gradient step (30) | anti-aliasing (200) | text (50) | whole-image shift (50) | Settings |
|---|---|---|---|---|---|---|---|---|---|---|
| yes | 70 | 40 | 10 | 80 | 0 | 2 | 6 | 0 | 50 | connected: 10 px, 4 neighbours, shift 1, text noise off |
| yes | 70 | 40 | 10 | 80 | 0 | 2 | 6 | 0 | 0 | connected: 10 px, 4 neighbours, shift 0, text noise off |
| yes | 70 | 40 | 10 | 80 | 0 | 2 | 4 | 0 | 50 | connected: 10 px, 8 neighbours, shift 1, text noise off |
| yes | 70 | 40 | 10 | 80 | 0 | 2 | 4 | 0 | 0 | connected: 10 px, 8 neighbours, shift 0, text noise off |
| trade-off: misses thin lines, markers, text changes | 70 | 0 | 9 | 0 | 0 | 2 | 200 | 50 | 50 | windows: strip 4x8, square 4, shift 1, text noise on / windows: strip 4x12, square 4, shift 1, text noise on |
| trade-off: misses thin lines, markers, text changes | 70 | 0 | 2 | 2 | 0 | 2 | 200 | 40 | 50 | windows: strip 4x8, square 6, shift 1, text noise off |
| trade-off: misses thin lines, markers, text changes | 70 | 0 | 9 | 26 | 0 | 2 | 198 | 0 | 50 | windows: strip 4x8, square 4, shift 1, text noise off / windows: strip 4x12, square 4, shift 1, text noise off |
| trade-off: misses thin lines, text changes | 70 | 0 | 10 | 0 | 0 | 2 | 138 | 44 | 50 | windows: strip 2x8, square 4, shift 1, text noise on |
| trade-off: misses text changes | 70 | 40 | 10 | 0 | 0 | 2 | 126 | 20 | 50 | windows: strip 1x8, square 4, shift 1, text noise on / windows: strip 1x8, square 6, shift 1, text noise on |
| trade-off: misses thin lines, markers, text changes | 70 | 39 | 3 | 0 | 0 | 2 | 120 | 24 | 50 | connected: 80 px, 4 neighbours, shift 1, text noise on |
| trade-off: misses text changes | 70 | 40 | 10 | 0 | 0 | 2 | 100 | 24 | 50 | connected: 40 px, 8 neighbours, shift 1, text noise on / connected: 40 px, 4 neighbours, shift 1, text noise on |
| trade-off: misses text changes | 70 | 40 | 10 | 48 | 0 | 2 | 53 | 0 | 50 | connected: 40 px, 4 neighbours, shift 1, text noise off |
| trade-off: misses text changes | 70 | 40 | 10 | 60 | 0 | 2 | 44 | 0 | 50 | connected: 30 px, 4 neighbours, shift 1, text noise off |
| trade-off: misses text changes | 70 | 40 | 10 | 64 | 0 | 2 | 19 | 0 | 50 | connected: 30 px, 8 neighbours, shift 1, text noise off |
| trade-off: misses text changes | 70 | 40 | 10 | 74 | 0 | 2 | 15 | 0 | 50 | connected: 20 px, 4 neighbours, shift 1, text noise off |
| trade-off: misses text changes | 70 | 40 | 10 | 78 | 0 | 2 | 7 | 0 | 50 | connected: 20 px, 8 neighbours, shift 1, text noise off |
