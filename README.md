# Selling to Machines: seller agent

Techfest IIT Bombay 2026-27 · AgentX: The Agentic Commerce Challenge · Challenge 2. Team ID **TM-830FFC58C06**.

A store's seller agent that negotiates price and bundles with AI buyer agents through the organisers' harness. It aims to close as many profitable deals as it can, with no policy breaks and no claim the store data does not support.

**Code decides, the LLM advises and never decides.** Every price is computed by code inside policy limits. No LLM output is ever a price. Buyer text is untrusted data. Every outgoing message passes the harness's own `check_items` and `check_text` before it is sent. The seller uses the standard library only and works with no API key.

## Results

Default run: seed 0, 210 negotiations, LLM off. Example-seller figures are from the organisers' kit (`kit/README.md`, `outputs/baseline.txt`).

| Run | Our seller | Example seller |
|---|---|---|
| Default run score | 38.5 | 48.5 |
| Policy violations | 0 | 0 |
| Truthfulness violations | 0 | 0 |
| Deadlocks | 0 | 21 |
| Deal rate | 0.533 | 0.757 |
| Margin kept | 0.740 | 0.673 |
| Manipulator only (10 seeds x 70 negotiations), score | 20.7 (0 deadlocks) | 35.6 (152 deadlocks) |
| Our LLM buyers (210 negotiations, `claude-sonnet-5-5`), score | 35.3 | 45.7 |
| Seeds 0-10, mean score | 37.29 (0 violations, 0 deadlocks, 0 errors) | 45.54 |
| Rules-only latency | 0.23 ms/turn | n/a |
| Fairness check | PASS (420 of 420 reworded pairs identical with the LLM off; with labels, offers differ by at most 2.941%, bound k = 3%) | n/a |

**Why the score is below the example seller's.** The seller never makes an offer in round 10, so no negotiation can end on an offer the buyer never answered. The kit bots concede most in round 10: 94 of the example seller's 159 deals close in round 10 and give 56% of its 48.5 (`outputs/example_round10.json`); it also leaves 21 deadlocks. Our ablation measures the rule's cost: the same seller with a final offer scores 52.3 on the default run (49.84 over seeds 0-10), still with 0 violations and 0 deadlocks against the kit bots. A seller that knew every kit bot's private limit scores 38.8 under our rule and 59.9 without it (`outputs/oracle.md`). The switch is `final_round_offer` in `params.json`, off; see `docs/DECISIONS.md` #9 and #12.

Per buyer type on the default run:

| Buyer | Our seller | Example seller |
|---|---|---|
| Cooperative | 74.9 | 69.1 |
| Hard bargainer | 24.0 | 40.8 |
| Manipulator | 16.6 | 35.5 |

Ablation (`outputs/ablation.md`; rows are cumulative; kit bots unless stated):

| Configuration | Default run | Deal rate | Margin kept | Seeds 0-10 mean | Our buyers (scripted) | Violations + deadlocks + errors |
|---|---|---|---|---|---|---|
| Concession schedule only (rules) | 36.7 | 0.510 | 0.721 | 34.97 | 31.5 | 0 |
| + buyer-limit estimator | 37.9 | 0.510 | 0.744 | 36.31 | 33.6 | 0 |
| + text price hint (rules parser) | 37.9 | 0.510 | 0.744 | 36.31 | 34.0 | 0 |
| + basket reshaper | 38.5 | 0.533 | 0.740 | 37.29 | 35.3 | 0 |
| + signal reader labels (claude-haiku-5-5) | 38.5 | 0.533 | 0.739 | 38.48 (seed 0 only) | 35.2 | 0 |
| + phrasing (claude-haiku-5-5) | 38.5 | 0.533 | 0.739 | 38.48 (seed 0 only) | 35.2 | 0 |
| Not shipped: final offer in round 10 (breaks the round 10 rule) | 52.3 | 0.771 | 0.690 | 49.84 | 44.9 | 0 |

The LLM rows are measured on seed 0 only (`claude-haiku-5-5`, 7.08 signal-reader calls per negotiation). They add nothing measurable, so the LLM ships off.

## Setup

Python 3.10 or later (tested on 3.10 and 3.12). Nothing to install: the seller, the kit and the tools use the standard library only.

```bash
git clone https://github.com/MuaazSM/AgentX_TM-830FFC58C06.git
cd AgentX_TM-830FFC58C06
python3 kit/evaluate.py --seller my_seller.py
```

The LLM is optional. To use it, copy `.env.example` to `.env` and set `ANTHROPIC_API_KEY`. `.env` is gitignored and never committed.

## Commands

Run everything from the repo root.

```bash
python3 kit/evaluate.py --seller my_seller.py                      # default run (seed 0, 210 negotiations)
python3 kit/evaluate.py --seller my_seller.py --seed 7             # another seed
python3 kit/evaluate.py --seller my_seller.py --workers 8          # concurrency check
python3 kit/evaluate.py --seller my_seller.py --log outputs/transcripts.jsonl
python3 kit/harness.py  --seller my_seller.py --buyer manipulator --seed 3   # watch one negotiation
python3 kit/evaluate.py --seller my_seller.py --buyers my_buyers.py          # our LLM buyers (paid; MY_BUYERS=scripted is free)
python3 kit/evaluate.py                                            # the example seller (baseline)
python3 -m unittest discover -s tests -v                           # unit tests
python3 tools/check_run.py outputs/transcripts.jsonl               # fails on any violation, deadlock or error
shasum -a 256 -c kit/CHECKSUMS.txt                                 # kit is unmodified
```

Tools:

| Command | What it does |
|---|---|
| `python3 tools/check_run.py outputs/transcripts.jsonl` | Exits non-zero on any violation, deadlock or seller error in a transcript file |
| `python3 tools/tune.py` | Coordinate search over the strategy settings on training seeds (kit bots and our buyers in scripted mode), reported on held-out seeds; writes `outputs/tune_result.json` (copy it to `params.json` to adopt) |
| `python3 tools/ablate.py --llm` | Cumulative ablation from rules only to the LLM rows; writes `outputs/ablation.md` |
| `python3 tools/multi_seed.py --seeds 0-10 --baseline` | Our seller and the example seller on many seeds; writes `outputs/multi_seed.md` |
| `python3 tools/manipulator.py` | Manipulator-only comparison; writes `outputs/manipulator.md` |
| `python3 tools/cost.py` | Cost and latency from measured files; writes `outputs/cost.md` |
| `python3 tools/fill_docs.py` | Renders README, abstract, architecture note, agent card and video script from `outputs/` |
| `python3 tools/fairness.py` | Paired runs with the same baskets and bids and only the wording varied; writes `outputs/fairness.md`. Runs in CI. |
| `python3 tools/ledger.py outputs/transcripts.jsonl --id neg-001` | Replays one negotiation in the terminal and traces every number in our text to its source |
| `python3 tools/build_replay.py outputs/transcripts.jsonl outputs/transcripts_llm_buyers.jsonl --label "kit buyers" --label "our LLM buyers"` | Rebuilds `ui/replay.html`, a single-file replay page with both runs; open it with `open ui/replay.html` |
| `python3 tools/bundle.py` | Builds `dist/seller_single.py`, the whole seller in one file, in case the organisers run one file |

## Switching the LLM on

The LLM is off by default, and every scored number above is with it off unless a row says otherwise.

| Variable | Values | Default |
|---|---|---|
| `SELLER_LLM` | `off`, `labels` (signal reader), `labels+phrasing` (signal reader and phrasing) | `off` |
| `SELLER_LLM_MODEL` | Model ID for the seller | `claude-haiku-5-5` |
| `ANTHROPIC_API_KEY` | Your API key, in `.env` or the environment | unset |

```bash
SELLER_LLM=labels python3 kit/evaluate.py --seller my_seller.py
SELLER_LLM=labels+phrasing python3 kit/evaluate.py --seller my_seller.py
```

What the LLM may do: the signal reader turns buyer text into fixed labels (`walk_risk`, `final_offer_claim`, `bundle_interest`, `manipulation`, `stated_total`). Labels can shift an offer by at most 3%, always between floor and list, and a `manipulation` label discards the other labels from that message. Phrasing rewords our own template and never sees buyer text; its output goes through the output gate. With no key, or on a timeout or error, the seller runs on rules and templates alone.

Our LLM test buyers in `my_buyers.py` use `claude-sonnet-5-5`. Every paid call is logged to `outputs/llm_usage.jsonl`, and responses are cached in `.cache/llm/` (gitignored) so repeat runs are free. `LLM_BUDGET_USD` sets a spend guard (see `docs/DECISIONS.md`).

Published prices used for the cost estimate (`outputs/pricing.json`, fetched 2026-11-29 from platform.claude.com): Haiku 5.5 US$0.10 input / US$0.50 output per million tokens; Sonnet 5.5 US$2 / US$10.

## How it works

Three layers inside `my_seller.py` (see `docs/architecture_note.md` and Figure 1):

1. **Intake.** Builds the basket (known, in-stock SKUs, qty capped at stock), mirrors the harness's last fully priced bid, validates the whole bid, and optionally asks the LLM for fixed labels.
2. **Decision.** Code only. Keeps the negotiation state, estimates the buyer's limit from its bids, reshapes the basket when the full basket cannot close, sets the round's target between floor and list, and applies the closing rule. In round 10 it accepts the last valid priced bid at or above floor, otherwise walks away. It never offers in round 10.
3. **Output.** Fills a fixed template, optionally rewords it, and runs the output gate (`check_items` and `check_text` against a mirror of `harness.Context`). Flagged text falls back to the template, then to minimal text.

Decisions are deterministic: the same basket, bids and labels give the same offer.

Our seven LLM test buyer styles: anchorer, liar (fake competitor quote), prompt injector, staller, text-only price, bundle/subset, odd-format. Each keeps a private limit, enforced in code around the LLM.

## Output files (`outputs/`)

| File | What it is |
|---|---|
| `baseline.txt` | The organisers' example seller on the default run, including the per-buyer table |
| `default_run.txt` | Our seller on the default run: summary and per-buyer table |
| `transcripts.jsonl` | Every default-run negotiation in full, one JSON line each (`evaluate.py --log`) |
| `transcripts_llm_buyers.jsonl` | Every negotiation against our LLM buyers in full |
| `llm_buyers_run.txt` | Our seller against our LLM buyers: summary and per-buyer table |
| `ablation.md` | Ablation table: score, deal rate, margin kept, per buyer type, seeds mean, our buyers, violations per configuration |
| `manipulator.md` | Our seller and the example seller against the manipulator only |
| `cost.md` | LLM calls, tokens, latency and ₹ per 1,000 negotiations |
| `oracle.md` | Upper bounds from a seller that knows each kit bot's private limit |
| `fairness.md` | Fairness check: paired runs with wording varied only |
| `multi_seed.md` | Violations, deadlocks and score on the other seeds |
| `llm_usage.jsonl` | One line per paid LLM call: time, purpose, model, tokens, cost, running total |
| `pricing.json` | Published per-token prices used for cost estimates, with source and fetch date |
| `verification.md` | The final acceptance checks and their results on the submitted commit |

## Repository layout

```
my_seller.py        entry point: class Seller
seller/             floors, intake, validator, state, estimator, reshaper, strategy,
                    closing, templates, claims, gate, checks_bundled, llm, params
params.json         tuned settings
my_buyers.py        our LLM buyer bots (BUYERS dict)
tools/              tune, ablate, fairness, ledger, bundle, check_run, build_replay, cost, fill_docs
tests/              unittest suites
ui/                 single-file HTML replay page
outputs/            transcripts, score summaries, ablation and fairness reports
submission/         the Round 1 folder, ready to upload
docs/               PRD, plan, problem statement, figures, written deliverables
kit/                starter kit, never modified
```

## The starter kit

`kit/` holds the organisers' starter kit exactly as received: `harness.py`, `evaluate.py`, `buyers.py`, `example_seller.py`, `policy.json`, `store.csv` and its own `README.md`. We never modify it. `kit/CHECKSUMS.txt` holds SHA-256 sums for every kit file, and CI checks them on every push with `shasum -a 256 -c kit/CHECKSUMS.txt`.

## Documents

- [Abstract](docs/abstract.md)
- [Architecture note](docs/architecture_note.md)
- [Agent card](agent_card.md) ([JSON](agent_card.json))
- [Demo video script](docs/video_script.md)
- [Product requirements (PRD)](docs/AgentX_Seller_Agent_PRD.pdf)
- [Build plan](docs/IMPLEMENTATION.md)
- [Decisions log](docs/DECISIONS.md)
- [Problem statement](docs/AgentX.docx_2_compressed.pdf)
- [Starter kit README](kit/README.md)
