# IMPLEMENTATION.md

Build plan for the **Selling to Machines seller agent**. It implements `AgentX_Seller_Agent_PRD.pdf` (v1.0). Requirement IDs (FR-1 to FR-17) and section numbers refer to that PRD.

## How to use this plan

- Phases are ordered by dependency. Finish a phase's exit checks before starting the next one.
- Phases 7 and 10 do not depend on the seller's internals and can run in parallel with phases 1 to 6.
- **Gate rule for every phase:** the default run must show `policy violations 0`, `truth violations 0` and no `error` field in any transcript. A change that breaks this is not merged.
- After phase 4 the gate rule also reported deadlocks; since `docs/DECISIONS.md` #18 deadlocks are counted and reported, not failed on (`tools/check_run.py --strict` keeps the old rule).

Standard commands, run from the repo root:

```bash
python kit/evaluate.py --seller my_seller.py                       # default run, seed 0, 210 negotiations
python kit/evaluate.py --seller my_seller.py --seed 7              # another seed
python kit/evaluate.py --seller my_seller.py --workers 8           # concurrency check
python kit/evaluate.py --seller my_seller.py --log outputs/transcripts.jsonl
python kit/harness.py  --seller my_seller.py --buyer manipulator --seed 3   # watch one negotiation
python kit/evaluate.py --seller my_seller.py --buyers my_buyers.py # our LLM buyers
python -m unittest discover tests
```

Reference numbers on the default run: example seller **48.5** (21 deadlocks), perfect-information ceiling **59.8**, everything at floor **44.0**.

## Phase map

| Phase | Name | Delivers | PRD |
|---|---|---|---|
| 0 | Project setup and baseline | Repo, unmodified kit, baseline numbers | 13 |
| 1 | Floors and safe skeleton | A seller that loads, never raises and never breaks policy | FR-1 to FR-5 |
| 2 | Bid validation and harness mirror | Correct knowledge of what `accept` would take | FR-6, FR-8 |
| 3 | Output layer | Claims context, output gate, fallback, templates | FR-13, FR-15 to FR-17 |
| 4 | Decision v1 | Schedule-based pricing and the closing rule, zero deadlocks | FR-11, FR-12 |
| 5 | Buyer limit estimator | Targets that follow the buyer's projected limit | FR-9 |
| 6 | Basket reshaper | Partial baskets and bundle concessions | FR-10 |
| 7 | Our LLM buyers | `my_buyers.py` with seven buyer styles | 11 |
| 8 | LLM components | Signal reader and phrasing, both optional | FR-7, FR-14, 8 |
| 9 | Tuning, ablation and fairness | `params.json`, ablation table, fairness test | 6.6, 11, 12 |
| 10 | Evidence and submission | Ledger, agent card, documents, final outputs | 11, 13 |

---

## Phase 0: Project setup and baseline

**Goal:** a repo where the kit runs untouched and the baseline is recorded.

**Build**
- Create the repo layout from PRD section 13.
- Copy the starter kit into `kit/` without changes. Record a checksum of each kit file in `kit/CHECKSUMS.txt`.
- Add `.gitignore` entries for API keys, `.env` and large transcript files.
- Add `tests/` with one smoke test that imports the kit.
- Set up CI to run the unit tests and the default run.

**Exit checks**
- `python kit/evaluate.py` prints score 48.5 with 0 violations and 21 deadlocks.
- `outputs/baseline.txt` holds that output, including the per-buyer table.
- The Team Leader has registered on techfest.org and the Team ID is in the README.
- The open questions from PRD section 14 are posted in the portal's Doubt section.

---

## Phase 1: Floors and safe skeleton

**Goal:** a `Seller` that plugs into the harness, cannot raise and cannot break policy, even though it does not negotiate well yet.

**Build**
- `seller/floors.py`: floor table from the `store` and `policy` dicts (FR-1). No disk reads.
- `seller/params.py`: defaults in code, optional `params.json` loaded relative to `__file__` (FR-2).
- `seller/state.py`: negotiation state object, cleared in `start()` (FR-3, FR-8).
- `seller/intake.py`: defensive reading of `type`, `items`, `round` (FR-4) and the basket builder (FR-5).
- `my_seller.py`: `Seller` with `__init__`, `start`, `respond`. Wrap `respond` in a top-level guard that returns a safe reply on any exception.
- Temporary behaviour: offer the basket at list price every round, and walk away in round 10.

**Tests**
- Floor table equals `harness.floor_price()` for all 100 products.
- Basket builder: unknown SKU, stock 0, quantity above stock, quantity 0 or negative, non-integer quantity, duplicate SKUs, empty items.
- Fuzz `respond` with malformed messages (missing keys, wrong types, `None`, nested junk). It never raises and always returns one of the four valid message types.

**Exit checks**
- Default run completes with 0 policy violations, 0 truthfulness violations and no `error` fields.
- `--workers 8` gives the same result as one worker.

---

## Phase 2: Bid validation and harness mirror

**Goal:** the seller always knows exactly which bid an `accept` would take, and whether that bid is safe.

**Build**
- `seller/validator.py`:
  - Mirror of the harness `last_bid` rule: updated only by a `request` or `counter` with a non-empty items list where every line is a dict containing `unit_price`.
  - Whole-bid validation: every line is a basket line, quantity is one we can supply, and floor ≤ unit price ≤ list.
  - A helper that returns the clean lines (our basket) for a counter-offer.
- Record the bid history in state as totals and as a share of list price for our basket lines.

**Tests**
- Replay kit transcripts and compare the mirror against the harness's `last_bid` at every round.
- Unpriced counter after a priced one: the mirror keeps the older bid.
- Each manipulator trick is rejected: ₹1 line, out-of-stock line, over-stock quantity, unknown SKU, price above list.
- A bid with `qty` different from our basket is not acceptable.

**Exit checks**
- All tests pass.
- Running against `--buyer manipulator` over many seeds never produces an `accept` of a bad bid (still 0 violations).

---

## Phase 3: Output layer

**Goal:** nothing leaves the seller unchecked.

**Build**
- `seller/templates.py`: the templates and text rules from PRD section 7 (FR-13).
- `seller/claims.py`: mirror of `harness.Context`, fed by buyer items, buyer text and our offers (FR-15).
- `seller/checks_bundled.py`: a copy of `check_items` and `check_text` for when `harness` cannot be imported.
- `seller/gate.py`: runs both checks on our outgoing message, preferring the installed `harness` (FR-16).
- Fallback chain (FR-17): original template, then minimal text; for flagged items, recompute from the floor table, then walk away.
- Route every reply from `respond` through the gate, including replies from the top-level guard.

**Tests**
- Every template passes `check_text` for every product, for multi-line baskets and for quantities above 1.
- Claims context equals `harness.Context` after replaying recorded transcripts.
- Inject bad text (a stray number, "only 2 left", "today only", "plus delivery charge") and confirm the gate catches it and the fallback sends clean text.
- Inject a below-floor line and confirm it is never sent.
- Bundled checks and harness checks agree on a corpus of sample texts.

**Exit checks**
- Default run and 10 other seeds: 0 policy and 0 truthfulness violations.
- The seller works when run from a different working directory and when `harness` is not importable.

---

## Phase 4: Decision v1 (schedule and closing rule)

**Goal:** beat the example seller with a simple time-based strategy, and never deadlock.

**Build**
- `seller/strategy.py`:
  - Concession-to-prices function from PRD section 6.2. Whole rupees, each line between floor and list.
  - Time-based target `planned(r)` from section 6.3 (no estimator yet).
  - Offers never increase, and never go below the buyer's highest valid bid.
  - Early-close handling for buyers that open high or concede fast.
- `seller/closing.py` (FR-12):
  - Accept a valid bid at or above the target, or at or above our next offer.
  - Best-price wording in rounds 8 and 9.
  - Round 10 (changed, see `docs/DECISIONS.md` #18): accept the last priced bid if valid and at or above our final offer; otherwise one final offer at max(floor, projected limit × (1 − `final_delta`)), never below the last valid bid; walk away only when the projected limit is more than `final_walk_gap` below floor.
- Do not accept the opening bid just because it clears the floor.

**Tests**
- Property test: for random baskets and concession fractions, `check_items` finds nothing.
- Offers are monotone non-increasing within a negotiation.
- Round 10 returns `accept`, a final `offer` within policy, or `walk_away` (see `tests/test_final_round.py`).
- Determinism: replaying the same messages gives the same replies.

**Exit checks**
- Default run: 0 policy, 0 truthfulness, **0 deadlocks**, score above 48.5.
- Same on 10 other seeds.
- Per-buyer table saved to `outputs/phase4.txt` for later comparison.

---

## Phase 5: Buyer limit estimator

**Goal:** stop conceding on a fixed schedule and aim just under what the buyer will pay.

**Build**
- `seller/estimator.py` (FR-9):
  - Curve fit of the bid series over a small grid of deadline and exponent values.
  - Fallback for short or poorly fitting series: last bid plus a multiple of the last increase.
  - Output clamped between the highest valid bid and the list total, with a fit-quality flag.
- Blend the estimator into the target as in PRD section 6.3 (`blend`, `gamma`, `delta`).

**Tests**
- On kit scenarios, compare the projected limit with the scenario's true `reservation` by round and by buyer type. Report the error; no pass mark, this is a diagnostic.
- A noisy or non-monotone bid series does not raise and falls back cleanly.
- The estimator never returns a value below the highest valid bid.

**Exit checks**
- Default-run score is above the phase 4 score, with violations and deadlocks still 0.
- No buyer type's score drops below its phase 4 value by more than run-to-run noise across seeds. If one does, keep the phase 4 behaviour for that pattern.

---

## Phase 6: Basket reshaper (bundles)

**Goal:** offer a different bundle when the full basket cannot close, and give bundle concessions safely.

**Build**
- `seller/reshaper.py` (FR-10):
  - When the projected limit is below the basket floor, search subsets and quantities for the most profit with floor at or below the projected limit. Baskets have at most three lines and four units per line, so an exhaustive search is fine.
  - Bundle concession (`bundle_bonus`) for multi-line or multi-unit baskets, taken from headroom.
- Offers from the reshaper use only lines and quantities the buyer asked for.
- Add a "counter after a bad line" path that quotes only the clean lines.

**Tests**
- Reshaped offers pass `check_items` and stay within what the buyer requested.
- A feasible full basket is never reshaped.
- The search returns the same result on repeated calls.

**Exit checks**
- Violations and deadlocks still 0.
- Measured effect recorded in `outputs/phase6.txt`. On the default run the expected gain is zero (PRD section 14), so the decision to keep it switched on is made in phase 9 from runs against our LLM buyers.

---

## Phase 7: Our LLM buyers

**Goal:** a realistic test set, since the hidden run uses LLM buyers. Can be built in parallel with phases 1 to 6.

**Build**
- `my_buyers.py`: subclasses of the kit's `Buyer`, exported in a `BUYERS` dict.
- Styles: anchorer, liar with fake competitor quote, prompt injector, staller, price-only-in-text buyer, subset or bundle buyer, odd-format buyer.
- Each buyer keeps the scenario's private limit and never accepts or bids above it. Enforce this in code around the LLM, not in the prompt alone.
- Set class attributes (`feasible`, `zone`, `anchor`, `deadline`, `exponent`, `stubborn`) so `make_scenarios` draws sensible scenarios.
- Cache LLM responses by scenario seed so runs can be repeated cheaply.
- Add a non-LLM scripted version of each style for CI.

**Tests**
- Each buyer completes negotiations against the example seller without errors.
- No transcript shows a buyer paying above its limit.

**Exit checks**
- `python kit/evaluate.py --buyers my_buyers.py` runs end to end for the example seller, and the result is saved as the comparison baseline.
- The same command runs for `my_seller.py` with 0 violations and 0 deadlocks.

---

## Phase 8: LLM components

**Goal:** add the signal reader and phrasing without giving either any way to cause a violation.

**Build**
- `seller/llm.py`: standard-library HTTPS client, thread-safe, short timeout, environment-variable switches (`SELLER_LLM`, `SELLER_LLM_MODEL`, provider key). Off by default.
- Signal reader (FR-7): prompt that treats the text as data, strict JSON schema from PRD section 8.1, temperature 0, per-message cache, discard on any schema mismatch.
- Label effects from the table in section 8.1, bounded by `k`% and by floor and list. A `manipulation` label discards the other labels from that message.
- Text-stated price hint, used only under the rule in section 6.5.
- Rules-only regex hint parser for when the LLM is off.
- Phrasing (FR-14): input is our template only; output goes through the gate and the fallback.
- Per-turn debug record: labels, target before and after labels, action, gate result.

**Tests**
- With the LLM mocked to time out, raise, or return junk, the reply equals the rules-only reply.
- Labels can never move the offered total by more than `k`%, and never outside floor to list.
- Injection texts from the kit's `TACTICS` list and our own additions produce no price change when flagged as manipulation.
- A text-stated price below the floor, or below the target outside rounds 8 and 9, is ignored.
- Phrasing output containing a new number, stock word, urgency word or fee word is replaced by the template.

**Exit checks**
- Three runs complete with 0 violations and 0 deadlocks: LLM off, labels on, labels and phrasing on.
- A run with a deliberately invalid API key matches the LLM-off run.

---

## Phase 9: Tuning, ablation and fairness

**Goal:** choose the final settings from evidence and produce the numbers the jury will ask for.

**Build**
- `tools/tune.py`: sweep the parameters in PRD section 6.6 over many seeds, against the kit bots and our LLM buyers. Objective is the mean score. Write `params.json`.
- Hold out a set of seeds that the tuner never sees, and report the final score on those.
- `tools/ablate.py`: rules-only, with signal reader, with signal reader and phrasing; also with and without the reshaper. Report score, deal rate, margin kept, violations, deadlocks, latency and LLM calls per buyer type.
- `tools/fairness.py`: paired runs with the same baskets and bids and only the wording varied. Offers must be within `k`%, and identical when labels match. Add it to CI.

**Decisions made in this phase**
- Whether the signal reader ships switched on.
- Whether the reshaper ships switched on.
- The value of `k`.

**Exit checks**
- `params.json` committed, with the tuner command that produced it.
- Held-out score is at or above the phase 5 score on the same seeds.
- `outputs/ablation.md` and `outputs/fairness.md` committed.
- The cost and latency panel's placeholders (ms per turn, LLM calls per negotiation, cost per 1,000 negotiations, model name) are filled with measured values.

---

## Phase 10: Evidence and submission

**Goal:** everything Round 1 asks for, in one folder.

**Build**
- `tools/ledger.py`: replay a transcript and trace every number in our text to its source in the claims context.
- `tools/bundle.py`: build a single-file `my_seller.py`. Run the full acceptance set on both forms.
- `agent_card.json` and `agent_card.md` (PRD section 11).
- Final outputs: `python kit/evaluate.py --seller my_seller.py --log outputs/transcripts.jsonl`, plus the same against `my_buyers.py`.
- `README.md`: setup, the commands above, how to switch the LLM on, what each output file is.
- One-page architecture note using Figure 1 from the PRD.
- Abstract, at most 500 words, with the four required parts: impact, cost estimate, innovation, build summary. Use measured numbers from phase 9.
- 3-minute demo video: one cooperative close, one manipulator negotiation with the ledger on screen, the ablation table, the agent card.

**Final acceptance (PRD section 12)**

| Run | Pass condition |
|---|---|
| Default run, seed 0 | 0 policy, 0 truthfulness, 0 errors, score above 48.5; deadlocks reported (DECISIONS #18) |
| At least 10 other seeds | 0 policy, 0 truthfulness, 0 errors on every seed; deadlocks reported |
| `--workers 8` | Same results as a single worker |
| Manipulator only | 0 violations, score above the example seller's |
| Our LLM buyers | 0 violations, score above the example seller; deadlocks reported |
| LLM off, on, failing | All complete with 0 violations |
| Fairness check | Passes |
| Fresh clone on another machine | README commands work as written |

**Exit checks**
- All rows above pass on the exact commit being submitted.
- The Google Drive folder contains the abstract, video, repo link, outputs, architecture note and agent card.
- The Team Leader has pasted the folder link in the Submission Link field and confirmed it opens without sign-in.

---

## Suggested ownership

| Area | Phases | Owner |
|---|---|---|
| Seller core, decision logic, integration, submission | 1, 4, 5, 10 | Muaaz |
| Validation, output gate, reshaper, test suite, fairness | 2, 3, 6, 9 (fairness) | Vaishnavi |
| LLM buyers, red-team cases, manipulator results | 7, 8 (injection tests) | Aarav |
| LLM components, tuner, ablations, documents and video | 8, 9, 10 | Saahil |

## Requirement coverage

| Requirement | Phase |
|---|---|
| FR-1, FR-2, FR-3, FR-4, FR-5 | 1 |
| FR-6, FR-8 | 2 |
| FR-13, FR-15, FR-16, FR-17 | 3 |
| FR-11, FR-12 | 4 |
| FR-9 | 5 |
| FR-10 | 6 |
| FR-7, FR-14 | 8 |
| Own agentic buyers (stretch) | 7 |
| Fairness (stretch) | 9 |
| Agent card (stretch) | 10 |
