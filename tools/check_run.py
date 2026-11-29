"""Fail on any violation, deadlock or seller error in a transcripts file written by evaluate.py --log.

    python3 tools/check_run.py outputs/transcripts.jsonl
    python3 tools/check_run.py outputs/transcripts.jsonl --allow-deadlocks

Exit status 0 when the run is clean, 1 otherwise. Prints a one-line summary either way.
"""
import argparse
import json
import sys


def check(path, allow_deadlocks=False):
    n = policy = truth = deadlocks = errors = 0
    problems = []
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            if not line.strip():
                continue
            row = json.loads(line)
            n += 1
            p = row.get("policy_violations", 0)
            t = row.get("truth_violations", 0)
            policy += p
            truth += t
            if p or t:
                kinds = ", ".join(v.get("kind", "?") for v in row.get("violations", []))
                problems.append(f"{row.get('id')}: {kinds}")
            if row.get("deadlock"):
                deadlocks += 1
                if not allow_deadlocks:
                    problems.append(f"{row.get('id')}: deadlock")
            for msg in row.get("transcript", []):
                if msg.get("from") == "seller" and "error" in msg:
                    errors += 1
                    problems.append(f"{row.get('id')} round {msg.get('round')}: error {msg['error']}")
    ok = n > 0 and policy == 0 and truth == 0 and errors == 0 and (allow_deadlocks or deadlocks == 0)
    return ok, {"negotiations": n, "policy": policy, "truth": truth, "deadlocks": deadlocks, "errors": errors}, problems


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("path")
    ap.add_argument("--allow-deadlocks", action="store_true", help="report deadlocks but do not fail on them")
    args = ap.parse_args()
    ok, totals, problems = check(args.path, args.allow_deadlocks)
    for p in problems[:50]:
        print("  " + p)
    print(("PASS " if ok else "FAIL ") + "  ".join(f"{k} {v}" for k, v in totals.items()))
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
