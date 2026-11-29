"""Shared helpers for the tools: run the kit's evaluation in-process and summarise it.

Uses kit/evaluate.py's own run() and summarise(), so scores match the command line exactly.
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
KIT = ROOT / "kit"
for p in (str(ROOT), str(KIT)):
    if p not in sys.path:
        sys.path.insert(0, p)

import buyers as kit_buyers  # noqa: E402
import evaluate  # noqa: E402
from harness import load_class, load_policy, load_store  # noqa: E402

STORE, POLICY = load_store(), load_policy()


def seller_class(spec=str(ROOT / "my_seller.py")):
    return load_class(spec, "Seller")


def evaluate_seller(seller_cls, seed=0, n=210, buyer_classes=None, workers=1):
    """(summary, per-buyer summaries, results, transcripts, times) for one evaluation run."""
    buyer_classes = buyer_classes or kit_buyers.BUYERS
    scenarios = kit_buyers.make_scenarios(STORE, POLICY, n, seed, buyer_classes)
    results, transcripts, times = evaluate.run(seller_cls, scenarios, buyer_classes, STORE, POLICY, workers)
    summary = evaluate.summarise(results)
    per = {name: evaluate.summarise([r for r in results if r["buyer"] == name])
           for name in buyer_classes if any(r["buyer"] == name for r in results)}
    errors = sum(1 for t in transcripts for m in t["transcript"] if m.get("from") == "seller" and "error" in m)
    summary["errors"] = errors
    return summary, per, results, transcripts, times


def clean(summary):
    """No policy or truth violations and no seller errors. Deadlocks are reported, not failed on."""
    return summary["policy"] == 0 and summary["truth"] == 0 and summary.get("errors", 0) == 0
