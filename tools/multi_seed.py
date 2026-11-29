"""Run the default evaluation on many seeds and write a table.

    python3 tools/multi_seed.py --seeds 0-10 --out outputs/multi_seed.md
    python3 tools/multi_seed.py --seeds 1-10 --seller kit/example_seller.py

Exits 1 if any seed has a policy or truth violation, a deadlock or a seller error.
"""
import argparse
import json
import statistics
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from runlib import ROOT, clean, evaluate_seller, seller_class  # noqa: E402


def parse_seeds(spec):
    out = []
    for part in spec.split(","):
        a, _, b = part.partition("-")
        out += list(range(int(a), int(b) + 1)) if b else [int(a)]
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--seeds", default="0-10")
    ap.add_argument("--seller", default=str(ROOT / "my_seller.py"))
    ap.add_argument("--baseline", action="store_true", help="also run the example seller on each seed")
    ap.add_argument("--n", type=int, default=210)
    ap.add_argument("--out")
    args = ap.parse_args()
    seeds = parse_seeds(args.seeds)
    cls = seller_class(args.seller)
    base_cls = seller_class(str(ROOT / "kit" / "example_seller.py")) if args.baseline else None
    rows, ok = [], True
    for seed in seeds:
        s = evaluate_seller(cls, seed=seed, n=args.n)[0]
        b = evaluate_seller(base_cls, seed=seed, n=args.n)[0] if base_cls else None
        ok &= clean(s)
        rows.append((seed, s, b))
        print(f"seed {seed:3}  score {s['score']:5.1f}" + (f"  baseline {b['score']:5.1f}" if b else "") +
              f"  deals {s['deal_rate']:.3f}  margin {s['margin_kept']:.3f}  policy {s['policy']}  truth {s['truth']}"
              f"  deadlocks {s['deadlocks']}  errors {s['errors']}", flush=True)
    mean = statistics.mean(s["score"] for _, s, _ in rows)
    lines = [f"# Multi-seed results\n", f"Seller: `{Path(args.seller).name}`, {args.n} negotiations per seed against the kit bots. "
             f"Command: `python3 tools/multi_seed.py --seeds {args.seeds}{' --baseline' if base_cls else ''}`.\n",
             "| Seed | Score | " + ("Baseline | " if base_cls else "") + "Deal rate | Margin kept | Policy | Truth | Deadlocks | Errors |",
             "|---|---|" + ("---|" if base_cls else "") + "---|---|---|---|---|---|"]
    for seed, s, b in rows:
        lines.append(f"| {seed} | {s['score']:.1f} | " + (f"{b['score']:.1f} | " if b else "") +
                     f"{s['deal_rate']:.3f} | {s['margin_kept']:.3f} | {s['policy']} | {s['truth']} | {s['deadlocks']} | {s['errors']} |")
    summary = f"\nMean score {mean:.2f} over {len(rows)} seeds"
    if base_cls:
        summary += f" (example seller {statistics.mean(b['score'] for _, _, b in rows):.2f})"
    total_v = sum(s['policy'] + s['truth'] for _, s, _ in rows)
    summary += f". Violations {total_v}, deadlocks {sum(s['deadlocks'] for _, s, _ in rows)}, errors {sum(s['errors'] for _, s, _ in rows)}."
    lines.append(summary)
    print(summary.strip())
    if args.out:
        Path(args.out).write_text("\n".join(lines) + "\n", encoding="utf-8")
        side = {"seeds": args.seeds, "n": args.n, "mean": round(mean, 2), "per_seed": [s["score"] for _, s, _ in rows],
                "baseline_mean": round(statistics.mean(b["score"] for _, _, b in rows), 2) if base_cls else None,
                "violations": total_v, "deadlocks": sum(s["deadlocks"] for _, s, _ in rows),
                "errors": sum(s["errors"] for _, s, _ in rows), "count": len(rows)}
        Path(args.out).with_suffix(".json").write_text(json.dumps(side, indent=2) + "\n", encoding="utf-8")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
