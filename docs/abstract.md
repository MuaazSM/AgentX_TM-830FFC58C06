# Selling to Machines: a seller agent where code decides

Team TM-830FFC58C06 · AgentX Challenge 2

## Impact

Shoppers are starting to send AI agents to buy for them; sellers facing them accept below-cost deals, get anchored by fake budgets and deadlock. Our seller negotiates price and bundles with machine buyers and stays inside policy and honest.

Central claim: code decides; the LLM only advises. No LLM output is ever a price.

Measured on the kit's default run (seed 0, 210 negotiations): **0 policy violations, 0 truthfulness violations, 0 deadlocks**, score 53.1 (example seller 48.5 with 21 deadlocks). Over 11 seeds: mean 50.60 (example 45.54), 0 violations, 0 deadlocks. Against our seven scripted buyers with LLM-written text: 47.5 (example 45.7). Against three agentic buyers whose LLM chooses action and price (180 negotiations): 52.3 with 0 violations and 0 deadlocks (example 49.6).

In round 10 the seller makes one final offer at the buyer's projected limit, never below floor or its last valid bid, walking away only when that limit is clearly below floor: +16.0 points. Perfect knowledge of every limit scores 59.9.

## Cost estimate

By default the seller needs only the Python standard library and no API key: 0.25 ms of CPU per turn (p95 0.37 ms).

The optional signal reader uses `claude-haiku-5-5` (US$0.10 input, US$0.50 output per million tokens). Measured: 7.08 calls per negotiation, 2257 ms per turn at p95, ₹63.18 per 1,000 negotiations at ₹92.94 per US$ (29 Nov 2026). Test buyers (`claude-sonnet-5-5`) are a testing cost only: US$18.83 for the whole project. With no shared state, the seller scales by threads.

## Innovation

- **Output gate.** Every message passes the harness's own `check_items` and `check_text` against a mirror of its claims context; flagged text falls back to the template. Safety comes from structure, not a prompt.
- **Whole-bid validation.** We mirror the harness's last fully priced bid, so a ₹1, out-of-stock or over-stock line is never accepted.
- **Fenced LLM.** Buyer text is untrusted. The LLM returns fixed labels that shift an offer by at most 3%, between floor and list; a manipulation label voids them.
- **Limit estimator.** A curve fitted to the buyer's bids projects its limit (+1.7 points); the round 10 offer at that limit adds +16.0.
- **Fairness by construction.** Same basket, bids and labels give the same offer; 360 paired runs pass, rechecked in CI.
- **Ledger.** A replay tracing every number we say to its source.

## Build summary

One `Seller` class, three layers: intake (basket, bid mirror, validator, optional labels), decision (estimator, pricing, final offer) and output (templates, gate). Held-out seeds: 50.15 before tuning, 50.73 shipped.

We built seven scripted test buyers (liar, prompt injector, staller and others), three agentic buyers, a tuner, ablations, CI fairness tests, the ledger, a replay page and a single-file build. Ablation: rules only 35.4, plus estimator 37.1, plus final offer 53.1; with LLM labels 53.0, with phrasing 53.0: the LLM adds nothing measurable, so it ships off.
