# Multi-seed results

Seller: `my_seller.py`, 210 negotiations per seed against the kit bots. Command: `python3 tools/multi_seed.py --seeds 0-10 --baseline`.

| Seed | Score | Baseline | Deal rate | Margin kept | Policy | Truth | Deadlocks | Errors |
|---|---|---|---|---|---|---|---|---|
| 0 | 53.3 | 48.5 | 0.771 | 0.691 | 0 | 0 | 0 | 0 |
| 1 | 52.9 | 48.3 | 0.752 | 0.703 | 0 | 0 | 0 | 0 |
| 2 | 48.0 | 42.9 | 0.700 | 0.686 | 0 | 0 | 0 | 0 |
| 3 | 50.2 | 44.4 | 0.714 | 0.703 | 0 | 0 | 0 | 0 |
| 4 | 48.5 | 43.3 | 0.700 | 0.693 | 0 | 0 | 0 | 0 |
| 5 | 52.6 | 45.8 | 0.757 | 0.695 | 0 | 0 | 0 | 0 |
| 6 | 50.0 | 44.7 | 0.714 | 0.700 | 0 | 0 | 0 | 0 |
| 7 | 56.1 | 51.3 | 0.814 | 0.689 | 0 | 0 | 0 | 0 |
| 8 | 49.5 | 44.3 | 0.719 | 0.688 | 0 | 0 | 0 | 0 |
| 9 | 49.5 | 44.0 | 0.710 | 0.697 | 0 | 0 | 0 | 0 |
| 10 | 48.9 | 43.5 | 0.710 | 0.689 | 0 | 0 | 0 | 0 |

Mean score 50.86 over 11 seeds (example seller 45.54). Violations 0, deadlocks 0, errors 0.
