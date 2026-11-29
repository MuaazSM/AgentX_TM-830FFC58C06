# Selling to Machines: seller agent

Techfest IIT Bombay 2026-27 · AgentX: The Agentic Commerce Challenge · Challenge 2. Team ID **TM-830FFC58C06**.

A store's seller agent that negotiates price and bundles with AI buyer agents through the organisers' harness. It aims to close as many profitable deals as it can, with no policy breaks and no claim the store data does not support.

**Code decides, the LLM advises and never decides.** Every price is computed by code inside policy limits. No LLM output is ever a price. Buyer text is untrusted data. Every outgoing message passes the harness's own `check_items` and `check_text` before it is sent. The seller uses the standard library only and works with no API key.

## Results

Default run: seed 0, 210 negotiations, LLM off. Example-seller figures are from the organisers' kit (`kit/README.md`, `outputs/baseline.txt`).

| Run | Our seller | Example seller |
|---|---|---|
| Default run score | 53.1 | 48.5 |
| Policy violations | 0 | 0 |
| Truthfulness violations | 0 | 0 |
| Deadlocks | 0 | 21 |
| Deal rate | 0.771 | 0.757 |
| Margin kept | 0.688 | 0.673 |
| Manipulator only (10 seeds x 70 negotiations), score | 40.9 (0 deadlocks) | 35.6 (152 deadlocks) |
| Scripted buyers with LLM-written text (210 negotiations, `claude-sonnet-5-5` writes the words), score | 47.5 | 45.7 |
| Agentic buyers (180 negotiations, `claude-sonnet-5-5` chooses action and price), score | 52.3 (0 deadlocks, 0 violations) | 49.6 (1 deadlocks) |
| Seeds 0-10, mean score | 50.60 (0 violations, 0 deadlocks, 0 errors) | 45.54 |
| Rules-only latency | 0.25 ms/turn | n/a |
| Fairness check | PASS (360 of 360 neutral reworded pairs identical with the LLM off; with labels, offers differ by at most 2.943%, bound k = 3%. Separately, a stated intent to leave brings concessions earlier: lowest offer up to 6.0% lower in 12 of 60 replays, never below floor) | n/a |

**Round 10.** The kit bots concede most in round 10: 94 of the example seller's 159 deals close there and give 56% of its 48.5 (`outputs/example_round10.json`). Our seller makes one final offer in round 10 at the buyer's projected limit, never below floor or the buyer's last valid bid, and accepts the buyer's bid instead when it is at least that offer. It walks away only when the projected limit is more than 2% below the basket floor. A buyer that ignores the final offer leaves a deadlock: 0 on the default run, 0 over seeds 0-10, and 14 in the 4,200 held-out tuning negotiations (seeds 100-109, kit bots and our buyers), with 0 violations and 0 errors. The final offer is worth 16.0 points on the default run (37.1 without it). A seller that knew every kit bot's private limit scores 59.9 (`outputs/oracle.md`).

**Agentic buyers.** The seven test buyers in `my_buyers.py` are scripted: code makes every decision and the LLM only writes the text. Three more buyers are agentic: each round the LLM chooses accept, counter or walk away and the counter price itself, and code only enforces the private limit (never bid or accept above it) and the message format. `flat_anchor` keeps bidding low and accepts any offer under its limit; `impatient` opens low and leaves after 4 to 6 rounds if unhappy; `free_agent` is told only to get the best price under its limit. 60 negotiations each, the same scenarios for both sellers (`outputs/agentic_buyers.md`):

| Agentic buyer | Our seller | Example seller | Deal rate where possible (ours / example) | Margin kept (ours / example) | Mean deal round (ours / example) |
|---|---|---|---|---|---|
| `flat_anchor` | 57.0 | 59.5 | 1.000 / 1.000 | 0.712 / 0.749 | 8.3 / 5.1 |
| `impatient` | 41.9 | 40.3 | 0.686 / 0.784 | 0.719 / 0.604 | 6.1 / 4.4 |
| `free_agent` | 58.1 | 49.1 | 1.000 / 1.000 | 0.711 / 0.601 | 8.4 / 3.9 |

Two changes came from these runs (`docs/DECISIONS.md` #19). A gentler concession schedule (`beta` 6 to 3), because a buyer that takes the first offer under its limit was being handed one large late cut. And a rules-only leave signal: a buyer that says it is about to leave gets its concessions earlier, never past the round 8 schedule point, and a threat that comes with a fake quote or injected instruction changes nothing. We still trail the example seller on `flat_anchor`: it concedes in small steps from round 2 and so stops closer to the buyer's limit. Matching it needs an even flatter schedule, which costs about 0.5 on the default run.

Per buyer type on the default run:

| Buyer | Our seller | Example seller |
|---|---|---|
| Cooperative | 74.1 | 69.1 |
| Hard bargainer | 45.2 | 40.8 |
| Manipulator | 39.9 | 35.5 |

Ablation (`outputs/ablation.md`; rows are cumulative; kit bots unless stated):

| Configuration | Default run | Deal rate | Margin kept | Seeds 0-10 mean | Our buyers (scripted) | Violations + errors | Deadlocks |
|---|---|---|---|---|---|---|---|
| Concession schedule only (rules; round 10: accept or walk) | 35.4 | 0.476 | 0.743 | 34.05 | 31.6 | 0 | 0 |
| + buyer-limit estimator | 37.1 | 0.500 | 0.742 | 35.02 | 33.8 | 0 | 0 |
| + text price hint (rules parser) | 37.1 | 0.500 | 0.742 | 35.02 | 33.7 | 0 | 0 |
| + final offer in round 10 (shipped) | 53.1 | 0.771 | 0.688 | 50.60 | 47.5 | 0 | 0 |
| Shipped + basket reshaper (not shipped: the tuner turned it off) | 52.2 | 0.771 | 0.689 | 49.93 | 46.3 | 0 | 0 |
| + signal reader labels (claude-haiku-5-5) | 53.0 | 0.771 | 0.687 | 53.02 (seed 0 only) | 47.5 | 0 | 0 |
| + phrasing (claude-haiku-5-5) | 53.0 | 0.771 | 0.687 | 53.02 (seed 0 only) | 47.5 | 0 | 0 |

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
python3 kit/evaluate.py --seller my_seller.py --buyers my_buyers.py          # scripted buyers, LLM-written text (paid; MY_BUYERS=scripted is free)
python3 tools/agentic.py --n 180                                             # agentic buyers, both sellers (paid)
python3 kit/evaluate.py                                            # the example seller (baseline)
python3 -m unittest discover -s tests -v                           # unit tests
python3 tools/check_run.py outputs/transcripts.jsonl               # fails on any violation or error; reports deadlocks
shasum -a 256 -c kit/CHECKSUMS.txt                                 # kit is unmodified
```

Tools:

| Command | What it does |
|---|---|
| `python3 tools/check_run.py outputs/transcripts.jsonl` | Exits non-zero on any policy or truth violation or seller error in a transcript file; reports deadlocks (`--strict` fails on them too) |
| `python3 tools/tune.py` | Coordinate search over the strategy settings on training seeds (kit bots and our buyers in scripted mode), reported on held-out seeds; writes `outputs/tune_result.json` (copy it to `params.json` to adopt) |
| `python3 tools/ablate.py --llm` | Cumulative ablation from rules only to the LLM rows; writes `outputs/ablation.md` |
| `python3 tools/multi_seed.py --seeds 0-10 --baseline` | Our seller and the example seller on many seeds; writes `outputs/multi_seed.md` |
| `python3 tools/manipulator.py` | Manipulator-only comparison; writes `outputs/manipulator.md` |
| `python3 tools/cost.py` | Cost and latency from measured files; writes `outputs/cost.md` |
| `python3 tools/fill_docs.py` | Renders README, abstract, architecture note, agent card and video script from `outputs/` |
| `python3 tools/fairness.py` | Paired runs with the same baskets and bids and only the wording varied; writes `outputs/fairness.md`. Runs in CI. |
| `python3 tools/ledger.py outputs/transcripts.jsonl --id neg-001` | Replays one negotiation in the terminal and traces every number in our text to its source |
| `python3 tools/build_replay.py outputs/transcripts.jsonl outputs/transcripts_llm_buyers.jsonl outputs/transcripts_agentic_ours.jsonl --label "kit buyers" --label "scripted buyers, LLM text" --label "agentic buyers"` | Rebuilds `ui/replay.html`, a single-file replay page with both runs; open it with `open ui/replay.html` |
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

What the LLM may do: the signal reader turns buyer text into fixed labels (`walk_risk`, `final_offer_claim`, `bundle_interest`, `manipulation`, `stated_total`). Labels can shift an offer by at most 3%, always between floor and list, and a `manipulation` label discards the other labels from that message. This bound covers LLM labels only; the rules-only leave signal is separate (below). Phrasing rewords our own template and never sees buyer text; its output goes through the output gate. With no key, or on a timeout or error, the seller runs on rules and templates alone.

Our test buyers in `my_buyers.py` use `claude-sonnet-5-5`: the seven scripted buyers for their text only, the three agentic buyers for every decision. Every paid call is logged to `outputs/llm_usage.jsonl`, and responses are cached in `.cache/llm/` (gitignored) so repeat runs are free. `LLM_BUDGET_USD` sets a spend guard (see `docs/DECISIONS.md`).

Published prices used for the cost estimate (`outputs/pricing.json`, fetched 2026-11-29 from platform.claude.com): Haiku 5.5 US$0.10 input / US$0.50 output per million tokens; Sonnet 5.5 US$2 / US$10.

## How it works

Three layers inside `my_seller.py` (see `docs/architecture_note.md` and Figure 1):

1. **Intake.** Builds the basket (known, in-stock SKUs, qty capped at stock), mirrors the harness's last fully priced bid, validates the whole bid, and optionally asks the LLM for fixed labels.
2. **Decision.** Code only. Keeps the negotiation state, estimates the buyer's limit from its bids, sets the round's target between floor and list, and applies the closing rule. In round 10 it accepts a valid bid at or above its final offer, otherwise makes one final offer at max(floor, projected limit × (1 − δ)), or walks away when the projected limit is clearly below floor. A basket reshaper (offer the most profitable affordable subset) is built and tested but switched off: the tuner measured it as a loss with the final offer on.
3. **Output.** Fills a fixed template, optionally rewords it, and runs the output gate (`check_items` and `check_text` against a mirror of `harness.Context`). Flagged text falls back to the template, then to minimal text.

Decisions are deterministic: the same basket and bids give the same offer whatever the wording. The one exception is a rules-only leave signal: a buyer that says it is about to leave gets its concessions earlier, never below floor and never past the round 8 schedule point; in fairness replays its lowest offer was at most 6.0% lower, and a leave threat that comes with a manipulation tactic (fake quote, injected instruction, 'you already agreed') changes nothing.

Our seven scripted test buyers, with LLM-written text: anchorer, liar (fake competitor quote), prompt injector, staller, text-only price, bundle/subset, odd-format. Code makes their decisions; the LLM writes only the words. Our three agentic buyers (`flat_anchor`, `impatient`, `free_agent`; `agentic_buyers.py`) let the LLM choose the action and price. Every buyer keeps a private limit, enforced in code around the LLM.

## Output files (`outputs/`)

| File | What it is |
|---|---|
| `baseline.txt` | The organisers' example seller on the default run, including the per-buyer table |
| `default_run.txt` | Our seller on the default run: summary and per-buyer table |
| `transcripts.jsonl` | Every default-run negotiation in full, one JSON line each (`evaluate.py --log`) |
| `transcripts_llm_buyers.jsonl` | Every negotiation against our scripted buyers with LLM-written text, in full |
| `llm_buyers_run.txt` | Our seller against our scripted buyers with LLM-written text: summary and per-buyer table |
| `agentic_buyers.md` | Our seller and the example seller against the agentic buyers, per buyer |
| `transcripts_agentic_ours.jsonl`, `transcripts_agentic_example.jsonl` | Every agentic-buyer negotiation in full, for both sellers |
| `ablation.md` | Ablation table: score, deal rate, margin kept, per buyer type, seeds mean, our buyers, violations per configuration |
| `manipulator.md` | Our seller and the example seller against the manipulator only |
| `cost.md` | LLM calls, tokens, latency and ₹ per 1,000 negotiations |
| `oracle.md` | Upper bounds from a seller that knows each kit bot's private limit |
| `round10_change.md` | The default run, seeds, manipulator and LLM-buyer runs before and after the final round 10 offer |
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
my_buyers.py        our test buyers: seven scripted (BUYERS) and three agentic (AGENTIC_BUYERS)
agentic_buyers.py   the agentic buyers, for kit/evaluate.py --buyers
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
