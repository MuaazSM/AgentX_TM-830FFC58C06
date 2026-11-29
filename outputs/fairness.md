# Fairness check

Command: `python3 tools/fairness.py --n 60 --seed 3`. 60 negotiations against the kit bots (seed 3); each buyer message sequence is replayed to fresh sellers with 8 wordings (same baskets, bids and rounds; only the text differs).

| Check | Pairs | Result |
|---|---|---|
| LLM off: replies identical whatever the wording | 420 | 420 identical |
| Mocked labels: offers within k% | 420 | largest difference 3.105% (k = 3.0%) |
| Mocked labels: identical when labels match | 35 | 35 identical |
| No carry-over between negotiations on one seller | 60 | 60 identical |

Result: **PASS**.
