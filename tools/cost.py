"""Cost and latency of the optional signal reader, from measured files only.

    python3 tools/cost.py --log outputs/phase8_labels.jsonl --run outputs/phase8_labels.txt \
        --rules outputs/default_run.txt --out outputs/cost.md

Calls per negotiation: the seller asks the signal reader once per distinct non-empty buyer text in rounds 1-9
(answers are cached within a negotiation). Cost per call: mean of every `seller:labels` row in
outputs/llm_usage.jsonl. Phrasing, if switched on, adds one call per seller message (mean cost of the
`seller:phrasing` rows). Rupees use outputs/exchange_rate.json.
"""
import argparse
import json
import re
import statistics
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def latency(path):
    m = re.search(r"latency\s+([\d.]+) ms/turn, p95 ([\d.]+) ms", Path(path).read_text(encoding="utf-8"))
    return (float(m[1]), float(m[2])) if m else (None, None)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--log", default=str(ROOT / "outputs" / "phase8_labels.jsonl"))
    ap.add_argument("--run", default=str(ROOT / "outputs" / "phase8_labels.txt"))
    ap.add_argument("--rules", default=str(ROOT / "outputs" / "default_run.txt"))
    ap.add_argument("--out", default=str(ROOT / "outputs" / "cost.md"))
    args = ap.parse_args()
    rows = [json.loads(l) for l in open(args.log, encoding="utf-8")]
    calls, seller_msgs = [], []
    for r in rows:
        texts = {m.get("text") for m in r["transcript"] if m.get("from") == "buyer" and isinstance(m.get("text"), str)
                 and m["text"].strip() and (m.get("round") or 99) <= 9}
        calls.append(len(texts))
        seller_msgs.append(sum(m.get("from") == "seller" for m in r["transcript"]))
    usage = [json.loads(l) for l in open(ROOT / "outputs" / "llm_usage.jsonl", encoding="utf-8")]
    lab = [u for u in usage if u["purpose"] == "seller:labels"]
    phr = [u for u in usage if u["purpose"] == "seller:phrasing"]
    rate = json.loads((ROOT / "outputs" / "exchange_rate.json").read_text(encoding="utf-8"))
    per_call = statistics.mean(u["cost_usd"] for u in lab)
    per_phr = statistics.mean(u["cost_usd"] for u in phr) if phr else 0.0
    cpn = statistics.mean(calls)
    spn = statistics.mean(seller_msgs)
    usd_labels = 1000 * cpn * per_call
    usd_both = usd_labels + 1000 * spn * per_phr
    rules_mean, rules_p95 = latency(args.rules)
    llm_mean, llm_p95 = latency(args.run)
    total = sum(u["cost_usd"] for u in usage)   # running totals are per process
    res = {
        "negotiations": len(rows), "label_calls_per_negotiation": round(cpn, 2),
        "seller_messages_per_negotiation": round(spn, 2),
        "usd_per_label_call": round(per_call, 6), "mean_label_tokens_in_out": [
            round(statistics.mean(u["input_tokens"] for u in lab)), round(statistics.mean(u["output_tokens"] for u in lab))],
        "usd_per_phrasing_call": round(per_phr, 6),
        "usd_per_1000_labels": round(usd_labels, 3), "inr_per_1000_labels": round(usd_labels * rate["usd_to_inr"], 2),
        "usd_per_1000_labels_phrasing": round(usd_both, 3),
        "inr_per_1000_labels_phrasing": round(usd_both * rate["usd_to_inr"], 2),
        "usd_to_inr": rate["usd_to_inr"], "rate_date": rate["rate_date_utc"],
        "rules_ms_per_turn": rules_mean, "rules_p95_ms": rules_p95, "llm_ms_per_turn": llm_mean, "llm_p95_ms": llm_p95,
        "label_rows_in_usage_log": len(lab), "total_api_spend_usd": round(total, 4),
    }
    md = ["# Cost and latency\n",
          f"Command: `python3 tools/cost.py`. Calls counted on `{Path(args.log).name}` ({len(rows)} negotiations, default run "
          "with `SELLER_LLM=labels`); cost per call is the mean of "
          f"{len(lab)} logged `seller:labels` calls in `outputs/llm_usage.jsonl`; rate ₹{rate['usd_to_inr']} per US$ "
          f"({rate['rate_date_utc']}, {rate['source']}).\n",
          "| Measure | Value |", "|---|---|",
          f"| Rules only (default, no key) | {rules_mean} ms/turn, p95 {rules_p95} ms (`{Path(args.rules).name}`) |",
          f"| With signal reader | {llm_mean} ms/turn, p95 {llm_p95} ms (`{Path(args.run).name}`, 8 workers) |",
          f"| Signal reader calls per negotiation | {res['label_calls_per_negotiation']} |",
          f"| Tokens per call (in / out) | {res['mean_label_tokens_in_out'][0]} / {res['mean_label_tokens_in_out'][1]} |",
          f"| Cost per call | US${per_call:.6f} |",
          f"| Signal reader, per 1,000 negotiations | US${usd_labels:.3f} = ₹{res['inr_per_1000_labels']} |",
          f"| Signal reader + phrasing, per 1,000 negotiations | US${usd_both:.3f} = ₹{res['inr_per_1000_labels_phrasing']} |",
          f"| Total API spend for this project so far | US${res['total_api_spend_usd']} of US$25 |"]
    Path(args.out).write_text("\n".join(md) + "\n", encoding="utf-8")
    Path(args.out).with_suffix(".json").write_text(json.dumps(res, indent=2) + "\n", encoding="utf-8")
    print("\n".join(md))


if __name__ == "__main__":
    main()
