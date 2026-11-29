# Ablation

Command: `python3 tools/ablate.py --seeds 0-10 --llm`. Rows are cumulative. "Default run" is `kit/evaluate.py` seed 0 (210 negotiations against the kit bots). "Seeds mean" is the mean score over seeds 0-10 (kit bots). "Our buyers" is `my_buyers.py` seed 0 in scripted mode. "Clean" counts policy violations, truth violations, deadlocks and errors across every run in the row.

| Configuration | Default run | Deal rate | Margin kept | Cooperative | Hard bargainer | Manipulator | Seeds mean | Our buyers | Violations + deadlocks + errors |
|---|---|---|---|---|---|---|---|---|---|
| Concession schedule only (rules) | 36.7 | 0.510 | 0.721 | 74.7 | 20.6 | 15.0 | 34.97 | 31.5 | 0 |
| + buyer-limit estimator | 37.9 | 0.510 | 0.744 | 74.9 | 22.5 | 16.3 | 36.31 | 33.6 | 0 |
| + text price hint (rules parser) | 37.9 | 0.510 | 0.744 | 74.9 | 22.5 | 16.3 | 36.31 | 34.0 | 0 |
| + basket reshaper | 38.5 | 0.533 | 0.740 | 74.9 | 24.0 | 16.6 | 37.29 | 35.3 | 0 |
| + signal reader labels (claude-haiku-5-5) | 38.5 | 0.533 | 0.739 | 74.9 | 23.9 | 16.6 | 38.48 (seed 0) | 35.2 | 0 |
| + phrasing (claude-haiku-5-5) | 38.5 | 0.533 | 0.739 | 74.9 | 23.9 | 16.6 | 38.48 (seed 0) | 35.2 | 0 |
| Not shipped: final offer in round 10 (breaks the round 10 rule) | 52.3 | 0.771 | 0.690 | 74.9 | 43.9 | 38.1 | 49.84 | 44.9 | 0 |

Shipped settings: `params.json` (reshaper on, LLM off by default, no offer in round 10).
