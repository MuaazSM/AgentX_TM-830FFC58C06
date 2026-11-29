"""How much of the example seller's default-run score comes from deals closed in round 10.

    python3 tools/example_round10.py --out outputs/example_round10.json
"""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from runlib import KIT, evaluate_seller, seller_class  # noqa: E402


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--out")
    args = ap.parse_args()
    s, _, results, _, _ = evaluate_seller(seller_class(str(KIT / "example_seller.py")), seed=args.seed)
    total = sum(r["score"] for r in results)
    late = [r for r in results if r["deal"] and r["rounds"] >= 10]
    res = {"seed": args.seed, "score": round(s["score"], 1), "deals": s["deals"], "deals_in_round_10": len(late),
           "share_of_score_from_round_10_deals": round(sum(r["score"] for r in late) / total, 3),
           "deadlocks": s["deadlocks"]}
    print(json.dumps(res))
    if args.out:
        Path(args.out).write_text(json.dumps(res, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
