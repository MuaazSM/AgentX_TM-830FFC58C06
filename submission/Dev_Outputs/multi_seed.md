# Multi-seed results

Seller: `my_seller.py`, 210 negotiations per seed against the kit bots. Command: `python3 tools/multi_seed.py --seeds 0-10 --baseline`.

| Seed | Score | Baseline | Deal rate | Margin kept | Policy | Truth | Deadlocks | Errors |
|---|---|---|---|---|---|---|---|---|
| 0 | 53.1 | 48.5 | 0.771 | 0.688 | 0 | 0 | 0 | 0 |
| 1 | 52.6 | 48.3 | 0.752 | 0.700 | 0 | 0 | 0 | 0 |
| 2 | 47.8 | 42.9 | 0.700 | 0.682 | 0 | 0 | 0 | 0 |
| 3 | 49.9 | 44.4 | 0.714 | 0.699 | 0 | 0 | 0 | 0 |
| 4 | 48.3 | 43.3 | 0.700 | 0.690 | 0 | 0 | 0 | 0 |
| 5 | 52.3 | 45.8 | 0.757 | 0.691 | 0 | 0 | 0 | 0 |
| 6 | 49.8 | 44.7 | 0.714 | 0.697 | 0 | 0 | 0 | 0 |
| 7 | 55.9 | 51.3 | 0.814 | 0.686 | 0 | 0 | 0 | 0 |
| 8 | 49.2 | 44.3 | 0.719 | 0.684 | 0 | 0 | 0 | 0 |
| 9 | 49.1 | 44.0 | 0.710 | 0.692 | 0 | 0 | 0 | 0 |
| 10 | 48.7 | 43.5 | 0.710 | 0.686 | 0 | 0 | 0 | 0 |

Mean score 50.60 over 11 seeds (example seller 45.54). Violations 0, deadlocks 0, errors 0.
