# Ablation

Command: `python3 tools/ablate.py --seeds 0-10 --llm`. The first four rows are cumulative; the rows after them each add one thing to the shipped row. "Default run" is `kit/evaluate.py` seed 0 (210 negotiations against the kit bots). "Seeds mean" is the mean score over seeds 0-10 (kit bots). "Our buyers" is `my_buyers.py` seed 0 in scripted mode (same decisions as the LLM buyers, no API call). "Violations + errors" counts policy and truth violations and seller errors across every run in the row; "Deadlocks" is the default run, then every run in the row.

| Configuration | Default run | Deal rate | Margin kept | Cooperative | Hard bargainer | Manipulator | Seeds mean | Our buyers | Violations + errors | Deadlocks |
|---|---|---|---|---|---|---|---|---|---|---|
| Concession schedule only (rules; round 10: accept or walk) | 35.5 | 0.476 | 0.746 | 73.8 | 21.6 | 11.2 | 34.17 | 31.6 | 0 | 0 (0) |
| + buyer-limit estimator | 37.3 | 0.500 | 0.747 | 74.9 | 21.8 | 15.4 | 35.14 | 34.0 | 0 | 0 (0) |
| + text price hint (rules parser) | 37.3 | 0.500 | 0.747 | 74.9 | 21.8 | 15.4 | 35.14 | 34.0 | 0 | 0 (0) |
| + final offer in round 10 (shipped) | 53.3 | 0.771 | 0.691 | 74.9 | 45.2 | 39.9 | 50.86 | 47.8 | 0 | 0 (0) |
| Shipped + basket reshaper (not shipped: the tuner turned it off) | 52.4 | 0.771 | 0.692 | 74.9 | 44.2 | 38.3 | 50.19 | 46.6 | 0 | 0 (0) |
| + signal reader labels (claude-haiku-5-5) | 53.3 | 0.771 | 0.690 | 74.7 | 45.2 | 39.9 | 53.25 (seed 0) | 47.8 | 0 | 0 (0) |
| + phrasing (claude-haiku-5-5) | 53.3 | 0.771 | 0.690 | 74.7 | 45.2 | 39.9 | 53.25 (seed 0) | 47.8 | 0 | 0 (0) |

Shipped settings: `params.json` (reshaper off, final round 10 offer on, LLM off by default).
