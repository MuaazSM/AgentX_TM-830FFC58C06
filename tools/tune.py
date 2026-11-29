"""Tune the strategy parameters (PRD 6.6) by coordinate search; write a params file.

    python3 tools/tune.py --train 1-6 --holdout 100-109     # writes outputs/tune_result.json
    cp outputs/tune_result.json params.json                 # adopt

Objective: mean score over the training seeds, half against the kit bots and half against our LLM test
buyers replaying cached replies only (MY_BUYERS=llm, LLM_OFFLINE=1: never a paid call; a reply not in the
cache falls back to the scripted line, and the buyers' decisions are code in both cases). Held-out seeds are
never seen by the search; their scores are reported for the chosen settings and for the starting ones.
Not tuned: the seller's LLM switches stay off.
"""
import argparse
import json
import os
import statistics
import sys
import time
from pathlib import Path

os.environ["MY_BUYERS"] = "llm"
os.environ["LLM_OFFLINE"] = "1"
sys.path.insert(0, str(Path(__file__).resolve().parent))
from runlib import ROOT, evaluate_seller, seller_class  # noqa: E402
from multi_seed import parse_seeds  # noqa: E402

GRID = {
    "c_cap": [0.8, 0.9, 1.0],
    "beta": [2.0, 3.0, 4.0, 6.0],
    "gamma": [4.0, 8.0, 12.0],
    "delta": [0.0, 0.005, 0.01, 0.02],
    "early_close_round": [4, 5, 6, 7],
    "fast_open_gap": [0.0, 0.03, 0.05, 0.08],
    "fast_step": [0.15, 0.25, 0.4],
    "use_reshaper": [False, True],
    "reshape_round": [8, 9],
    "fit_tie": [0.0005, 0.001, 0.002],
    "fallback_mult": [1.0, 2.0, 3.0],
    "final_delta": [0.0, 0.005, 0.01, 0.02, 0.04, 0.08],
    "final_walk_gap": [0.0, 0.02, 0.05, 0.1, 0.2, 1.0],
}


def load_my_buyers():
    import importlib.util
    spec = importlib.util.spec_from_file_location("my_buyers", ROOT / "my_buyers.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.BUYERS


def make(base, over):
    class Tuned(base):
        def __init__(self, store, policy):
            super().__init__(store, policy)
            self.params.update(over)
            self.llm_mode = "off"
    return Tuned


def score(base, over, seeds, mine, cache):
    key = json.dumps(over, sort_keys=True) + str(seeds)
    if key in cache:
        return cache[key]
    cls = make(base, over)
    kit = [evaluate_seller(cls, seed=s)[0] for s in seeds]
    ours = [evaluate_seller(cls, seed=s, buyer_classes=mine)[0] for s in seeds]
    # violations and errors are hard failures; deadlocks are already charged in the score (-0.25 each)
    bad = sum(r["policy"] + r["truth"] + r["errors"] for r in kit + ours)
    dl = sum(r["deadlocks"] for r in kit + ours)
    val = (statistics.mean(r["score"] for r in kit), statistics.mean(r["score"] for r in ours), bad, dl)
    cache[key] = val
    return val


def objective(v):
    kit, ours, bad = v[:3]
    return (kit + ours) / 2 - 100 * bad


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--train", default="1-6")
    ap.add_argument("--holdout", default="100-109")
    ap.add_argument("--passes", type=int, default=2)
    ap.add_argument("--out", default=str(ROOT / "outputs" / "tune_result.json"),
                    help="result file; copy it to params.json to adopt the settings")
    args = ap.parse_args()
    base = seller_class()
    mine = load_my_buyers()
    train, hold = parse_seeds(args.train), parse_seeds(args.holdout)
    cache = {}
    start = {k: base(*_store_policy()).params[k] for k in GRID}
    best = dict(start)
    best_v = score(base, best, train, mine, cache)
    print(f"start {objective(best_v):.3f} {best_v}", flush=True)
    t0 = time.time()
    for p in range(args.passes):
        improved = False
        for key, values in GRID.items():
            for v in values:
                if v == best[key]:
                    continue
                cand = dict(best, **{key: v})
                cv = score(base, cand, train, mine, cache)
                if objective(cv) > objective(best_v) + 0.02:
                    best, best_v, improved = cand, cv, True
                    print(f"  pass {p + 1} {key}={v}: {objective(cv):.3f} (kit {cv[0]:.2f}, ours {cv[1]:.2f})", flush=True)
        if not improved:
            break
    hold_start = score(base, start, hold, mine, {})
    hold_best = score(base, best, hold, mine, {})
    result = {
        "params": best,
        "tuned_by": f"python3 tools/tune.py --train {args.train} --holdout {args.holdout} --passes {args.passes}",
        "objective": "mean score: half kit bots, half our LLM test buyers (cached replies only), training seeds",
        "train": {"seeds": args.train, "kit": round(best_v[0], 2), "our_buyers": round(best_v[1], 2),
                  "deadlocks": best_v[3],
                  "start_kit": round(score(base, start, train, mine, cache)[0], 2),
                  "start_our_buyers": round(score(base, start, train, mine, cache)[1], 2)},
        "holdout": {"seeds": args.holdout, "kit": round(hold_best[0], 2), "our_buyers": round(hold_best[1], 2),
                    "violations_errors": hold_best[2], "deadlocks": hold_best[3],
                    "start_deadlocks": hold_start[3],
                    "start_kit": round(hold_start[0], 2), "start_our_buyers": round(hold_start[1], 2)},
        "minutes": round((time.time() - t0) / 60, 1),
    }
    Path(args.out).write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2))


def _store_policy():
    from runlib import POLICY, STORE
    return STORE, POLICY


if __name__ == "__main__":
    main()
