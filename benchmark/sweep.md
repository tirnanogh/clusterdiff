# Option sweep

96 settings, 32 of them usable (see benchmark/categories.py for the rules). Settings with identical results are listed together.

| Usable | core (80) | thin line (40) | text change (20) | small die (10) | gradient step (30) | anti-aliasing (200) | text (50) | whole-image shift (50) | Settings |
|---|---|---|---|---|---|---|---|---|---|
| yes | 80 | 40 | 20 | 0 | 2 | 55 | 0 | 50 | connected: 40 px, 4 neighbours, shift 1, text noise off |
| yes | 80 | 40 | 20 | 0 | 2 | 55 | 0 | 0 | connected: 40 px, 4 neighbours, shift 0, text noise off |
| yes | 80 | 40 | 20 | 0 | 2 | 34 | 0 | 50 | connected: 40 px, 8 neighbours, shift 1, text noise off |
| yes | 80 | 40 | 20 | 0 | 2 | 34 | 0 | 0 | connected: 40 px, 8 neighbours, shift 0, text noise off |
| yes | 80 | 40 | 20 | 0 | 2 | 18 | 0 | 50 | connected: 20 px, 4 neighbours, shift 1, text noise off |
| yes | 80 | 40 | 20 | 0 | 2 | 18 | 0 | 0 | connected: 20 px, 4 neighbours, shift 0, text noise off |
| yes | 80 | 40 | 20 | 0 | 2 | 12 | 0 | 50 | windows: strip 1x8, square 4, shift 1, text noise off / windows: strip 1x8, square 6, shift 1, text noise off |
| yes | 80 | 40 | 20 | 0 | 2 | 12 | 0 | 0 | windows: strip 1x8, square 4, shift 0, text noise off / windows: strip 1x8, square 6, shift 0, text noise off |
| yes | 80 | 40 | 20 | 0 | 2 | 9 | 0 | 50 | connected: 20 px, 8 neighbours, shift 1, text noise off |
| yes | 80 | 40 | 20 | 0 | 2 | 9 | 0 | 0 | connected: 20 px, 8 neighbours, shift 0, text noise off |
| yes | 80 | 40 | 20 | 0 | 2 | 6 | 0 | 50 | connected: 10 px, 4 neighbours, shift 1, text noise off |
| yes | 80 | 40 | 20 | 0 | 2 | 6 | 0 | 0 | connected: 10 px, 4 neighbours, shift 0, text noise off |
| yes | 80 | 40 | 20 | 0 | 2 | 4 | 0 | 50 | connected: 10 px, 8 neighbours, shift 1, text noise off |
| yes | 80 | 40 | 20 | 0 | 2 | 4 | 0 | 0 | connected: 10 px, 8 neighbours, shift 0, text noise off |
| text only: misses text changes | 80 | 40 | 0 | 0 | 2 | 126 | 34 | 50 | windows: strip 1x8, square 4, shift 1, text noise on / windows: strip 1x8, square 6, shift 1, text noise on |
| text only: misses text changes | 80 | 40 | 0 | 0 | 2 | 100 | 24 | 50 | connected: 40 px, 8 neighbours, shift 1, text noise on / connected: 40 px, 4 neighbours, shift 1, text noise on |
| text only: misses text changes | 80 | 40 | 0 | 0 | 2 | 100 | 14 | 50 | connected: 10 px, 8 neighbours, shift 1, text noise on / connected: 10 px, 4 neighbours, shift 1, text noise on / connected: 20 px, 8 neighbours, shift 1, text noise on / and 1 more |
| text only: misses text changes | 80 | 40 | 0 | 0 | 2 | 100 | 10 | 0 | connected: 40 px, 8 neighbours, shift 0, text noise on / connected: 40 px, 4 neighbours, shift 0, text noise on |
| text only: misses text changes | 80 | 40 | 0 | 0 | 2 | 100 | 0 | 0 | windows: strip 1x8, square 4, shift 0, text noise on / windows: strip 1x8, square 6, shift 0, text noise on / connected: 10 px, 8 neighbours, shift 0, text noise on / and 3 more |
