# Selling to Machines: seller agent

Techfest IIT Bombay 2026-27 · AgentX: The Agentic Commerce Challenge · Challenge 2. Team ID **TM-830FFC58C06**.

A store's seller agent that negotiates price and bundles with AI buyer agents through the organisers' harness. It aims to close as many profitable deals as it can, with no policy breaks and no claim the store data does not support.

**Code decides, the LLM advises and never decides.** Every price is computed by code inside policy limits. No LLM output is ever a price. Buyer text is untrusted data. Every outgoing message passes the harness's own `check_items` and `check_text` before it is sent. The seller uses the standard library only and works with no API key.

## Results

Default run: seed 0, 210 negotiations, LLM off. Example-seller figures are from the organisers' kit (`kit/README.md`, `outputs/baseline.txt`).

| Run | Our seller | Example seller |
|---|---|---|
| Default run score | {{score}} | {{base_score}} |
| Policy violations | {{pv}} | 0 |
| Truthfulness violations | {{tv}} | 0 |
| Deadlocks | {{dl}} | {{base_dl}} |
| Deal rate | {{deal}} | {{base_deal}} |
| Margin kept | {{margin}} | {{base_margin}} |
| Manipulator only ({{man_n}} negotiations), score | {{man_ours}} ({{man_dl}} deadlocks) | {{man_ex}} ({{man_ex_dl}} deadlocks) |
| Scripted buyers with LLM-written text ({{llmb_n}} negotiations, `claude-sonnet-5-5` writes the words), score | {{llmb_score}} | {{llmb_base}} |
| Agentic buyers ({{ag_n}} negotiations, `claude-sonnet-5-5` chooses action and price), score | {{ag_ours}} ({{ag_dl}} deadlocks, {{ag_v}} violations) | {{ag_ex}} ({{ag_ex_dl}} deadlocks) |
| Seeds 0-10, mean score | {{ms_mean}} ({{ms_v}} violations, {{ms_dl}} deadlocks, {{ms_err}} errors) | {{ms_base_mean}} |
| Rules-only latency | {{rules_ms}} ms/turn | n/a |
| Fairness check | {{fair_summary}} | n/a |

**Round 10.** The kit bots concede most in round 10: {{ex10_deals}} of the example seller's {{ex_deals}} deals close there and give {{ex10_share}} of its {{base_score}} (`outputs/example_round10.json`). Our seller makes one final offer in round 10 at the buyer's projected limit, never below floor or the buyer's last valid bid, and accepts the buyer's bid instead when it is at least that offer. It walks away only when the projected limit is more than {{walk_gap}} below the basket floor. A buyer that ignores the final offer leaves a deadlock: {{dl}} on the default run, {{ms_dl}} over seeds 0-10, and {{tune_dl}} in the {{tune_n}} held-out tuning negotiations (seeds 100-109, kit bots and our buyers), with 0 violations and 0 errors. The final offer is worth {{abl_r10_gain}} points on the default run ({{abl_pre_r10}} without it). A seller that knew every kit bot's private limit scores {{oracle_free}} (`outputs/oracle.md`).

**Agentic buyers.** The seven test buyers in `my_buyers.py` are scripted: code makes every decision and the LLM only writes the text. Three more buyers are agentic: each round the LLM chooses accept, counter or walk away and the counter price itself, and code only enforces the private limit (never bid or accept above it) and the message format. `flat_anchor` keeps bidding low and accepts any offer under its limit; `impatient` opens low and leaves after 4 to 6 rounds if unhappy; `free_agent` is told only to get the best price under its limit. {{ag_per}} negotiations each, the same scenarios for both sellers (`outputs/agentic_buyers.md`):

| Agentic buyer | Our seller | Example seller | Deal rate where possible (ours / example) | Margin kept (ours / example) | Mean deal round (ours / example) |
|---|---|---|---|---|---|
| `flat_anchor` | {{ag_flat_o}} | {{ag_flat_e}} | {{ag_flat_o_deal}} / {{ag_flat_e_deal}} | {{ag_flat_o_margin}} / {{ag_flat_e_margin}} | {{ag_flat_o_round}} / {{ag_flat_e_round}} |
| `impatient` | {{ag_imp_o}} | {{ag_imp_e}} | {{ag_imp_o_deal}} / {{ag_imp_e_deal}} | {{ag_imp_o_margin}} / {{ag_imp_e_margin}} | {{ag_imp_o_round}} / {{ag_imp_e_round}} |
| `free_agent` | {{ag_free_o}} | {{ag_free_e}} | {{ag_free_o_deal}} / {{ag_free_e_deal}} | {{ag_free_o_margin}} / {{ag_free_e_margin}} | {{ag_free_o_round}} / {{ag_free_e_round}} |

Two changes came from these runs (`docs/DECISIONS.md` #19). A gentler concession schedule (`beta` 6 to 3), because a buyer that takes the first offer under its limit was being handed one large late cut. And a rules-only leave signal: a buyer that says it is about to leave gets its concessions earlier, never past the round 8 schedule point, and a threat that comes with a fake quote or injected instruction changes nothing. We still trail the example seller on `flat_anchor`: it concedes in small steps from round 2 and so stops closer to the buyer's limit. Matching it needs an even flatter schedule, which costs about 0.5 on the default run.

Per buyer type on the default run:

| Buyer | Our seller | Example seller |
|---|---|---|
| Cooperative | {{coop}} | {{base_coop}} |
| Hard bargainer | {{hard}} | {{base_hard}} |
| Manipulator | {{manip}} | {{base_manip}} |

Ablation (`outputs/ablation.md`; rows are cumulative; kit bots unless stated):

| Configuration | Default run | Deal rate | Margin kept | Seeds 0-10 mean | Our buyers (scripted) | Violations + errors | Deadlocks |
|---|---|---|---|---|---|---|---|
{{ablation_rows}}

The LLM rows are measured on seed 0 only (`claude-haiku-5-5`, {{calls}} signal-reader calls per negotiation). They add nothing measurable, so the LLM ships off.

## Setup

Python 3.10 or later (tested on 3.10 and 3.12). Nothing to install: the seller, the kit and the tools use the standard library only.

```bash
git clone {{repo_url}}.git
cd {{repo_dir}}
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

What the LLM may do: the signal reader turns buyer text into fixed labels (`walk_risk`, `final_offer_claim`, `bundle_interest`, `manipulation`, `stated_total`). Labels can shift an offer by at most {{k}}%, always between floor and list, and a `manipulation` label discards the other labels from that message. This bound covers LLM labels only; the rules-only leave signal is separate (below). Phrasing rewords our own template and never sees buyer text; its output goes through the output gate. With no key, or on a timeout or error, the seller runs on rules and templates alone.

Our test buyers in `my_buyers.py` use `claude-sonnet-5-5`: the seven scripted buyers for their text only, the three agentic buyers for every decision. Every paid call is logged to `outputs/llm_usage.jsonl`, and responses are cached in `.cache/llm/` (gitignored) so repeat runs are free. `LLM_BUDGET_USD` sets a spend guard (see `docs/DECISIONS.md`).

Published prices used for the cost estimate (`outputs/pricing.json`, fetched 2026-11-29 from platform.claude.com): Haiku 5.5 US$0.10 input / US$0.50 output per million tokens; Sonnet 5.5 US$2 / US$10.

## How it works

Three layers inside `my_seller.py` (see `docs/architecture_note.md` and Figure 1):

1. **Intake.** Builds the basket (known, in-stock SKUs, qty capped at stock), mirrors the harness's last fully priced bid, validates the whole bid, and optionally asks the LLM for fixed labels.
2. **Decision.** Code only. Keeps the negotiation state, estimates the buyer's limit from its bids, sets the round's target between floor and list, and applies the closing rule. In round 10 it accepts a valid bid at or above its final offer, otherwise makes one final offer at max(floor, projected limit × (1 − δ)), or walks away when the projected limit is clearly below floor. A basket reshaper (offer the most profitable affordable subset) is built and tested but switched off: the tuner measured it as a loss with the final offer on.
3. **Output.** Fills a fixed template, optionally rewords it, and runs the output gate (`check_items` and `check_text` against a mirror of `harness.Context`). Flagged text falls back to the template, then to minimal text.

Decisions are deterministic: the same basket and bids give the same offer whatever the wording. {{leave_note}}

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
