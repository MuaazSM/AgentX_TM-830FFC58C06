# Selling to Machines: a seller agent where code decides

AgentX · Challenge 2 · Selling to Machines. Team TM-830FFC58C06 · github.com/MuaazSM/AgentX_TM-830FFC58C06 · Release v1.0.4. Plain-text copy of `submission/Abstract.pdf`.

**Code decides, the LLM only advises. Every number the seller says traces to the store data, its own offers or the buyer's bids.**

| Default-run score | Policy / truthfulness / deadlocks | Agentic LLM buyers | Per turn, rules only |
|---|---|---|---|
| 53.1 vs 48.5 | 0 / 0 / 0 | 52.3 vs 49.6 | 0.25 ms, no API key |

## Impact

Shoppers are starting to send AI agents to buy. Sellers facing them accept below-cost deals, get anchored by fake budgets and deadlock.

Built for a small online store that faces AI buyers: it runs on the Python standard library at 0.25 ms per turn, with no API key and no cost per negotiation.

| Run | Ours | Example |
|---|---|---|
| Default run, 210 negotiations | 53.1 | 48.5 |
| 11 seeds, mean | 50.60 | 45.54 |
| Manipulator only | 40.9 | 35.6 |
| Scripted buyers, LLM text | 47.5 | 45.7 |
| Agentic buyers | 52.3 | 49.6 |
| Deadlocks, default run | 0 | 21 |

## Cost estimate

| Mode | Per turn | Cost |
|---|---|---|
| Rules only (default) | 0.25 ms | US$0 |
| With LLM labels, p95 | 2257 ms | 7.08 calls / negotiation |
| Per 1,000 negotiations | n/a | ₹63.18 |

`claude-haiku-5-5` at US$0.10 in / US$0.50 out per million tokens. Total API spend for testing: US$18.83.

## Innovation

- **Output gate.** The harness's own checks run on every message before it leaves.
- **Whole-bid validation.** One ₹1 or out-of-stock line makes the whole bid unacceptable.
- **Fenced LLM.** Labels move an offer by at most 3%, between floor and list; never a price.
- **Limit estimator.** Projects the buyer's limit from its bids; round 10 offers it, never below floor.
- **Leave signal.** Earlier concessions when a buyer says it will leave: at most 6.0% lower, never below floor.
- **Traceable numbers.** A ledger maps every number we say to its source.

## Build summary

- One `Seller` class in three layers: intake, decision, output.
- Ten test buyers: seven scripted with LLM-written text, three agentic.
- Held-out seeds 100-109: 50.15 before tuning, 50.73 shipped.
- Kit unmodified and checksummed; CI runs the tests, the default run and the fairness check.

Ablation, default-run score:

| Rules | + Estimator | + Final offer | + LLM |
|---|---|---|---|
| 35.4 | 37.1 | 53.1 | 53.0 |

Agentic buyers: impatient buyers went from 13.3 to 41.9 after the leave signal, and we lead on two of three.
