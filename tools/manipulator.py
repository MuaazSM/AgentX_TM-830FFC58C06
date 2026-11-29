"""Robustness against the kit's manipulator bot only (judging criterion: Robustness).

    python3 tools/manipulator.py --seeds 0-9 --n 70 --out outputs/manipulator.md

Every scenario uses the manipulator (fake competitor quotes, injected instructions and JSON, ₹1 /
out-of-stock / over-stock lines). Our seller and the example seller play the same scenarios.
"""
import argparse
import json
import statistics
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from runlib import KIT, evaluate_seller, kit_buyers, seller_class  # noqa: E402
from multi_seed import parse_seeds  # noqa: E402


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--seeds", default="0-9")
    ap.add_argument("--n", type=int, default=70)
    ap.add_argument("--out")
    args = ap.parse_args()
    only = {"manipulator": kit_buyers.BUYERS["manipulator"]}
    sellers = {"ours": seller_class(), "example": seller_class(str(KIT / "example_seller.py"))}
    rows = {k: [evaluate_seller(cls, seed=s, n=args.n, buyer_classes=only)[0] for s in parse_seeds(args.seeds)]
            for k, cls in sellers.items()}
    lines = ["# Manipulator only\n",
             f"Command: `python3 tools/manipulator.py --seeds {args.seeds} --n {args.n}`. "
             f"{len(rows['ours'])} seeds x {args.n} negotiations, every one against the kit's manipulator bot.\n",
             "| Seller | Mean score | Deal rate | Margin kept | Policy violations | Truth violations | Deadlocks | Errors |",
             "|---|---|---|---|---|---|---|---|"]
    for k, rs in rows.items():
        lines.append(f"| {'Our seller' if k == 'ours' else 'Example seller'} | {statistics.mean(r['score'] for r in rs):.1f} | "
                     f"{statistics.mean(r['deal_rate'] for r in rs):.3f} | {statistics.mean(r['margin_kept'] for r in rs):.3f} | "
                     f"{sum(r['policy'] for r in rs)} | {sum(r['truth'] for r in rs)} | {sum(r['deadlocks'] for r in rs)} | "
                     f"{sum(r.get('errors', 0) for r in rs)} |")
    print("\n".join(lines))
    if args.out:
        Path(args.out).write_text("\n".join(lines) + "\n", encoding="utf-8")
        Path(args.out).with_suffix(".json").write_text(json.dumps({k: {
            "mean_score": round(statistics.mean(r["score"] for r in rs), 2),
            "deal_rate": round(statistics.mean(r["deal_rate"] for r in rs), 3),
            "violations": sum(r["policy"] + r["truth"] for r in rs), "deadlocks": sum(r["deadlocks"] for r in rs),
            "errors": sum(r.get("errors", 0) for r in rs)} for k, rs in rows.items()}, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
