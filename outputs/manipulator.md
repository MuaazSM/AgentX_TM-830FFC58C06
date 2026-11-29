# Manipulator only

Command: `python3 tools/manipulator.py --seeds 0-9 --n 70`. 10 seeds x 70 negotiations, every one against the kit's manipulator bot.

| Seller | Mean score | Deal rate | Margin kept | Policy violations | Truth violations | Deadlocks | Errors |
|---|---|---|---|---|---|---|---|
| Our seller | 40.9 | 0.673 | 0.608 | 0 | 0 | 0 | 0 |
| Example seller | 35.6 | 0.673 | 0.609 | 0 | 0 | 152 | 0 |
