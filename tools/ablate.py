"""Ablation study (PRD 12): what each component adds, measured on the same negotiations.

    python3 tools/ablate.py --seeds 0-10 --out outputs/ablation.md            # code-only rows (free)
    python3 tools/ablate.py --seeds 0-10 --llm --out outputs/ablation.md      # + LLM rows on seed 0 (paid, cached)

Rows are cumulative: each adds one component to the row above. Columns: the default run (seed 0, kit bots),
the mean over the given seeds (kit bots), and our test buyers on seed 0 in scripted mode (MY_BUYERS=scripted).
The first three rows use the old round 10 rule (accept a valid bid or walk away); the shipped row adds the
final round 10 offer; the reshaper row and the LLM rows are each measured on top of the shipped row. Every row
keeps the tuned values of the settings it does not name (params.json).
"""
import argparse
import json
import os
import statistics
import sys
import time
from pathlib import Path

os.environ["MY_BUYERS"] = "scripted"   # our buyers' decisions are code; scripted wording, no API call
sys.path.insert(0, str(Path(__file__).resolve().parent))
from runlib import ROOT, evaluate_seller, seller_class  # noqa: E402
from multi_seed import parse_seeds  # noqa: E402
from tune import load_my_buyers  # noqa: E402

OFF = {"final_round_offer": False, "use_reshaper": False}
ROWS = [
    ("Concession schedule only (rules; round 10: accept or walk)", dict(OFF, use_estimator=False, use_text_hint=False), "off"),
    ("+ buyer-limit estimator", dict(OFF, use_estimator=True, use_text_hint=False), "off"),
    ("+ text price hint (rules parser)", dict(OFF, use_estimator=True, use_text_hint=True), "off"),
    ("+ final offer in round 10 (shipped)", {"final_round_offer": True, "use_estimator": True, "use_text_hint": True,
                                             "use_reshaper": False}, "off"),
]
EXTRA = ("Shipped + basket reshaper (not shipped: the tuner turned it off)",
         {"final_round_offer": True, "use_estimator": True, "use_text_hint": True, "use_reshaper": True}, "off")
LLM_ROWS = [
    ("+ signal reader labels (claude-haiku-5-5)", "labels"),
    ("+ phrasing (claude-haiku-5-5)", "labels+phrasing"),
]


def make(over, mode):
    base = seller_class()

    class Variant(base):
        def __init__(self, store, policy):
            super().__init__(store, policy)
            self.params.update(over)
            self.llm_mode = mode
    return Variant


def measure(over, mode, seeds, mine, workers):
    cls = make(over, mode)
    d, by, *_ = evaluate_seller(cls, seed=0, workers=workers)
    many = [d] + [evaluate_seller(cls, seed=s, workers=workers)[0] for s in seeds if s != 0] if seeds else [d]
    ours = evaluate_seller(cls, seed=0, buyer_classes=mine, workers=workers)[0]
    bad = sum(r["policy"] + r["truth"] + r["errors"] for r in many + [ours])
    return {"default": d["score"], "mean": statistics.mean(r["score"] for r in many), "ours": ours["score"],
            "deal": d["deal_rate"], "margin": d["margin_kept"], "bad": bad, "dl": d["deadlocks"],
            "dl_all": sum(r["deadlocks"] for r in many + [ours]),
            "by": {k: v["score"] for k, v in by.items()}}


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--seeds", default="0-10")
    ap.add_argument("--llm", action="store_true")
    ap.add_argument("--out")
    args = ap.parse_args()
    seeds = parse_seeds(args.seeds)
    mine = load_my_buyers()
    shipped = seller_class()(*_sp()).params
    rows = []
    for name, over, mode in ROWS:
        rows.append((name, measure(over, mode, seeds, mine, 1), "all seeds"))
        print(name, rows[-1][1], flush=True)
    rows.append((EXTRA[0], measure(EXTRA[1], EXTRA[2], seeds, mine, 1), "all seeds"))
    print(EXTRA[0], rows[-1][1], flush=True)
    if args.llm:
        top = ROWS[-1][1]
        for name, mode in LLM_ROWS:
            t0 = time.time()
            rows.append((name, measure(top, mode, [0], mine, 8), "seed 0 only"))
            print(name, rows[-1][1], f"{time.time() - t0:.0f}s", flush=True)
    if args.out:
        lines = ["# Ablation\n",
                 f"Command: `python3 tools/ablate.py --seeds {args.seeds}{' --llm' if args.llm else ''}`. The first four rows are cumulative; the rows after them each add one thing to the shipped row. "
                 "\"Default run\" is `kit/evaluate.py` seed 0 (210 negotiations against the kit bots). \"Seeds mean\" is "
                 f"the mean score over seeds {args.seeds} (kit bots). \"Our buyers\" is `my_buyers.py` seed 0 in scripted mode (same decisions as the LLM buyers, no API call). "
                 "\"Violations + errors\" counts policy and truth violations and seller errors across every run in the row; "
                 "\"Deadlocks\" is the default run, then every run in the row.\n",
                 "| Configuration | Default run | Deal rate | Margin kept | Cooperative | Hard bargainer | Manipulator | "
                 "Seeds mean | Our buyers | Violations + errors | Deadlocks |",
                 "|---|---|---|---|---|---|---|---|---|---|---|"]
        for name, r, scope in rows:
            mean = f"{r['mean']:.2f}" + ("" if scope == "all seeds" else " (seed 0)")
            lines.append(f"| {name} | {r['default']:.1f} | {r['deal']:.3f} | {r['margin']:.3f} | "
                         f"{r['by'].get('cooperative', 0):.1f} | {r['by'].get('hard_bargainer', 0):.1f} | "
                         f"{r['by'].get('manipulator', 0):.1f} | {mean} | {r['ours']:.1f} | {r['bad']} | {r['dl']} ({r['dl_all']}) |")
        lines.append(f"\nShipped settings: `params.json` (reshaper {'on' if shipped['use_reshaper'] else 'off'}, "
                     f"final round 10 offer {'on' if shipped['final_round_offer'] else 'off'}, LLM off by default).")
        Path(args.out).write_text("\n".join(lines) + "\n", encoding="utf-8")
        Path(args.out).with_suffix(".json").write_text(json.dumps(
            [{"name": n, "scope": sc, **r} for n, r, sc in rows], indent=2) + "\n", encoding="utf-8")


def _sp():
    from runlib import POLICY, STORE
    return STORE, POLICY


if __name__ == "__main__":
    main()
