# Ablation

Command: `python3 tools/ablate.py --seeds 0-10 --llm`. The first four rows are cumulative; the rows after them each add one thing to the shipped row. "Default run" is `kit/evaluate.py` seed 0 (210 negotiations against the kit bots). "Seeds mean" is the mean score over seeds 0-10 (kit bots). "Our buyers" is `my_buyers.py` seed 0 in scripted mode (same decisions as the LLM buyers, no API call). "Violations + errors" counts policy and truth violations and seller errors across every run in the row; "Deadlocks" is the default run, then every run in the row.

| Configuration | Default run | Deal rate | Margin kept | Cooperative | Hard bargainer | Manipulator | Seeds mean | Our buyers | Violations + errors | Deadlocks |
|---|---|---|---|---|---|---|---|---|---|---|
| Concession schedule only (rules; round 10: accept or walk) | 35.4 | 0.476 | 0.743 | 73.4 | 21.6 | 11.2 | 34.05 | 31.6 | 0 | 0 (0) |
| + buyer-limit estimator | 37.1 | 0.500 | 0.742 | 74.1 | 21.8 | 15.4 | 35.02 | 33.8 | 0 | 0 (0) |
| + text price hint (rules parser) | 37.1 | 0.500 | 0.742 | 74.1 | 21.8 | 15.4 | 35.02 | 33.7 | 0 | 0 (0) |
| + final offer in round 10 (shipped) | 53.1 | 0.771 | 0.688 | 74.1 | 45.2 | 39.9 | 50.60 | 47.5 | 0 | 0 (0) |
| Shipped + basket reshaper (not shipped: the tuner turned it off) | 52.2 | 0.771 | 0.689 | 74.1 | 44.2 | 38.3 | 49.93 | 46.3 | 0 | 0 (0) |
| + signal reader labels (claude-haiku-5-5) | 53.0 | 0.771 | 0.687 | 74.0 | 45.2 | 39.9 | 53.02 (seed 0) | 47.5 | 0 | 0 (0) |
| + phrasing (claude-haiku-5-5) | 53.0 | 0.771 | 0.687 | 74.0 | 45.2 | 39.9 | 53.02 (seed 0) | 47.5 | 0 | 0 (0) |

Shipped settings: `params.json` (reshaper off, final round 10 offer on, LLM off by default).
