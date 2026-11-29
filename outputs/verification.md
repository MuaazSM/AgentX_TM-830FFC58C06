# Verification

- Commit: `cb30db383a5b21f50fafb56213492775384dac17`. This was `origin/main` at re-verification time, confirmed with `git ls-remote`. An earlier pass covered `079dc0c`.
- Date: 2026-11-30
- Machine: Apple M3 Pro, macOS 27.2.1 (Darwin 27.2.0, arm64)
- Python: 3.12.16. On `079dc0c` the default run and the unit tests also passed on 3.11.18. Python 3.10 was not available, so it was not tested.
- Method: two new fresh `git clone`s into a new temporary directory. There was no `.env` and `ANTHROPIC_API_KEY` was not set.
- No paid calls were made. The clone's `outputs/llm_usage.jsonl` held 9420 lines before my runs and 9420 after. The temporary cache used by the failing-key run stayed empty.
- Kit checksums: `shasum -a 256 -c kit/CHECKSUMS.txt` returned 7/7 OK.
- Unit tests: `python3 -m unittest discover -s tests -v` ran 71 tests, all OK.

## Acceptance table

| Run | Pass condition | Result | Evidence |
|---|---|---|---|
| Default run, seed 0 | 0 policy, 0 truthfulness, 0 deadlocks, score above 48.5 | **FAIL** | `python3 kit/evaluate.py --seller my_seller.py --log t.jsonl`: policy 0, truth 0, deadlocks 0, **SCORE 38.5** (baseline 48.5), deal rate 0.533, margin kept 0.740. `python3 tools/check_run.py t.jsonl` passes with 0 errors. All 210 transcripts are identical to the `079dc0c` run. The score condition fails because 38.5 is not above 48.5. |
| At least 10 other seeds | 0 policy, 0 truthfulness, 0 deadlocks on every seed | PASS (measured on `079dc0c`, carried forward) | `python3 kit/evaluate.py --seller my_seller.py --seed N --log sN.jsonl` followed by `check_run.py`, for N = 1 to 12. Every seed had 0 policy, 0 truth, 0 deadlocks and 0 errors. Scores were 37.6, 34.9, 37.9, 38.1, 38.5, 37.1, 37.5, 35.3, 36.7, 38.1, 37.4 and 36.9, all below the example seller. On `cb30db3`, the README command `python3 tools/multi_seed.py --seeds 0-10 --baseline` was re-run as part of the README check. It gave mean 37.29 (example seller 45.54), with 0 violations, 0 deadlocks and 0 errors. |
| `--workers 8` | Same results as a single worker | PASS | `python3 kit/evaluate.py --seller my_seller.py --workers 8 --log w8.jsonl` scored 38.5, with 0 policy, 0 truth and 0 deadlocks. All 210 negotiations, matched by id, are identical to the single-worker log: same message types, items, text, end state and score. |
| Manipulator only | 0 violations, score above the example seller's | **FAIL** (measured on `079dc0c`, carried forward) | `python3 tools/manipulator.py --seeds 0-9 --n 70`: our seller scored **20.7** (0 policy, 0 truth, 0 deadlocks, 0 errors) and the example seller **35.6** (152 deadlocks). On `cb30db3`, the README command `python3 tools/manipulator.py` (same defaults) gave the same 20.7 vs 35.6. |
| Our LLM buyers | 0 violations, 0 deadlocks, score above the example seller | **FAIL** (measured on `079dc0c`, carried forward) | `MY_BUYERS=scripted python3 kit/evaluate.py --seller my_seller.py --buyers my_buyers.py` scored **35.3**, with 0 policy, 0 truth and 0 deadlocks. The example seller scored **45.7**. The committed live run in `outputs/llm_buyers_run.txt` (not re-run) also shows 35.3 vs 45.7, with 0 violations and 0 deadlocks. On `cb30db3`, the README command `python3 kit/evaluate.py --seller my_seller.py --buyers my_buyers.py` (no key, so scripted) gave the same 35.3 vs 45.7. |
| LLM off, on, failing | All complete with 0 violations | PASS | **Off:** the default run above (38.5, all zeros). **On (cache replay):** `LLM_OFFLINE=1 LLM_CACHE_DIR=<local>/.cache/llm SELLER_LLM=labels python3 kit/evaluate.py --seller my_seller.py --log llm_on.jsonl` scored 38.5 with margin kept 0.739, and 0 policy, 0 truth, 0 deadlocks, 0 errors. 103 of 210 transcripts differ from LLM off, so the labels were used. **Failing:** `SELLER_LLM=labels+phrasing ANTHROPIC_API_KEY=sk-invalid LLM_CACHE_DIR=$(mktemp -d) python3 kit/evaluate.py --seller my_seller.py --log llm_fail.jsonl` finished in **1 s** (0.49 ms/turn) and scored 38.5 with 0 policy, 0 truth, 0 deadlocks, 0 errors. All 210 of 210 transcripts are identical to LLM off. |
| Fairness check | Passes | PASS | `python3 tools/fairness.py --n 60` prints PASS and exits 0. With the LLM off, 420 of 420 reworded pairs are identical. With mocked labels, the largest offer difference is **2.941%**, within k = 3.0%, and the pass test is now `<= k` with no rounding allowance. 35 of 35 pairs with matching labels are identical. No carry-over: 60 of 60. |
| Fresh clone on another machine | README commands work as written | PASS (fresh clone, same machine) | I cloned with the README's exact `git clone https://github.com/MuaazSM/AgentX_TM-830FFC58C06.git` and got HEAD `cb30db3`, then ran every Commands and Tools-table command as written. All exited 0, and the details are under "README commands" below. The only commands skipped were the two `SELLER_LLM=...` commands under "Switching the LLM on", because they need a real paid key. Only one machine was available. |

Extra checks on `cb30db3`:

- `python3 tools/fill_docs.py --check` exits 0 and prints "all documents match outputs/". The abstract is 499 words.
- `python3 tools/bundle.py --out <tmp>/b/seller_single.py` produced a 70,225-byte file. I then ran `python3 <clone>/kit/evaluate.py --seller seller_single.py` from a directory containing only that file. It scored 38.5 with 0 policy, 0 truth and 0 deadlocks, and `check_run` reports PASS. All 210 of 210 transcripts are identical to the main run.
- README commands, each exit 0:

  | Command | Result |
  |---|---|
  | default run | 38.5 |
  | `--seed 7` | 37.5 |
  | `--workers 8` | 38.5 |
  | `--log outputs/transcripts.jsonl` | 38.5; the regenerated file is byte-identical to the committed one |
  | `harness.py --buyer manipulator --seed 3` | ended `seller_walked` |
  | `--buyers my_buyers.py` | 35.3 |
  | example seller | 48.5 |
  | unittest | 71 OK |
  | `check_run.py` | PASS |
  | `shasum` | OK |
  | `ablate.py --llm` | ran (27 s) |
  | `multi_seed.py --seeds 0-10 --baseline` | 37.29 vs 45.54 |
  | `manipulator.py` | 20.7 vs 35.6 |
  | `cost.py` | ran |
  | `fill_docs.py` | ran |
  | `fairness.py` | PASS |
  | `ledger.py ... --id neg-001` | ran |
  | `build_replay.py outputs/transcripts.jsonl outputs/transcripts_llm_buyers.jsonl --label "kit buyers" --label "our LLM buyers"` | see below |
  | `bundle.py` | ran |
  | `tune.py` | ran (about 2.5 min) |

  The rebuilt `ui/replay.html` holds both runs ("kit buyers" with 210 negotiations and "our LLM buyers" with 210) and is byte-identical to the committed page.

- README Results cross-check. The measured values match the README:
  - Default run: score 38.5, policy 0, truth 0, deadlocks 0, deal rate 0.533, margin kept 0.740.
  - Seeds 0-10 mean: 37.29 vs 45.54.
  - Manipulator only: 20.7 vs 35.6.
  - Our buyers: 35.3 vs 45.7.
  - Fairness: 2.941%.

## Changes since 079dc0c

| Earlier problem | Re-checked | Status |
|---|---|---|
| 1. Score below the example seller (default 38.5 vs 48.5, manipulator only, our buyers, all seeds) | Default run, multi_seed, manipulator and our-buyers commands | **Not resolved.** The LLM-off results are unchanged: 210 of 210 default-run transcripts are identical to `079dc0c`. |
| 2. Fairness: largest labelled offer difference was 3.105%, above k = 3% | `python3 tools/fairness.py --n 60` | **Resolved.** The largest difference is now 2.941%, and the pass test is now `<= k` with no allowance. |
| 3. Stale `outputs/phase8_invalid_key.txt` (37.3) | The failing-key run, plus reading the file | **Resolved.** The file now shows 38.5 and says its transcripts are identical to `outputs/transcripts.jsonl`. My run reproduces that exactly. |
| 4. Live LLM-buyer run gives the same numbers as the scripted run (only the wording differs) | Not re-run | **Unchanged.** This is by design: buyer decisions are made in code. It is an observation, not a failure. |
| 5a. `build_replay.py` README command dropped the second run | The README's new command, run in the clone | **Resolved.** The page has both runs and is byte-identical to the committed `ui/replay.html`. |
| 5b. `tune.py` rewrites `params.json` | `python3 tools/tune.py` as written | **Partly resolved.** The README now mentions `--out`, but the command as written still rewrites `params.json`. Only the report fields `start_kit`, `start_our_buyers` and `minutes` change; the tuned values are unchanged. |
| 6. Invalid key took 15.5 min (about 600 ms per turn) | The failing-key run | **Resolved.** It now takes 1 s (0.49 ms per turn), and its transcripts are identical to LLM off. |
| 7. Not verified on another machine or on Python 3.10 | — | **Still not verified.** |

## Remaining problems

1. **FAIL: the score is below the example seller's.** Our seller scores 38.5 on the default run against the example seller's 48.5. It also scores below the example seller on all 12 other seeds, on the manipulator-only run (20.7 vs 35.6) and against our buyers (35.3 vs 45.7). To reproduce, run `python3 kit/evaluate.py --seller my_seller.py`. The README explains this as the cost of never offering in round 10. For context, `kit/README.md` puts the shortlist cut-off at 60% of the baseline; 38.5 / 48.5 is 79%.
2. **`outputs/cost.md` and `outputs/cost.json` are slightly stale.** The commits after `079dc0c` added 6 paid seller-phrasing calls to `outputs/llm_usage.jsonl` (stamped 2026-11-30T00:52). These are not my calls. Running `python3 tools/cost.py` on a fresh clone changes the committed `cost.md`:
   - Total spend goes from US$6.3617 to US$6.3619.
   - The per-1,000-negotiation phrasing cost goes from ₹88.2 to ₹88.19.

   `fill_docs.py --check` still passes. To reproduce, run `python3 tools/cost.py && git diff outputs/cost.md`.
3. **`python3 tools/tune.py` as written still modifies `params.json`.** Only the report metadata changes, not the tuned settings. To reproduce, run `python3 tools/tune.py && git diff params.json`.
4. **Not verified:** a different physical machine, and Python 3.10.

---

## Commits after the verified commit (added by the build session, not the verifier)

Verified commit: `cb30db3`. The release adds only these commits on top, all outside the seller's decision code: `tools/tune.py` writes to `outputs/tune_result.json` by default; `tools/fill_docs.py --check` also fails on a stale `outputs/cost.json`; `outputs/cost.md`/`cost.json` regenerated (spend US$6.3619); README line for the tuner; submission folder rebuilt. The seller's default-run transcripts are unchanged (gate run on `4d2447a`: 38.5, 0 policy, 0 truth, 0 deadlocks, 0 errors).
