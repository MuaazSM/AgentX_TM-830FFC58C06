# Progress log

One row per push. Numbers are from the default run (`python3 kit/evaluate.py --seller my_seller.py`, seed 0, 210 negotiations) unless the row says otherwise.

| Phase | Status | Default score | Deal rate | Margin kept | Violations (policy / truth) | Deadlocks | Commit |
|---|---|---|---|---|---|---|---|
| 0 Setup and baseline | pushed | 48.5 (example seller) | 0.757 | 0.673 | 0 / 0 | 21 | 0f74f90 |
| 1 Floors and safe skeleton | pushed | 0.0 | 0.000 | 0.000 | 0 / 0 | 0 | 0060553 |
| 2 Bid validation and harness mirror | pushed | 10.1 | 0.167 | 0.606 | 0 / 0 | 0 | 7bd115a |
| 3 Output layer | pushed | 10.1 | 0.167 | 0.606 | 0 / 0 | 0 | 19470f4 |
| 4 Decision v1 | pushed; exit target missed (36.9 vs 48.5; ceiling under the round 10 rule is 38.8, see DECISIONS #9) | 36.9 | 0.510 | 0.724 | 0 / 0 | 0 | 7944076 |
| 5 Buyer limit estimator | pushed, kept on | 37.3 | 0.505 | 0.739 | 0 / 0 | 0 | bdb3fbb |
| 6 Basket reshaper | pushed, behind a flag (on: seeds 0-10 mean +1.0) | 37.3 | 0.505 | 0.739 | 0 / 0 | 0 | 970bfa1 |
| 8 LLM components | pushed, off by default | 37.3 (off, labels, labels+phrasing) | 0.505 | 0.739 | 0 / 0 | 0 | b3f39ec |
| 7 Our LLM buyers | pushed | scripted buyers 32.8 (example seller 45.7) | 0.567 | 0.572 | 0 / 0 | 0 | 8142e43 |
| 9 Fairness, ablation tool, ledger, bundle | pushed | 37.3 | 0.505 | 0.739 | 0 / 0 | 0 | 56398d8 |
| 9-10 Tuning, final runs, documents | pushed | 38.5 | 0.533 | 0.740 | 0 / 0 | 0 | e5a079e |
| 10 Release | tagged v1.0.0 | 38.5 | 0.533 | 0.740 | 0 / 0 | 0 | 0a02d17 |
| Round 10 final offer | tagged v1.0.1 | 53.3 | 0.771 | 0.691 | 0 / 0 | 0 | 69a0849 |
| Agentic buyers, softer schedule, leave signal | tagged v1.0.2 | 53.1 | 0.771 | 0.688 | 0 / 0 | 0 | 9b7becd |
| Leave-signal claims qualified | tagged v1.0.3 | 53.1 | 0.771 | 0.688 | 0 / 0 | 0 | 430402d |
| Redesigned PDFs, A3 figure | tagged v1.0.4 | 53.1 | 0.771 | 0.688 | 0 / 0 | 0 | 2aaccc2 |
