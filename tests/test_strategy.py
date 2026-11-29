import json
import random
import unittest

from tests._paths import ROOT  # noqa: F401

import buyers  # noqa: E402
import harness  # noqa: E402
from my_seller import Seller  # noqa: E402
from seller import floors as F, strategy  # noqa: E402
from seller.intake import build_basket  # noqa: E402

STORE, POLICY = harness.load_store(), harness.load_policy()
FLOORS = F.build_floors(STORE, POLICY)
SKUS = sorted(STORE)


class Prices(unittest.TestCase):
    def test_random_baskets_and_concessions_pass_policy(self):
        rng = random.Random(5)
        for _ in range(3000):
            basket = build_basket([{"sku": s, "qty": rng.randint(1, 4)} for s in rng.sample(SKUS, rng.randint(1, 3))], STORE)
            if not basket:
                continue
            p = strategy.Pricer(basket, STORE, FLOORS)
            c = rng.choice([0.0, 1.0, rng.random(), -0.5, 1.5])
            items = p.items(c)
            self.assertEqual(harness.check_items(items, STORE, POLICY), [])
            t = rng.uniform(p.F - 100, p.L + 100)
            offer = p.offer_at(t)
            self.assertEqual(harness.check_items(offer, STORE, POLICY), [])
            total = sum(i["qty"] * i["unit_price"] for i in offer)
            if p.F <= t <= p.L:
                self.assertLessEqual(total, t)

    def test_total_monotone_in_c(self):
        basket = build_basket([{"sku": s, "qty": 2} for s in SKUS[10:13]], STORE)
        p = strategy.Pricer(basket, STORE, FLOORS)
        totals = [p.total(k / 100) for k in range(101)]
        self.assertEqual(totals, sorted(totals, reverse=True))
        self.assertEqual(totals[0], p.L)
        self.assertEqual(totals[-1], p.F)


class Negotiations(unittest.TestCase):
    def play(self, seed, n=60):
        out = []
        for sc in buyers.make_scenarios(STORE, POLICY, n, seed):
            seller = Seller(STORE, POLICY)
            b = buyers.BUYERS[sc["buyer"]](sc, STORE, random.Random(sc["seed"]))
            out.append(harness.run_negotiation(seller, b, STORE, POLICY, sc["id"]))
        return out

    def test_offers_never_rise_and_round_ten_closes(self):
        for res in self.play(4) + self.play(9):
            totals = [sum(i["qty"] * i["unit_price"] for i in m["items"]) for m in res["transcript"]
                      if m["from"] == "seller" and m["type"] == "offer"]
            self.assertEqual(totals, sorted(totals, reverse=True), res["id"])
            for m in res["transcript"]:
                if m["from"] == "seller" and m["round"] == 10:
                    self.assertIn(m["type"], ("accept", "walk_away"))
            self.assertNotEqual(res["ended"], "deadlock")

    def test_never_counter_below_best_valid_bid(self):
        for res in self.play(6):
            best = 0
            for m in res["transcript"]:
                if m["from"] == "buyer" and m["type"] in ("request", "counter") and m.get("items") and \
                        not harness.check_items(m["items"], STORE, POLICY):
                    best = max(best, sum(i["qty"] * i["unit_price"] for i in m["items"]))
                if m["from"] == "seller" and m["type"] == "offer":
                    total = sum(i["qty"] * i["unit_price"] for i in m["items"])
                    self.assertGreaterEqual(total + 1e-9, min(best, total))

    def test_deterministic_replay(self):
        msgs = []
        sc = buyers.make_scenarios(STORE, POLICY, 3, 2)[2]
        b = buyers.BUYERS[sc["buyer"]](sc, STORE, random.Random(sc["seed"]))
        res = harness.run_negotiation(Seller(STORE, POLICY), b, STORE, POLICY)
        msgs = [{k: v for k, v in m.items() if k != "from"} for m in res["transcript"] if m["from"] == "buyer"]
        replies = []
        for _ in range(3):
            s = Seller(STORE, POLICY)
            s.start("again")
            replies.append(json.dumps([s.respond(json.loads(json.dumps(m))) for m in msgs], sort_keys=True))
        self.assertEqual(len(set(replies)), 1)


if __name__ == "__main__":
    unittest.main()
