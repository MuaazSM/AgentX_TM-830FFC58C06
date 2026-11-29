# Cost and latency

Command: `python3 tools/cost.py`. Calls counted on `phase8_labels.jsonl` (210 negotiations, default run with `SELLER_LLM=labels`); cost per call is the mean of 2941 logged `seller:labels` calls in `outputs/llm_usage.jsonl`; rate ₹92.944558 per US$ (Sun, 29 Nov 2026 00:02:31 +0000, https://open.er-api.com/v6/latest/USD).

| Measure | Value |
|---|---|
| Rules only (default, no key) | 0.25 ms/turn, p95 0.37 ms (`default_run.txt`) |
| With signal reader | 1302.18 ms/turn, p95 2257.34 ms (`phase8_labels.txt`, 8 workers) |
| Signal reader calls per negotiation | 7.08 |
| Tokens per call (in / out) | 702 / 51 |
| Cost per call | US$0.000096 |
| Signal reader, per 1,000 negotiations | US$0.680 = ₹63.18 |
| Signal reader + phrasing, per 1,000 negotiations | US$0.949 = ₹88.19 |
| Total API spend for this project so far | US$18.8313 of US$25 |
