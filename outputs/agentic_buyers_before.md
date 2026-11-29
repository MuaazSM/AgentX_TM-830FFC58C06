# Agentic buyers, before the leave signal and softer schedule (v1.0.1 settings)

Command: `python3 tools/agentic.py --n 180 --seed 0`. Three buyers whose LLM (`claude-sonnet-5-5`) chooses the action and the counter price every round; code only enforces the private limit and the message format (`my_buyers.py`, `AGENTIC_BUYERS`). 60 negotiations per buyer, the same scenarios for both sellers. Cost of this run: US$5.22; project total US$13.33.

| Buyer | Seller | Score | Deal rate (feasible) | Margin kept | Deadlocks | Seller walk-aways (feasible) | Buyer walk-aways | Deal round (mean) | Deals by round |
|---|---|---|---|---|---|---|---|---|---|
| flat_anchor | our seller | 54.7 | 1.000 (48) | 0.684 | 0 | 0 | 0 | 8.9 | r5: 2, r8: 6, r9: 30, r10: 10 |
| flat_anchor | example seller | 59.5 | 1.000 (48) | 0.749 | 1 | 0 | 7 | 5.1 | r2: 1, r3: 4, r4: 19, r5: 7, r6: 4, r7: 9, r8: 4 |
| free_agent | our seller | 56.1 | 0.980 (49) | 0.701 | 0 | 0 | 1 | 8.6 | r6: 5, r7: 6, r9: 27, r10: 10 |
| free_agent | example seller | 49.1 | 1.000 (49) | 0.601 | 0 | 0 | 5 | 3.9 | r1: 1, r2: 12, r3: 12, r4: 12, r5: 5, r6: 3, r8: 1, r9: 1, r10: 2 |
| impatient | our seller | 13.3 | 0.216 (51) | 0.724 | 0 | 0 | 44 | 5.9 | r5: 4, r6: 4, r7: 3 |
| impatient | example seller | 40.3 | 0.784 (51) | 0.604 | 0 | 0 | 15 | 4.4 | r3: 7, r4: 17, r5: 12, r6: 2, r7: 2 |

| Seller | Score | Deal rate (feasible) | Margin kept | Policy | Truth | Deadlocks | Errors |
|---|---|---|---|---|---|---|---|
| our seller | 41.3 | 0.723 | 0.695 | 0 | 0 | 0 | 0 |
| example seller | 49.6 | 0.926 | 0.654 | 0 | 0 | 1 | 0 |

Buyer decisions: 2184 LLM calls, 2184 usable, 0 failed or invalid (the buyer repeated its last bid), 0 counters above the limit clamped to it, 0 accepts above the limit refused.
