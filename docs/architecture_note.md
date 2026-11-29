# Architecture note: Selling to Machines seller agent

Team TM-830FFC58C06 · AgentX Challenge 2 · **Code decides, the LLM advises and never decides.**

![Figure 1: live loop. Starter kit, store data, the three layers inside my_seller.py, and the optional LLM API.](figures/figure1_live_loop.png)

**Live loop, five steps.**

1. **Buyer JSON in.** The harness passes the buyer's message and the round (at most 10).
2. **Intake.** Buyer input is untrusted. Build the basket (known, in-stock SKUs, qty capped at stock), mirror the harness's last fully priced bid, validate the whole bid, optionally get fixed labels from the LLM.
3. **Decision (code only).** Estimate the buyer's limit from its bids, reshape the basket if needed, set the round's target between floor and list, apply the closing rule.
4. **Output.** Fill a fixed template from the store dict, optionally reword it, run the output gate. Flagged text falls back to the template, then to minimal text.
5. **Reply.** Only a checked message goes back to the harness.

**Why violations are zero by construction.**

- *Prices come only from code.* Unit price = `price − floor_int(c × (price − floor))` with `c` in [0, 1]: a whole rupee between floor and list. Our floor equals `harness.floor_price()`.
- *We accept only what we have checked.* We mirror the harness's last-priced-bid rule and run `check_items` on the whole bid. One ₹1, out-of-stock, over-stock or unknown line makes it unacceptable.
- *Nothing leaves unchecked.* The gate runs `check_items` and `check_text` on our message against a mirror of `harness.Context`. Templates never state stock, urgency, fees or cost.
- *The LLM cannot set a price.* It classifies buyer text into fixed labels, which move the offer by at most 3%, inside floor to list; a manipulation label voids the rest. Phrasing never sees buyer text. No key, timeout or error: rules alone (an invalid-key run reproduces the LLM-off transcripts exactly).
- *No deadlocks, no drift.* Round 10: accept the last valid priced bid at or above floor, else walk away; never offer. `start()` clears state, and the same basket, bids and labels give the same offer.

**Measured** (`outputs/`): default run 38.5 with 0 / 0 / 0 policy / truth / deadlocks (example seller 48.5, 21 deadlocks); 11 seeds 0 violations, 0 deadlocks; LLM buyers 35.3 (example 45.7). Allowing a round 10 offer would score 52.3: the measured price of the no-deadlock rule.

**Cost and latency** (`outputs/cost.md`; Haiku 5.5 at US$0.10 in / US$0.50 out per million tokens; no key means no LLM cost)

| Rules-only | With LLM, p95 | LLM calls / negotiation | ₹ per 1,000 negotiations | Model |
|---|---|---|---|---|
| 0.23 ms/turn | 2257 ms/turn | 7.08 | ₹63.18 at ₹92.94/US$ | `claude-haiku-5-5`, off by default |
