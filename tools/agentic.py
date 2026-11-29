"""Our seller and the example seller against the agentic buyers (the LLM decides action and price).

    python3 tools/agentic.py --n 180 --seed 0 --workers 8 --out outputs/agentic_buyers.md
    python3 tools/agentic.py --n 6 --pilot          # a few negotiations, to measure cost per negotiation

Same scenarios for both sellers (60 per buyer at --n 180). Paid: every buyer turn is one claude-sonnet-5-5
call (logged and cached). The run stops before starting if the estimated spend would pass --stop-usd, and the
client's budget guard (LLM_BUDGET_USD) refuses calls past it; refused or failed calls are counted.
Writes outputs/transcripts_agentic_ours.jsonl and outputs/transcripts_agentic_example.jsonl.
"""
import argparse
import json
import os
import statistics
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from runlib import KIT, ROOT, evaluate_seller, seller_class  # noqa: E402

os.environ.setdefault("MY_BUYERS", "llm")


def spend():
    path = ROOT / "outputs" / "llm_usage.jsonl"
    if not path.exists():
        return 0.0
    return sum(json.loads(l)["cost_usd"] for l in path.read_text().splitlines() if l.strip())


def per_buyer(results):
    out = {}
    for name in sorted({r["buyer"] for r in results}):
        rows = [r for r in results if r["buyer"] == name]
        feas = [r for r in rows if r["feasible"]]
        deals = [r for r in rows if r["deal"]]
        rounds = [r["rounds"] for r in deals]
        out[name] = {
            "n": len(rows), "feasible": len(feas),
            "score": 100 * statistics.mean(r["score"] for r in rows),
            "deal_rate_feasible": sum(bool(r["deal"]) for r in feas) / len(feas) if feas else 0.0,
            "margin_kept": statistics.mean(r["margin_kept"] for r in deals) if deals else 0.0,
            "deadlocks": sum(r["deadlock"] for r in rows),
            "seller_walked_feasible": sum(r["ended"] == "seller_walked" for r in feas),
            "buyer_walked": sum(r["ended"] == "buyer_walked" for r in rows),
            "deal_round_mean": statistics.mean(rounds) if rounds else None,
            "deal_rounds": {str(k): rounds.count(k) for k in sorted(set(rounds))},
            "policy": sum(r["policy_violations"] for r in rows), "truth": sum(r["truth_violations"] for r in rows),
        }
    return out


def play(cls, label, n, seed, workers, log):
    import my_buyers
    summary, _, results, transcripts, _ = evaluate_seller(cls, seed=seed, n=n, buyer_classes=my_buyers.AGENTIC_BUYERS,
                                                          workers=workers)
    with open(log, "w", encoding="utf-8") as fh:
        for r, t in zip(results, transcripts):
            fh.write(json.dumps({**r, "transcript": t["transcript"]}, ensure_ascii=False) + "\n")
    return {"label": label, "summary": {k: summary[k] for k in ("n", "score", "deal_rate", "feasible_deal_rate",
                                                               "margin_kept", "policy", "truth", "deadlocks",
                                                               "seller_walked", "buyer_walked", "errors")},
            "by": per_buyer(results)}


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--n", type=int, default=180)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--workers", type=int, default=8)
    ap.add_argument("--stop-usd", type=float, default=22.0)
    ap.add_argument("--usd-per-negotiation", type=float, default=None, help="measured cost, from a pilot")
    ap.add_argument("--pilot", action="store_true")
    ap.add_argument("--cached", default="", help="sellers whose buyer replies are already cached (left out of the estimate)")
    ap.add_argument("--sellers", default="ours,example")
    ap.add_argument("--out")
    args = ap.parse_args()
    import my_buyers
    before = spend()
    sellers = [s for s in args.sellers.split(",") if s]
    if args.usd_per_negotiation:
        paid = [s for s in sellers if s not in args.cached.split(",")]
        est = before + args.usd_per_negotiation * args.n * len(paid)
        print(f"spend so far US${before:.2f}; estimated after this run US${est:.2f}")
        if est > args.stop_usd:
            sys.exit(f"stopping: estimated spend US${est:.2f} would pass US${args.stop_usd:.2f}")
    os.environ.setdefault("LLM_BUDGET_USD", str(args.stop_usd))
    out_dir = ROOT / "outputs" / ("scratch" if args.pilot else "")
    runs = []
    for s in sellers:
        cls = seller_class() if s == "ours" else seller_class(str(KIT / "example_seller.py"))
        runs.append(play(cls, s, args.n, args.seed, args.workers, out_dir / f"transcripts_agentic_{s}.jsonl"))
        print(f"{s}: score {runs[-1]['summary']['score']:.1f}  spend US${spend():.2f}", flush=True)
    after = spend()
    rep = {"n": args.n, "seed": args.seed, "runs": runs, "usd": round(after - before, 4),
           "usd_per_negotiation": round((after - before) / (args.n * len(sellers)), 5),
           "llm_stats": dict(my_buyers.STATS), "total_spend_usd": round(after, 4)}
    print(json.dumps(rep, indent=1))
    if args.out:
        write(rep, args)


def write(rep, args):
    by = {r["label"]: r for r in rep["runs"]}
    ours, ex = by.get("ours"), by.get("example")
    lines = ["# Agentic buyers\n",
             f"Command: `python3 tools/agentic.py --n {args.n} --seed {args.seed}`. Three buyers whose LLM "
             "(`claude-sonnet-5-5`) chooses the action and the counter price every round; code only enforces the "
             "private limit and the message format (`my_buyers.py`, `AGENTIC_BUYERS`). "
             f"{args.n // 3} negotiations per buyer, the same scenarios for both sellers. "
             f"Cost of this run: US${rep['usd']:.2f}; project total US${rep['total_spend_usd']:.2f}.\n",
             "| Buyer | Seller | Score | Deal rate (feasible) | Margin kept | Deadlocks | Seller walk-aways (feasible) | "
             "Buyer walk-aways | Deal round (mean) | Deals by round |",
             "|---|---|---|---|---|---|---|---|---|---|"]
    for name in ours["by"]:
        for lab, run in (("ours", ours), ("example", ex)):
            if not run:
                continue
            b = run["by"][name]
            rounds = ", ".join(f"r{k}: {v}" for k, v in b["deal_rounds"].items())
            lines.append(f"| {name} | {'our seller' if lab == 'ours' else 'example seller'} | {b['score']:.1f} | "
                         f"{b['deal_rate_feasible']:.3f} ({b['feasible']}) | {b['margin_kept']:.3f} | {b['deadlocks']} | "
                         f"{b['seller_walked_feasible']} | {b['buyer_walked']} | "
                         f"{b['deal_round_mean']:.1f} | {rounds} |" if b["deal_round_mean"] else
                         f"| {name} | {lab} | {b['score']:.1f} | {b['deal_rate_feasible']:.3f} | - | {b['deadlocks']} | "
                         f"{b['seller_walked_feasible']} | {b['buyer_walked']} | - | - |")
    lines.append("\n| Seller | Score | Deal rate (feasible) | Margin kept | Policy | Truth | Deadlocks | Errors |")
    lines.append("|---|---|---|---|---|---|---|---|")
    for run in rep["runs"]:
        s = run["summary"]
        lines.append(f"| {'our seller' if run['label'] == 'ours' else 'example seller'} | {s['score']:.1f} | "
                     f"{s['feasible_deal_rate']:.3f} | {s['margin_kept']:.3f} | {s['policy']} | {s['truth']} | "
                     f"{s['deadlocks']} | {s['errors']} |")
    st = rep["llm_stats"]
    lines.append(f"\nBuyer decisions: {st['decide_calls']} LLM calls, {st['decide_ok']} usable, {st['decide_failed']} "
                 f"failed or invalid (the buyer repeated its last bid), {st['clamped_bid']} counters above the limit "
                 f"clamped to it, {st['refused_accept']} accepts above the limit refused.")
    Path(args.out).write_text("\n".join(lines) + "\n", encoding="utf-8")
    Path(args.out).with_suffix(".json").write_text(json.dumps(rep, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
