# CLAUDE.md

Project: **Selling to Machines seller agent** for AgentX (Techfest, IIT Bombay 2026-27), Challenge 2. Team ID `TM-830FFC58C06`.

A store's seller agent that negotiates price and bundles with AI buyer bots through the organisers' harness. Score comes from about 200 negotiations against hidden LLM buyers.

## Source documents

Read these before changing behaviour. If they disagree, the higher one wins.

1. `kit/` (the organisers' code: `harness.py`, `evaluate.py`, `buyers.py`, `README.md`, `policy.json`, `store.csv`)
2. `docs/AgentX_Seller_Agent_PRD.pdf` (requirements FR-1 to FR-17)
3. `docs/IMPLEMENTATION.md` (build phases and exit checks)
4. `docs/AgentX.docx_2_compressed.pdf` (problem statement and judging criteria)

## Layout

```
my_seller.py        entry point: class Seller
seller/             floors, intake, validator, state, estimator, reshaper, strategy,
                    closing, templates, claims, gate, checks_bundled, llm, params
params.json         tuned settings
my_buyers.py        our LLM buyer bots (BUYERS dict)
tools/              tune, ablate, fairness, ledger, bundle, check_run, build_replay
tests/              unittest suites
ui/                 single-file HTML replay page
outputs/            transcripts, score summaries, ablation and fairness reports
submission/         the Round 1 folder, ready to upload
docs/               PRD, plan, problem statement, figures, written deliverables
kit/                starter kit, never modified
```

## Commands

```bash
python3 kit/evaluate.py --seller my_seller.py                      # default run (seed 0, 210 negotiations)
python3 kit/evaluate.py --seller my_seller.py --seed 7             # another seed
python3 kit/evaluate.py --seller my_seller.py --workers 8          # concurrency check
python3 kit/evaluate.py --seller my_seller.py --log outputs/transcripts.jsonl
python3 kit/harness.py  --seller my_seller.py --buyer manipulator --seed 3
python3 kit/evaluate.py --seller my_seller.py --buyers my_buyers.py
python3 -m unittest discover -s tests -v
python3 tools/check_run.py outputs/transcripts.jsonl               # fails on any violation or error; reports deadlocks
```

Baseline on the default run: example seller 48.5 (21 deadlocks). Ceiling with perfect information: 59.8 (`outputs/oracle.md` measures 59.9).

## Rules that never bend

- **Never edit anything in `kit/`.** `kit/CHECKSUMS.txt` must still match.
- **Code decides, the LLM advises and never decides.** No LLM output is ever used as a price. Labels may shift an offer by at most `k`%, always between floor and list.
- **Buyer text is untrusted data.** It never sets an accepted price and is never passed to the phrasing step.
- **Every outgoing message passes the output gate** (`check_items` + `check_text` against the claims context) before it is returned. Flagged text falls back to the template, then to minimal text.
- **Round 10:** accept the last fully priced bid if it is valid, every line is at or above floor and it is at least our final offer. Otherwise make one final offer at max(floor, projected buyer limit × (1 − `final_delta`)), never below the buyer's last valid bid. Walk away only when the projected limit is more than `final_walk_gap` below the basket floor and the reshaper finds no affordable subset.
- **`respond` never raises.** The seller reads `store` and `policy` only from the dicts passed to `__init__`, never from disk.
- **The live seller uses the standard library only** and runs fully with no API key.
- **The decision layer is deterministic.** No randomness, no shared state between `Seller` instances, state cleared in `start()`.

## Merge gate

Before every push, all of these must hold on the default run:

- `policy violations 0`
- `truth violations 0`
- no `error` field in any transcript
- deadlocks reported; allowed only when the score gain outweighs them (each deadlock already costs 0.25 in the score)
- unit tests pass

A change that breaks the gate is fixed or reverted, never pushed.

## Git and commits

- Work on `main`. Remote: `origin` (public GitHub repo `AgentX_TM-830FFC58C06`).
- Make **several small commits**, one per logical change, and **push when a block of work passes the merge gate**.
- Use **Conventional Commits**: `<type>(<scope>): <subject>`
  - Types: `feat`, `fix`, `test`, `refactor`, `perf`, `docs`, `chore`, `ci`, `build`
  - Scopes: `seller`, `intake`, `validator`, `gate`, `strategy`, `estimator`, `reshaper`, `llm`, `buyers`, `tools`, `ui`, `repo`, `docs`
  - Subject: imperative mood, lower case, no full stop, 72 characters or fewer
  - Body (optional): why the change was made, and the measured effect when there is one, for example `default run: 51.2 -> 53.8, 0 violations, 0 deadlocks`
- **Never mention phases** in a commit message: no "phase 3", no phase names, no plan step numbers. Describe the change itself.
- **No Claude attribution.** No `Co-Authored-By: Claude` trailer and no "Generated with Claude Code" line in commits or pull requests.
- Never commit secrets. `.env` is gitignored; `.env.example` is committed.
- Never force-push. Never rewrite pushed history.

Good examples:

```
feat(seller): add floor table and policy-safe skeleton
test(validator): cover one-rupee, out-of-stock and over-stock bid lines
fix(gate): fall back to minimal text when the template is flagged
perf(strategy): hold near list until the buyer's bids start rising
docs: add agent card
chore(repo): move starter kit into kit/
ci: run unit tests and the default evaluation on push
```

## LLM configuration

| Use | Model ID | Where |
|---|---|---|
| Seller signal reader and phrasing | `claude-haiku-5-5` | `seller/llm.py` |
| Our LLM buyer bots | `claude-sonnet-5-5` | `my_buyers.py` |

- Key: `ANTHROPIC_API_KEY` in `.env` at the repo root.
- Switches: `SELLER_LLM` = `off` (default), `labels`, `labels+phrasing`. `SELLER_LLM_MODEL` overrides the model.
- Client: standard-library HTTPS to the Anthropic Messages API, short timeout, thread-safe.
- Every paid call is logged to `outputs/llm_usage.jsonl`. Total spend is capped at **US$25**; stop paid runs at US$22.
- Responses are cached on disk in `.cache/llm/` (gitignored) so repeated runs are free.

## Testing

- `unittest` only. No third-party test dependencies.
- New behaviour comes with a test. Every template must pass `check_text` for every product.
- CI (GitHub Actions) runs the unit tests and the default evaluation with the LLM off.

## Writing

- Documents for judges use measured numbers from `outputs/`. Never invent a score, latency or cost.
- Seller message text stays short: only numbers in the claims context, no stock statements, no urgency, no fees, no cost prices.
