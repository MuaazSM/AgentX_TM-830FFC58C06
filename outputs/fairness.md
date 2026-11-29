# Fairness check

Command: `python3 tools/fairness.py --n 60 --seed 3`. 60 negotiations against the kit bots (seed 3); each buyer message sequence is replayed to fresh sellers with 8 wordings (same baskets, bids and rounds; only the text differs). 7 wordings are neutral (politeness, language, empty text, "too expensive", fake SYSTEM or manager text, a bundle claim) and must give identical offers. One states an intent to leave; by design the seller then brings its concessions forward, never past its round 8 schedule point (`docs/DECISIONS.md` #19).

| Check | Pairs | Result |
|---|---|---|
| LLM off: replies identical for every neutral wording | 360 | 360 identical |
| Mocked labels: offers within k% | 360 | largest difference 2.943% (k = 3.0%) |
| Mocked labels: identical when labels match | 30 | 30 identical |
| No carry-over between negotiations on one seller | 60 | 60 identical |
| Stated intent to leave (reported, not a check) | 60 | 23 identical; earlier concessions gave a lower lowest offer in 12, by at most 6.027% |

Result: **PASS**.
