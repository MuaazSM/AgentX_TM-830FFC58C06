# Architecture note

AgentX · Challenge 2 · Selling to Machines. Team TM-830FFC58C06 · {{repo_short}} · Release {{release}}. Plain-text copy of `submission/Architecture_Note.pdf`. One seller class, three layers; code decides, the LLM never does.

![Figure 1. Live loop.](figures/figure1_live_loop.png)

Figure 1. Live loop. Full-size figure: Architecture_Figure_A3.pdf

## Live loop

1. **Buyer JSON in:** message and round, at most 10.
2. **Intake:** basket, last priced bid, whole-bid check.
3. **Decision:** code sets a target, floor to list.
4. **Output:** a fixed template through the gate.
5. **Reply:** only a checked message goes back.

## Why violations are zero by construction

- **Prices from code.** Whole rupees between floor and list; floor as in `harness.floor_price()`.
- **Whole-bid check.** `check_items` runs on the whole bid: one ₹1 or out-of-stock line rejects it.
- **Output gate.** `check_items` and `check_text` run on every message we send.
- **Fenced LLM.** Labels move an offer by at most {{k}}%; the leave signal by at most {{fair_leave_gap}}, never below floor.
- **Round 10.** One final offer at the projected limit, or accept a bid at or above it.

| Default-run score | Policy / truthfulness / deadlocks | Agentic LLM buyers |
|---|---|---|
| {{score}} vs {{base_score}} | {{pv}} / {{tv}} / {{dl}} vs {{base_dl}} deadlocks | {{ag_ours}} vs {{ag_ex}} |

| Mode | Latency per turn | LLM calls / negotiation | ₹ per 1,000 negotiations |
|---|---|---|---|
| Rules only, default (no API key) | {{rules_ms}} ms | 0 | ₹0 |
| With `claude-haiku-5-5` labels, p95 | {{llm_p95}} ms | {{calls}} | ₹{{inr_labels}} |
