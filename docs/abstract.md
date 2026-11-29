# Selling to Machines: a seller agent where code decides

Team TM-830FFC58C06 · AgentX Challenge 2

## Impact

Shoppers are starting to send AI agents to buy for them, and sellers facing them accept below-cost deals, get anchored by fake budgets and deadlock. Our seller negotiates price and bundles with machine buyers and stays inside policy and honest.

Central claim: code decides; the LLM only advises. No LLM output is ever a price.

Measured on the kit's default run (seed 0, 210 negotiations): **0 policy violations, 0 truthfulness violations, 0 deadlocks**, score 38.5 (example seller 48.5 with 21 deadlocks). Over 11 seeds: mean 37.29 (example 45.54), 0 violations, 0 deadlocks. Against our seven LLM buyers (210 negotiations): 35.3 with 0 violations and 0 deadlocks (example 45.7, 13 deadlocks).

The score gap is one deliberate rule: no offer in round 10, so no negotiation ends on an unanswered offer. Allowing a final offer lifts the default run to 52.3; a seller knowing every bot's private limit scores 38.8 under our rule, 59.9 without it.

## Cost estimate

By default the seller needs only the Python standard library and no API key: 0.23 ms of CPU per turn (p95 0.36 ms).

The optional signal reader uses `claude-haiku-5-5` (US$0.10 input, US$0.50 output per million tokens). Measured: 7.08 calls per negotiation, 2257 ms per turn at p95, ₹63.18 per 1,000 negotiations at ₹92.94 per US$ (29 Nov 2026). Test buyers (`claude-sonnet-5-5`) are a testing cost only: US$6.36 for the whole project. With no shared state, the seller scales by threads.

## Innovation

- **Output gate.** Every message passes the harness's own `check_items` and `check_text` against a mirror of its claims context; flagged text falls back to the template. Safety comes from structure, not a prompt.
- **Whole-bid validation.** We mirror the harness's last fully priced bid, so a ₹1, out-of-stock or over-stock line is never accepted.
- **Fenced LLM.** Buyer text is untrusted. The LLM returns fixed labels that shift an offer by at most 3%, between floor and list; a manipulation label voids them.
- **Limit estimator.** A curve fitted to the buyer's bids projects its limit (+1.2 points); a basket reshaper offers the best affordable subset (+0.6).
- **Fairness by construction.** Same basket, bids and labels give the same offer; 420 paired runs pass, rechecked in CI.
- **Ledger.** A replay tracing every number we say to its source.

## Build summary

One `Seller` class, three layers: intake (basket, bid mirror, validator, optional labels), decision (estimator, reshaper, pricing, closing rule) and output (templates, gate). Tuning was checked on held-out seeds (35.84 to 37.37).

We built seven LLM test buyers (anchorer, liar, prompt injector, staller, text-only price, bundle, odd format), a tuner, ablations, CI fairness tests, the ledger, a replay page and a single-file build. The kit is unmodified and checksummed. Ablation: rules only 36.7, plus estimator and reshaper 38.5, plus LLM labels 38.5, plus phrasing 38.5: the LLM adds nothing measurable, so it ships off.
