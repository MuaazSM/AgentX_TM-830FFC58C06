"""Upper bounds: a seller that knows every buyer's private parameters, with and without a round-10 offer.

    python3 tools/oracle.py --seeds 0,1,2 --out outputs/oracle.md

The oracle holds at list price, then offers exactly the buyer's willingness at the last round it can still
close in (its deadline, capped at round 9 when round-10 offers are not allowed, else round 10), or walks away
when that is below the floor. Against the kit bots this is the best any seller can do under each rule.
"""
import argparse
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from runlib import POLICY, STORE, kit_buyers  # noqa: E402

import evaluate  # noqa: E402
import harness  # noqa: E402


class Oracle:
    def __init__(self, scenario, buyer, last_round):
        self.buyer, self.last = buyer, last_round
        lines = [(i["sku"], min(i["qty"], STORE[i["sku"]]["stock"])) for i in scenario["items"]]
        self.lines = [(s, q) for s, q in lines if q > 0]
        self.close = min(last_round, scenario["deadline"])
        self.fl = {s: harness.floor_price(STORE[s], POLICY) for s, _ in self.lines}

    def start(self, nid):
        pass

    def price(self, s, c):
        return STORE[s]["price"] - int(c * (STORE[s]["price"] - self.fl[s]))

    def respond(self, msg):
        r = msg["round"]
        if not self.lines or r > self.last:
            return {"type": "walk_away", "text": ""}
        if r < self.close:
            return {"type": "offer", "items": [{"sku": s, "qty": q, "unit_price": STORE[s]["price"]} for s, q in self.lines], "text": ""}
        L = sum(q * STORE[s]["price"] for s, q in self.lines)
        F = sum(q * self.fl[s] for s, q in self.lines)
        W = self.buyer.ratio(r) * L
        if W + 1 < F:
            return {"type": "walk_away", "text": ""}
        lo, hi = 0.0, 1.0
        for _ in range(50):
            mid = (lo + hi) / 2
            if sum(q * self.price(s, mid) for s, q in self.lines) <= W + 1:
                hi = mid
            else:
                lo = mid
        return {"type": "offer", "items": [{"sku": s, "qty": q, "unit_price": self.price(s, hi)} for s, q in self.lines], "text": ""}


def run(seed, last_round, n=210):
    rows = []
    for sc in kit_buyers.make_scenarios(STORE, POLICY, n, seed):
        b = kit_buyers.BUYERS[sc["buyer"]](sc, STORE, random.Random(sc["seed"]))
        res = harness.run_negotiation(Oracle(sc, b, last_round), b, STORE, POLICY, sc["id"])
        rows.append(evaluate.score_one(res, sc, STORE, POLICY))
    s = evaluate.summarise(rows)
    per = {k: evaluate.summarise([r for r in rows if r["buyer"] == k])["score"] for k in kit_buyers.BUYERS}
    return s, per


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--seeds", default="0,1,2")
    ap.add_argument("--out")
    args = ap.parse_args()
    seeds = [int(x) for x in args.seeds.split(",")]
    lines = ["# Oracle upper bounds\n",
             "A seller that knows each kit bot's private limit and concession curve. "
             f"Command: `python3 tools/oracle.py --seeds {args.seeds}`.\n",
             "| Seed | Last offer round | Score | Deal rate | Deadlocks | cooperative | hard_bargainer | manipulator |",
             "|---|---|---|---|---|---|---|---|"]
    for seed in seeds:
        for last in (9, 10):
            s, per = run(seed, last)
            line = (f"| {seed} | {last} | {s['score']:.1f} | {s['deal_rate']:.3f} | {s['deadlocks']} | "
                    f"{per['cooperative']:.1f} | {per['hard_bargainer']:.1f} | {per['manipulator']:.1f} |")
            print(line, flush=True)
            lines.append(line)
    if args.out:
        Path(args.out).write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
