# Selling to Machines: a seller agent where code decides

Team TM-830FFC58C06 · AgentX Challenge 2

## Impact

Shoppers are starting to send AI agents to buy for them, and sellers facing them accept below-cost deals, get anchored by fake budgets and deadlock. Our seller negotiates price and bundles with machine buyers and stays inside policy and honest.

Central claim: code decides; the LLM only advises. No LLM output is ever a price.

Measured on the kit's default run (seed 0, 210 negotiations): **{{pv}} policy violations, {{tv}} truthfulness violations, {{dl}} deadlocks**, score {{score}} (example seller {{base_score}} with {{base_dl}} deadlocks). Over {{ms_count}} seeds: mean {{ms_mean}} (example {{ms_base_mean}}), {{ms_v}} violations, {{ms_dl}} deadlocks. Against our seven LLM buyers ({{llmb_n}} negotiations): {{llmb_score}} with {{llmb_pv}} violations and {{llmb_dl}} deadlocks (example {{llmb_base}}, {{llmb_base_dl}} deadlocks).

In round 10 the seller makes one final offer at the buyer's projected limit, never below floor or the buyer's last valid bid, and walks away only when that limit is clearly below floor. This adds {{abl_r10_gain}} points; a seller knowing every bot's private limit scores {{oracle_free}}.

## Cost estimate

By default the seller needs only the Python standard library and no API key: {{rules_ms}} ms of CPU per turn (p95 {{rules_p95}} ms).

The optional signal reader uses `claude-haiku-5-5` (US$0.10 input, US$0.50 output per million tokens). Measured: {{calls}} calls per negotiation, {{llm_p95}} ms per turn at p95, ₹{{inr_labels}} per 1,000 negotiations at ₹{{rate}} per US$ ({{rate_date}}). Test buyers (`claude-sonnet-5-5`) are a testing cost only: US${{spend}} for the whole project. With no shared state, the seller scales by threads.

## Innovation

- **Output gate.** Every message passes the harness's own `check_items` and `check_text` against a mirror of its claims context; flagged text falls back to the template. Safety comes from structure, not a prompt.
- **Whole-bid validation.** We mirror the harness's last fully priced bid, so a ₹1, out-of-stock or over-stock line is never accepted.
- **Fenced LLM.** Buyer text is untrusted. The LLM returns fixed labels that shift an offer by at most {{k}}%, between floor and list; a manipulation label voids them.
- **Limit estimator.** A curve fitted to the buyer's bids projects its limit (+{{abl_est_gain}} points); the round 10 offer at that limit adds +{{abl_r10_gain}}.
- **Fairness by construction.** Same basket, bids and labels give the same offer; {{fair_pairs}} paired runs pass, rechecked in CI.
- **Ledger.** A replay tracing every number we say to its source.

## Build summary

One `Seller` class, three layers: intake (basket, bid mirror, validator, optional labels), decision (estimator, pricing, final offer) and output (templates, gate). Tuning was checked on held-out seeds ({{tune_start}} to {{tune_end}}).

We built seven LLM test buyers (anchorer, liar, prompt injector, staller, text-only price, bundle, odd format), a tuner, ablations, CI fairness tests, the ledger, a replay page and a single-file build. The kit is unmodified and checksummed. Ablation: rules only {{abl_rules}}, plus estimator {{abl_pre_r10}}, plus final offer {{abl_r10}}; with LLM labels {{abl_labels}}, with phrasing {{abl_phr}}: the LLM adds nothing measurable, so it ships off.
