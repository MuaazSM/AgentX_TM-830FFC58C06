# Selling to Machines: a seller agent where code decides

Team TM-830FFC58C06 · AgentX Challenge 2

## Impact

Shoppers now send AI agents to buy; sellers facing them accept below-cost deals, get anchored by fake budgets and deadlock. Our seller negotiates price and bundles with machine buyers and stays inside policy and honest.

Central claim: code decides; the LLM only advises. No LLM output is ever a price.

Default run (seed 0, 210 negotiations): **{{pv}} policy violations, {{tv}} truthfulness violations, {{dl}} deadlocks**, score {{score}} (example seller {{base_score}} with {{base_dl}} deadlocks). Over {{ms_count}} seeds: mean {{ms_mean}} (example {{ms_base_mean}}), {{ms_v}} violations, {{ms_dl}} deadlocks. Seven scripted buyers with LLM-written text: {{llmb_score}} (example {{llmb_base}}). Three agentic buyers, whose LLM chooses action and price: {{ag_ours}}, {{ag_v}} violations, {{ag_dl}} deadlocks (example {{ag_ex}}).

In round 10 the seller makes one final offer at the buyer's projected limit, never below floor or its last valid bid, walking away only when that limit is clearly below floor: +{{abl_r10_gain}} points. Perfect knowledge of every limit scores {{oracle_free}}.

## Cost estimate

By default the seller needs only the Python standard library and no API key: {{rules_ms}} ms of CPU per turn.

The optional signal reader uses `claude-haiku-5-5` (US$0.10 input, US$0.50 output per million tokens). Measured: {{calls}} calls per negotiation, {{llm_p95}} ms per turn at p95, ₹{{inr_labels}} per 1,000 negotiations at ₹{{rate}} per US$ ({{rate_date}}). Test buyers (`claude-sonnet-5-5`) cost US${{spend}} in total, for testing only.

## Innovation

- **Output gate.** Every message passes the harness's own `check_items` and `check_text` against a mirror of its claims context; flagged text falls back to the template. Safety comes from structure, not a prompt.
- **Whole-bid validation.** We mirror the harness's last fully priced bid, so a ₹1, out-of-stock or over-stock line is never accepted.
- **Fenced LLM.** Buyer text is untrusted. LLM labels shift an offer by at most {{k}}%, between floor and list; a manipulation label voids them. Separately, a rules-only leave signal brings concessions earlier: lowest offer at most {{fair_leave_gap}} lower, never below floor, ignored beside a manipulation tactic.
- **Limit estimator.** A curve fitted to the buyer's bids projects its limit (+{{abl_est_gain}} points); the round 10 offer at that limit adds +{{abl_r10_gain}}.
- **Fairness.** Same basket and bids give the same offer whatever the wording ({{fair_pairs}} neutral rewordings, rechecked in CI), except a stated intent to leave.
- **Ledger.** Traces every number we say to its source.

## Build summary

One `Seller` class, three layers: intake (basket, bid mirror, validator, optional labels), decision (estimator, pricing, final offer) and output (templates, gate). Held-out seeds: {{tune_start}} before tuning, {{tune_after}} shipped.

We built ten test buyers, a tuner, ablations, CI fairness tests, the ledger, a replay page and a single-file build. Ablation: rules only {{abl_rules}}, plus estimator {{abl_pre_r10}}, plus final offer {{abl_r10}}; with LLM labels {{abl_labels}}, with phrasing {{abl_phr}}: the LLM adds nothing measurable, so it ships off.
