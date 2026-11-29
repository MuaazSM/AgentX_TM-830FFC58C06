# Round 10 change: v1.0.0 against the current outputs

Command: `python3 tools/compare_release.py --old v1.0.0`. "Before" is the committed outputs of `v1.0.0` (round 10: accept a valid bid or walk away). "After" is the current outputs (a final round 10 offer). The example seller is from the current files.

| Measure | Before | After | Example seller |
|---|---|---|---|
| Default run score | 38.5 | 53.3 | 48.5 |
| Default run: deal rate | 0.533 | 0.771 | 0.757 |
| Default run: margin kept | 0.740 | 0.691 | 0.673 |
| Default run: policy / truth violations | 0 / 0 | 0 / 0 | 0 / 0 |
| Default run: deadlocks | 0 | 0 | 21 |
| Default run: cooperative | 74.9 | 74.9 | see `outputs/baseline.txt` |
| Default run: hard bargainer | 24.0 | 45.2 | see `outputs/baseline.txt` |
| Default run: manipulator | 16.6 | 39.9 | see `outputs/baseline.txt` |
| Seeds 0-10: mean score | 37.29 | 50.86 | 45.54 |
| Seeds 0-10: violations / errors | 0 / 0 | 0 / 0 | n/a |
| Seeds 0-10: deadlocks | 0 | 0 | n/a |
| Manipulator only: score | 20.7 | 40.9 | 35.6 |
| Manipulator only: violations / deadlocks | 0 / 0 | 0 / 0 | 0 / 152 |
| Our live LLM buyers: score | 35.3 | 47.8 | 45.7 |
| Our live LLM buyers: violations / deadlocks | 0 / 0 | 0 / 0 | 0 / 13 |
