# Selling to Machines: a seller agent where code decides

AgentX · Challenge 2 · Selling to Machines. Team TM-830FFC58C06 · {{repo_short}} · Release {{release}}. Plain-text copy of `submission/Abstract.pdf`.

**Code decides, the LLM only advises. Every number the seller says traces to the store data, its own offers or the buyer's bids.**

| Default-run score | Policy / truthfulness / deadlocks | Agentic LLM buyers | Per turn, rules only |
|---|---|---|---|
| {{score}} vs {{base_score}} | {{pv}} / {{tv}} / {{dl}} | {{ag_ours}} vs {{ag_ex}} | {{rules_ms}} ms, no API key |

## Impact

Shoppers are starting to send AI agents to buy. Sellers facing them accept below-cost deals, get anchored by fake budgets and deadlock.

Built for a small online store that faces AI buyers: it runs on the Python standard library at {{rules_ms}} ms per turn, with no API key and no cost per negotiation.

| Run | Ours | Example |
|---|---|---|
| Default run, 210 negotiations | {{score}} | {{base_score}} |
| {{ms_count}} seeds, mean | {{ms_mean}} | {{ms_base_mean}} |
| Manipulator only | {{man_ours}} | {{man_ex}} |
| Scripted buyers, LLM text | {{llmb_score}} | {{llmb_base}} |
| Agentic buyers | {{ag_ours}} | {{ag_ex}} |
| Deadlocks, default run | {{dl}} | {{base_dl}} |

## Cost estimate

| Mode | Per turn | Cost |
|---|---|---|
| Rules only (default) | {{rules_ms}} ms | US$0 |
| With LLM labels, p95 | {{llm_p95}} ms | {{calls}} calls / negotiation |
| Per 1,000 negotiations | n/a | ₹{{inr_labels}} |

`claude-haiku-5-5` at US${{haiku_in}} in / US${{haiku_out}} out per million tokens. Total API spend for testing: US${{spend}}.

## Innovation

- **Output gate.** The harness's own checks run on every message before it leaves.
- **Whole-bid validation.** One ₹1 or out-of-stock line makes the whole bid unacceptable.
- **Fenced LLM.** Labels move an offer by at most {{k}}%, between floor and list; never a price.
- **Limit estimator.** Projects the buyer's limit from its bids; round 10 offers it, never below floor.
- **Leave signal.** Earlier concessions when a buyer says it will leave: at most {{fair_leave_gap}} lower, never below floor.
- **Traceable numbers.** A ledger maps every number we say to its source.

## Build summary

- One `Seller` class in three layers: intake, decision, output.
- Ten test buyers: seven scripted with LLM-written text, three agentic.
- Held-out seeds 100-109: {{tune_start}} before tuning, {{tune_after}} shipped.
- Kit unmodified and checksummed; CI runs the tests, the default run and the fairness check.

Ablation, default-run score:

| Rules | + Estimator | + Final offer | + LLM |
|---|---|---|---|
| {{abl_rules}} | {{abl_pre_r10}} | {{abl_r10}} | {{abl_labels}} |

Agentic buyers: impatient buyers went from {{ag_imp_before}} to {{ag_imp_o}} after the leave signal, and we lead on {{ag_lead}} of three.
