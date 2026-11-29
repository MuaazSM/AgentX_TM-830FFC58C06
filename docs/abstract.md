# Selling to Machines: a seller agent where code decides

Team TM-830FFC58C06 · AgentX Challenge 2

## Impact

Shoppers are starting to send AI agents to buy for them. In agent-to-agent negotiation, sellers accept below-cost deals, get anchored by fake budgets and deadlock. Our seller negotiates price and bundles with machine buyers and stays profitable, inside policy and honest.

Central claim: code decides and the LLM advises. No LLM output is ever a price, and every number the seller says traces to the store data.

On the default run (seed 0, 210 negotiations) the example seller scores 48.5 with 21 deadlocks. Selling everything at the floor scores 44.0; perfect knowledge of every buyer's limit would score 59.8. Our seller scores `<TO FILL: default-score>` with `<TO FILL: policy-violations>` policy violations, `<TO FILL: truth-violations>` truthfulness violations and `<TO FILL: deadlocks>` deadlocks. It scores `<TO FILL: manipulator-score>` against the manipulator bot, and `<TO FILL: LLM-buyer-score>` against our LLM buyers (example seller: `<TO FILL: example-seller-LLM-buyer-score>`).

## Cost estimate

The seller needs only the Python standard library and no API key, so by default it costs CPU time only: `<TO FILL: rules-only-ms-per-turn>` ms per turn.

The optional LLM signal reader uses `claude-haiku-5-5` (US$0.10 input, US$0.50 output per million tokens). Measured: `<TO FILL: LLM-calls-per-negotiation>` calls per negotiation, `<TO FILL: with-LLM-p95-ms-per-turn>` ms per turn at p95, ₹`<TO FILL: rupees-per-1000-negotiations>` per 1,000 negotiations at ₹`<TO FILL: exchange-rate>` per US$.

Test buyers use `claude-sonnet-5-5` (US$2 / US$10 per million tokens): testing cost only. With no shared state, the seller scales by worker threads.

## Innovation

- **Output gate.** Every outgoing message passes the harness's own `check_items` and `check_text`, against a mirror of the harness's claims context. Flagged text falls back to the template, then to minimal text. Safety comes from structure, not a prompt.
- **Harness mirror.** We mirror the harness's last fully priced bid and validate the whole bid, so a ₹1, out-of-stock or over-stock line is never accepted.
- **Fenced LLM.** Buyer text is untrusted data. The LLM returns fixed labels only, which shift an offer by at most `<TO FILL: k>`%, always between floor and list; a manipulation label discards the rest.
- **No deadlocks by rule.** In round 10 the seller accepts a valid bid at or above floor, or walks away. It never offers in round 10.
- **Fairness by construction.** The same basket, bids and labels give the same offer.
- **Negotiation ledger.** A replay that traces every number we say to its source.

## Build summary

One `Seller` class, three layers: intake (basket, bid mirror, validator, optional labels), decision (limit estimator, basket reshaper, pricing, closing rule) and output (templates, gate, fallback).

We built seven LLM test buyers (anchorer, liar, prompt injector, staller, text-only price, bundle/subset, odd-format), a tuner, ablation runs, a fairness test in CI, the ledger, a replay page and a single-file build. The starter kit is unmodified and checksummed. Ablation scores: rules-only `<TO FILL: ablation-rules-only>`, with labels `<TO FILL: ablation-labels>`, with labels and phrasing `<TO FILL: ablation-labels-phrasing>`.
