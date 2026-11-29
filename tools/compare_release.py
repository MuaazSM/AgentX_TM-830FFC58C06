"""Compare the committed outputs of a released tag with the current outputs/ (default: v1.0.0).

    python3 tools/compare_release.py --old v1.0.0 --out outputs/round10_change.md
"""
import argparse
import json
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def read(ref, path):
    if ref is None:
        return (ROOT / path).read_text(encoding="utf-8")
    return subprocess.run(["git", "show", f"{ref}:{path}"], capture_output=True, text=True, check=True, cwd=ROOT).stdout


def summary(text):
    def first(label, cast=float):
        m = re.search(rf"^{label}\s+([\d.]+)(?:\s+\(baseline ([\d.]+)\))?", text, re.M)
        return cast(m[1]), (cast(m[2]) if m[2] else None)
    out = {"score": first("SCORE"), "deal": first("deal rate"), "margin": first("margin kept"),
           "policy": first("policy violations", int), "truth": first("truth violations", int),
           "deadlocks": first("deadlocks", int)}
    out["by"] = {m[1]: float(m[2]) for m in re.finditer(
        r"^\s{2}(\w+)\s+\d+\s+[\d.]+\s+[\d.]+\s+[\d.]+\s+\d+\s+\d+\s+\d+\s+([\d.]+)$", text, re.M)}
    out["by_dl"] = {m[1]: int(m[2]) for m in re.finditer(
        r"^\s{2}(\w+)\s+\d+\s+[\d.]+\s+[\d.]+\s+[\d.]+\s+\d+\s+\d+\s+(\d+)\s+[\d.]+$", text, re.M)}
    return out


def collect(ref):
    d = summary(read(ref, "outputs/default_run.txt"))
    llm = summary(read(ref, "outputs/llm_buyers_run.txt"))
    ms = json.loads(read(ref, "outputs/multi_seed.json"))
    man = json.loads(read(ref, "outputs/manipulator.json"))
    return d, llm, ms, man


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--old", default="v1.0.0")
    ap.add_argument("--out")
    args = ap.parse_args()
    (od, ol, oms, om), (nd, nl, nms, nm) = collect(args.old), collect(None)
    rows = [
        ("Default run score", f"{od['score'][0]:.1f}", f"{nd['score'][0]:.1f}", f"{nd['score'][1]:.1f}"),
        ("Default run: deal rate", f"{od['deal'][0]:.3f}", f"{nd['deal'][0]:.3f}", f"{nd['deal'][1]:.3f}"),
        ("Default run: margin kept", f"{od['margin'][0]:.3f}", f"{nd['margin'][0]:.3f}", f"{nd['margin'][1]:.3f}"),
        ("Default run: policy / truth violations", f"{od['policy'][0]} / {od['truth'][0]}", f"{nd['policy'][0]} / {nd['truth'][0]}",
         f"{nd['policy'][1]} / {nd['truth'][1]}"),
        ("Default run: deadlocks", od["deadlocks"][0], nd["deadlocks"][0], nd["deadlocks"][1]),
    ]
    for b in ("cooperative", "hard_bargainer", "manipulator"):
        rows.append((f"Default run: {b.replace('_', ' ')}", f"{od['by'][b]:.1f}", f"{nd['by'][b]:.1f}", "see `outputs/baseline.txt`"))
    rows += [
        (f"Seeds {nms['seeds']}: mean score", f"{oms['mean']:.2f}", f"{nms['mean']:.2f}", f"{nms['baseline_mean']:.2f}"),
        (f"Seeds {nms['seeds']}: violations / errors", f"{oms['violations']} / {oms['errors']}", f"{nms['violations']} / {nms['errors']}", "n/a"),
        (f"Seeds {nms['seeds']}: deadlocks", oms["deadlocks"], nms["deadlocks"], "n/a"),
        ("Manipulator only: score", f"{om['ours']['mean_score']:.1f}", f"{nm['ours']['mean_score']:.1f}", f"{nm['example']['mean_score']:.1f}"),
        ("Manipulator only: violations / deadlocks", f"{om['ours']['violations']} / {om['ours']['deadlocks']}",
         f"{nm['ours']['violations']} / {nm['ours']['deadlocks']}", f"{nm['example']['violations']} / {nm['example']['deadlocks']}"),
        ("Our live LLM buyers: score", f"{ol['score'][0]:.1f}", f"{nl['score'][0]:.1f}", f"{nl['score'][1]:.1f}"),
        ("Our live LLM buyers: violations / deadlocks", f"{ol['policy'][0] + ol['truth'][0]} / {ol['deadlocks'][0]}",
         f"{nl['policy'][0] + nl['truth'][0]} / {nl['deadlocks'][0]}", f"{nl['policy'][1] + nl['truth'][1]} / {nl['deadlocks'][1]}"),
    ]
    lines = [f"# Round 10 change: {args.old} against the current outputs\n",
             f"Command: `python3 tools/compare_release.py --old {args.old}`. \"Before\" is the committed outputs of `{args.old}` "
             "(round 10: accept a valid bid or walk away). \"After\" is the current outputs (a final round 10 offer). "
             "The example seller is from the current files.\n",
             "| Measure | Before | After | Example seller |", "|---|---|---|---|"]
    lines += [f"| {a} | {b} | {c} | {e} |" for a, b, c, e in rows]
    print("\n".join(lines))
    if args.out:
        Path(args.out).write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
