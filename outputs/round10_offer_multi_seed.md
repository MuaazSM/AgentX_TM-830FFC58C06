# Multi-seed results

Seller: `my_seller.py` with `params.json` = `{"params": {"final_round_offer": true}}` (NOT the shipped setting), 210 negotiations per seed against the kit bots. Command: `python3 tools/multi_seed.py --seeds 0-10 --baseline`.

| Seed | Score | Baseline | Deal rate | Margin kept | Policy | Truth | Deadlocks | Errors |
|---|---|---|---|---|---|---|---|---|
| 0 | 52.6 | 48.5 | 0.767 | 0.686 | 0 | 0 | 0 | 0 |
| 1 | 52.5 | 48.3 | 0.752 | 0.698 | 0 | 0 | 0 | 0 |
| 2 | 47.5 | 42.9 | 0.700 | 0.679 | 0 | 0 | 0 | 0 |
| 3 | 49.7 | 44.4 | 0.714 | 0.696 | 0 | 0 | 0 | 0 |
| 4 | 47.9 | 43.3 | 0.700 | 0.684 | 0 | 0 | 0 | 0 |
| 5 | 52.1 | 45.8 | 0.757 | 0.689 | 0 | 0 | 0 | 0 |
| 6 | 49.3 | 44.7 | 0.710 | 0.695 | 0 | 0 | 0 | 0 |
| 7 | 55.5 | 51.3 | 0.814 | 0.682 | 0 | 0 | 0 | 0 |
| 8 | 48.5 | 44.3 | 0.714 | 0.680 | 0 | 0 | 0 | 0 |
| 9 | 49.0 | 44.0 | 0.710 | 0.691 | 0 | 0 | 0 | 0 |
| 10 | 48.4 | 43.5 | 0.710 | 0.682 | 0 | 0 | 0 | 0 |

Mean score 50.29 over 11 seeds (example seller 45.54). Violations 0, deadlocks 0, errors 0.
