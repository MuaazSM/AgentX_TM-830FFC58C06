# Architecture note

AgentX · Challenge 2 · Selling to Machines. Team TM-830FFC58C06 · github.com/MuaazSM/AgentX_TM-830FFC58C06 · Release v1.0.4. Plain-text copy of `submission/Architecture_Note.pdf`. One seller class, three layers; code decides, the LLM never does.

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
- **Fenced LLM.** Labels move an offer by at most 3%; the leave signal by at most 6.0%, never below floor.
- **Round 10.** One final offer at the projected limit, or accept a bid at or above it.

| Default-run score | Policy / truthfulness / deadlocks | Agentic LLM buyers |
|---|---|---|
| 53.1 vs 48.5 | 0 / 0 / 0 vs 21 deadlocks | 52.3 vs 49.6 |

| Mode | Latency per turn | LLM calls / negotiation | ₹ per 1,000 negotiations |
|---|---|---|---|
| Rules only, default (no API key) | 0.25 ms | 0 | ₹0 |
| With `claude-haiku-5-5` labels, p95 | 2257 ms | 7.08 | ₹63.18 |
