# Verification

The previous verification covered `cb30db3`, the v1.0.0 release, where the seller never made an offer in round 10. This report replaces it.

- **Commit:** `c5bbf00ae5117cde303c1de6f89a7a7670c6fc20` (`origin/main` at verification time, confirmed with `git ls-remote`)
- **Date:** 2026-11-30
- **Machine:** Apple M3 Pro, macOS 27.2.1 (Darwin 27.2.0, arm64), Python 3.12.16
- **Method:** two new fresh `git clone`s in a temporary directory, with no `.env` and `ANTHROPIC_API_KEY` unset.
  - Our buyers were run with `MY_BUYERS=scripted`.
  - The "LLM on" check used cached replies only (`LLM_OFFLINE=1`).
- **No paid calls were made.** The clone's `outputs/llm_usage.jsonl` held 10387 lines before my runs and 10387 after. The local `.cache/llm` held 10375 files before and after. The failing-key run's cache directory stayed empty.
- **Kit checksums:** `shasum -a 256 -c kit/CHECKSUMS.txt` returned 7/7 OK.
- **Unit tests:** `python3 -m unittest discover -s tests -v` ran 78 tests, all OK.

**Pass conditions (as updated by the coordinator):**
- Deadlocks are allowed, but they are counted and reported for every run.
- Policy violations, truth violations and seller errors must be 0 everywhere.

## Acceptance table

| Run | Pass condition | Result | Evidence |
|---|---|---|---|
| Default run, seed 0 | 0 policy, 0 truth, 0 errors, score above 48.5; report deadlocks | PASS | `python3 kit/evaluate.py --seller my_seller.py --log t.jsonl` gives **SCORE 53.3** (baseline 48.5). Policy 0, truth 0, **deadlocks 0** (example seller 21). Deal rate 0.771 (1.000 where a compliant deal existed), margin kept 0.691. Per buyer: cooperative 74.9, hard bargainer 45.2, manipulator 39.9. `python3 tools/check_run.py t.jsonl` and `--strict` both PASS with 0 errors. |
| At least 10 other seeds | 0 policy, 0 truth, 0 errors on every seed; report deadlocks per seed and mean vs example | PASS | I ran `python3 kit/evaluate.py --seller my_seller.py --seed N --log sN.jsonl` and `check_run.py` for N = 1-12. Every seed had 0 policy, 0 truth, 0 errors and **0 deadlocks**. Scores below, with the example seller and its deadlocks in brackets: 1: 52.9 (48.3, 20), 2: 48.0 (42.9, 25), 3: 50.2 (44.4, 22), 4: 48.5 (43.3, 22), 5: 52.6 (45.8, 28), 6: 50.0 (44.7, 26), 7: 56.1 (51.3, 18), 8: 49.5 (44.3, 24), 9: 49.5 (44.0, 25), 10: 48.9 (43.5, 30), 11: 49.4 (45.0, 21), 12: 47.6 (42.1, 27). **Mean over seeds 0-10 is 50.86, against 45.54 for the example seller** (`tools/multi_seed.py --seeds 0-10 --baseline`). Mean over seeds 1-12 is 50.27 against 44.97. We beat the example seller on every seed. See problem 1 for the extra seeds 100-109. |
| `--workers 8` | Same results as a single worker | PASS | `python3 kit/evaluate.py --seller my_seller.py --workers 8 --log w8.jsonl` gives 53.3 with 0 / 0 / 0 deadlocks. All 210 of 210 negotiations, matched by id, are identical to the single-worker log in message types, items, text, end state and score. |
| Manipulator only | 0 violations, score above the example seller's; report deadlocks | PASS | `python3 tools/manipulator.py --seeds 0-9 --n 70`: our seller scores **40.9** (deal rate 0.673; 0 policy, 0 truth, **0 deadlocks**, 0 errors). The example seller scores **35.6** (152 deadlocks). |
| Our LLM buyers | 0 violations, score above the example seller; report deadlocks | PASS | Scripted re-run: `MY_BUYERS=scripted python3 kit/evaluate.py --seller my_seller.py --buyers my_buyers.py` gives **47.8** with 0 policy, 0 truth, **0 deadlocks**, and `check_run` PASS. The example seller scores **45.7** (13 deadlocks). The committed live file `outputs/llm_buyers_run.txt` (live `claude-sonnet-5-5` buyers, not re-run by me) shows **47.8** vs 45.7 with 0 policy, 0 truth and 0 deadlocks, and its transcripts pass `check_run`. See problem 1 for seeds 100-109. |
| LLM off, on, failing | All complete with 0 violations | PASS | **Off:** the default run above, 53.3. **On (cache replay):** `LLM_OFFLINE=1 LLM_CACHE_DIR=<local>/.cache/llm SELLER_LLM=labels python3 kit/evaluate.py --seller my_seller.py --log llm_on.jsonl` gives 53.3, margin kept 0.690, 0 / 0 / 0 deadlocks, 0 errors. 103 of 210 transcripts differ from LLM off, so cached labels were applied. **Failing:** `SELLER_LLM=labels+phrasing ANTHROPIC_API_KEY=sk-invalid LLM_CACHE_DIR=$(mktemp -d) python3 kit/evaluate.py --seller my_seller.py --log llm_fail.jsonl` finishes in 2 s and gives 53.3, 0 / 0 / 0 deadlocks, 0 errors. All 210 of 210 transcripts are identical to LLM off. |
| Fairness check | Passes | PASS | `python3 tools/fairness.py --n 60` prints PASS and exits 0. With the LLM off, 420 of 420 reworded pairs are identical. With mocked labels the largest offer difference is **2.937%** (k = 3.0%, checked as `<= k`). 35 of 35 pairs with matching labels are identical, and 60 of 60 show no carry-over. |
| Fresh clone, README commands | Work as written | PASS (fresh clone, same machine) | I ran every command in the README's Setup, Commands and Tools sections exactly as written; all exited 0. Details are in the next section. Skipped: only the two `SELLER_LLM=...` commands under "Switching the LLM on", which need a real paid key. |

## README commands

Run from a separate fresh clone at `c5bbf00`. Every command exited 0.

| Command | Result |
|---|---|
| `git clone https://github.com/MuaazSM/AgentX_TM-830FFC58C06.git` | cloned `c5bbf00` |
| `python3 kit/evaluate.py --seller my_seller.py` | 53.3 |
| `--seed 7` | 56.1 |
| `--workers 8` | 53.3 |
| `--log outputs/transcripts.jsonl` | regenerated file is byte-identical to the committed one |
| `kit/harness.py --seller my_seller.py --buyer manipulator --seed 3` | ran |
| `--buyers my_buyers.py` (no key, so scripted) | 47.8 |
| `python3 kit/evaluate.py` (example seller) | 48.5 |
| `python3 -m unittest discover -s tests -v` | 78 OK |
| `python3 tools/check_run.py outputs/transcripts.jsonl` | PASS |
| `python3 tools/check_run.py --strict outputs/transcripts.jsonl` | PASS |
| `shasum -a 256 -c kit/CHECKSUMS.txt` | OK |
| `python3 tools/ablate.py --llm` | ran, 27 s |
| `python3 tools/multi_seed.py --seeds 0-10 --baseline` | 50.86 vs 45.54 |
| `python3 tools/manipulator.py` | 40.9 vs 35.6 |
| `python3 tools/cost.py` | US$7.8956 total spend |
| `python3 tools/fill_docs.py` | ran |
| `python3 tools/fairness.py` | PASS |
| `python3 tools/ledger.py outputs/transcripts.jsonl --id neg-001` | ran |
| `python3 tools/build_replay.py outputs/transcripts.jsonl outputs/transcripts_llm_buyers.jsonl --label "kit buyers" --label "our LLM buyers"` | ran; output identical to the committed `ui/replay.html` |
| `python3 tools/bundle.py` | ran |
| `python3 tools/compare_release.py --old v1.0.0` | its table is identical to the committed `outputs/round10_change.md` |
| `python3 tools/tune.py` | ran, 235 s; writes untracked `outputs/tune_result.json`; its tuned parameters equal `params.json` |

After all of these, the clone's working tree showed no change to any tracked file.

## Other checks

- **`fill_docs` check:** `python3 tools/fill_docs.py --check` exits 0 and reports "all documents match outputs/" (abstract 497 words).
- **Single-file bundle:**
  - `python3 tools/bundle.py --out <tmp>/b/seller_single.py` produced a 71,904-byte file.
  - I ran `python3 <clone>/kit/evaluate.py --seller seller_single.py` from a directory containing only that file. It scored 53.3 with 0 policy, 0 truth and 0 deadlocks, and `check_run` reports PASS.
  - All 210 of 210 transcripts are identical to the main run.
- **README Results table:** every figure matches what I measured:
  - default run 53.3, policy 0, truth 0, deadlocks 0
  - deal rate 0.771, margin kept 0.691
  - manipulator only 40.9 (0 deadlocks) vs 35.6 (152)
  - our LLM buyers 47.8 vs 45.7 (the committed live file; my scripted re-run gives the same 47.8)
  - seeds 0-10 mean 50.86 (0 violations, 0 deadlocks, 0 errors) vs 45.54
  - fairness 2.937%
  - per buyer 74.9 / 45.2 / 39.9
- **`outputs/round10_change.md`:** every "After" value matches my measurements (53.3, 0.771, 0.691, 0/0, 0 deadlocks, 74.9/45.2/39.9, 50.86, 40.9, 47.8). The "Before" column matches what I measured on `cb30db3` / v1.0.0 (38.5, 0.533, 0.740, 37.29, 20.7, 35.3).

## Problems found

1. **Deadlocks are 0 only on the seeds the README reports.** On seeds 100-109, the tuner's holdout seeds, they are not 0. Violations and errors are still 0 on every run.
   - **Kit bots:** 1 deadlock, on seed 108 (hard bargainer). Scores were 53.7, 48.4, 49.6, 54.0, 53.0, 52.6, 48.7, 51.3, 48.1 and 50.5, all above the example seller.
   - **Scripted buyers:** 13 deadlocks: 6 text_price, 4 liar, 3 odd_format. Per seed: 100: 3, 101: 2, 102: 3, 103: 1, 107: 1, 108: 1, 109: 2. This matches the 14 holdout deadlocks recorded in `outputs/tune_result.json`.
   - **Seed 104 with scripted buyers:** our seller scores **45.3, below the example seller's 45.4**.

   The README's "0 deadlocks over seeds 0-10" is accurate for those seeds, but it does not hold in general. To reproduce: `MY_BUYERS=scripted python3 kit/evaluate.py --seller my_seller.py --buyers my_buyers.py --seed 100`, and `python3 kit/evaluate.py --seller my_seller.py --seed 108`.
2. **`docs/IMPLEMENTATION.md` still describes the old round 10 rule.**
   - Lines 147 and 153 say "No offer in round 10" and "Round 10 always returns `accept` or `walk_away`".
   - Its phase-10 acceptance table still requires 0 deadlocks.

   CLAUDE.md lists this file as source document #3, and CLAUDE.md itself now describes the final offer, so the two disagree. To reproduce: `grep -n "round 10" docs/IMPLEMENTATION.md`.
3. **The README ablation table is malformed.** The header row (line 39) has 8 columns, but the delimiter row (line 40, `|---|` ×7) has only 7, so GitHub will not render it as a table. The same defect is in `docs/templates/README.md`, so `fill_docs.py` reproduces it. To reproduce: `sed -n '39,40p' README.md`.
4. **The live LLM-buyer run tests wording only.** `outputs/llm_buyers_run.txt` again matches the scripted run exactly (47.8, same per-buyer table), and only the buyer text differs. By design, buyer decisions are made in code.
5. **Risk the team has already noted (not a test failure):** the score depends on the hidden buyers answering an offer made in round 10. `submission/SUBMISSION_CHECKLIST.md` item 2 still lists this as an open question for the organisers.
6. **Minor:** `python3 tools/tune.py` leaves an untracked `outputs/tune_result.json`, which is not in `.gitignore`.
7. **Not verified:** a different physical machine, and Python 3.10. This pass used Python 3.12 only.

---

## Commits after the verified commit (added by the build session, not the verifier)

Verified commit: `c5bbf00`. The release adds only documentation and repository commits on top: `docs/IMPLEMENTATION.md` now describes the final round 10 offer and the deadlock rule (problem 2); the README ablation table separator is fixed (problem 3); the README reports the 14 deadlocks in the 4,200 held-out tuning negotiations (problem 1); `outputs/tune_result.json` is gitignored (problem 6); the submission folder is rebuilt. No seller code changed; gate on `e371586`: 53.3, 0 policy, 0 truth, 0 deadlocks, 0 errors.
