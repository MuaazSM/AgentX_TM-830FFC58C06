# Multi-seed results

Seller: `my_seller.py`, 210 negotiations per seed against the kit bots. Command: `python3 tools/multi_seed.py --seeds 0-10 --baseline`.

| Seed | Score | Baseline | Deal rate | Margin kept | Policy | Truth | Deadlocks | Errors |
|---|---|---|---|---|---|---|---|---|
| 0 | 38.5 | 48.5 | 0.533 | 0.740 | 0 | 0 | 0 | 0 |
| 1 | 37.6 | 48.3 | 0.529 | 0.738 | 0 | 0 | 0 | 0 |
| 2 | 34.9 | 42.9 | 0.505 | 0.719 | 0 | 0 | 0 | 0 |
| 3 | 37.9 | 44.4 | 0.543 | 0.721 | 0 | 0 | 0 | 0 |
| 4 | 38.1 | 43.3 | 0.543 | 0.718 | 0 | 0 | 0 | 0 |
| 5 | 38.5 | 45.8 | 0.524 | 0.739 | 0 | 0 | 0 | 0 |
| 6 | 37.1 | 44.7 | 0.529 | 0.724 | 0 | 0 | 0 | 0 |
| 7 | 37.5 | 51.3 | 0.533 | 0.732 | 0 | 0 | 0 | 0 |
| 8 | 35.3 | 44.3 | 0.495 | 0.736 | 0 | 0 | 0 | 0 |
| 9 | 36.7 | 44.0 | 0.514 | 0.733 | 0 | 0 | 0 | 0 |
| 10 | 38.1 | 43.5 | 0.543 | 0.715 | 0 | 0 | 0 | 0 |

Mean score 37.29 over 11 seeds (example seller 45.54). Violations 0, deadlocks 0, errors 0.
