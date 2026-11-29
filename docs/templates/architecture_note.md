# Architecture note: Selling to Machines seller agent

Team TM-830FFC58C06 · AgentX Challenge 2 · **Code decides, the LLM advises and never decides.**

![Figure 1: live loop. Starter kit, store data, the three layers inside my_seller.py, and the optional LLM API.](figures/figure1_live_loop.png)

**Live loop, five steps.**

1. **Buyer JSON in.** The harness passes the buyer's message and the round (at most 10).
2. **Intake.** Buyer input is untrusted. Build the basket (known, in-stock SKUs, qty capped at stock), mirror the harness's last fully priced bid, validate the whole bid, optionally get fixed labels from the LLM.
3. **Decision (code only).** Estimate the buyer's limit from its bids, set the round's target between floor and list, apply the closing rule.
4. **Output.** Fill a fixed template from the store dict, optionally reword it, run the output gate. Flagged text falls back to the template, then to minimal text.
5. **Reply.** Only a checked message goes back to the harness.

**Why violations are zero by construction.**

- *Prices come only from code.* Unit price = `price − floor_int(c × (price − floor))` with `c` in [0, 1]: a whole rupee between floor and list. Our floor equals `harness.floor_price()`.
- *We accept only what we have checked.* We mirror the harness's last-priced-bid rule and run `check_items` on the whole bid. One ₹1, out-of-stock, over-stock or unknown line makes it unacceptable.
- *Nothing leaves unchecked.* The gate runs `check_items` and `check_text` on our message against a mirror of `harness.Context`. Templates never state stock, urgency, fees or cost.
- *The LLM cannot set a price.* It classifies buyer text into fixed labels, which move the offer by at most {{k}}%, inside floor to list; a manipulation label voids the rest. Apart from labels, a rules-only leave signal brings concessions earlier (lowest offer at most {{fair_leave_gap}} lower in replays, never below floor, ignored beside a manipulation tactic). Phrasing never sees buyer text. No key, timeout or error: rules alone (an invalid-key run reproduces the LLM-off transcripts exactly).
- *A final offer, then done.* Round 10: accept a valid bid at or above our final offer; else one final offer at max(floor, projected limit × (1 − δ)), never below the last valid bid; walk away only when the projected limit is more than {{walk_gap}} below floor. `start()` clears state, and the same basket, bids, labels and leave signal give the same offer.

**Measured** (`outputs/`): default run {{score}} with {{pv}} / {{tv}} / {{dl}} policy / truth / deadlocks (example seller {{base_score}}, {{base_dl}} deadlocks); {{ms_count}} seeds {{ms_v}} violations, {{ms_dl}} deadlocks; scripted buyers with LLM text {{llmb_score}} (example {{llmb_base}}); agentic buyers, where the LLM chooses action and price, {{ag_ours}} (example {{ag_ex}}). The final round 10 offer adds {{abl_r10_gain}} points ({{abl_pre_r10}} without it).

**Cost and latency** (`outputs/cost.md`; Haiku 5.5 at US$0.10 in / US$0.50 out per million tokens; no key means no LLM cost)

| Rules-only | With LLM, p95 | LLM calls / negotiation | ₹ per 1,000 negotiations | Model |
|---|---|---|---|---|
| {{rules_ms}} ms/turn | {{llm_p95}} ms/turn | {{calls}} | ₹{{inr_labels}} at ₹{{rate}}/US$ | `claude-haiku-5-5`, off by default |
