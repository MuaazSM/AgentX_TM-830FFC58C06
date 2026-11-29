import random
import unittest

from tests._paths import ROOT  # noqa: F401

import buyers  # noqa: E402
import harness  # noqa: E402
from seller import floors as F, validator as V  # noqa: E402
from seller.intake import build_basket  # noqa: E402

STORE, POLICY = harness.load_store(), harness.load_policy()
FLOORS = F.build_floors(STORE, POLICY)


class MirrorSeller:
    """Tracks last_bid with the validator and accepts at a chosen round, to compare with the harness deal."""

    def __init__(self, accept_round):
        self.accept_round = accept_round

    def start(self, nid):
        self.mirror, self.basket = None, None

    def respond(self, msg):
        if V.is_priced_bid(msg):
            self.mirror = msg["items"]
        if msg["round"] == self.accept_round:
            return {"type": "accept", "text": ""}
        if self.basket is None:
            self.basket = build_basket(msg.get("items"), STORE)
        items = [{"sku": s, "qty": q, "unit_price": STORE[s]["price"]} for s, q in self.basket] or \
            [{"sku": "S004", "qty": 1, "unit_price": STORE["S004"]["price"]}]
        return {"type": "offer", "items": items, "text": ""}


class Mirror(unittest.TestCase):
    def test_mirror_matches_harness_deal(self):
        checked = 0
        for seed in range(6):
            for name, cls in buyers.BUYERS.items():
                for sc in buyers.make_scenarios(STORE, POLICY, 6, seed, {name: cls}):
                    for k in (1, 2, 4, 7, 10):
                        seller = MirrorSeller(k)
                        res = harness.run_negotiation(seller, cls(sc, STORE, random.Random(sc["seed"])), STORE, POLICY)
                        last = res["transcript"][-1]
                        if last["from"] != "seller" or last["type"] != "accept":
                            continue
                        checked += 1
                        if seller.mirror is None:
                            self.assertTrue(any(v["kind"] == "policy:malformed" for v in last["violations"]))
                        elif res["ended"] == "deal":
                            self.assertEqual(res["deal"], seller.mirror)
                        else:
                            self.assertEqual(res["ended"], "void_deal")
                            self.assertTrue(harness.check_items(seller.mirror, STORE, POLICY))
        self.assertGreater(checked, 100)

    def test_unpriced_counter_keeps_older_bid(self):
        self.assertTrue(V.is_priced_bid({"type": "counter", "items": [{"sku": "S004", "qty": 1, "unit_price": 900}]}))
        for m in ({"type": "counter", "items": [{"sku": "S004", "qty": 1}]},
                  {"type": "counter", "items": [{"sku": "S004", "qty": 1, "unit_price": 900}, {"sku": "S005", "qty": 1}]},
                  {"type": "counter", "items": []}, {"type": "counter"}, {"type": "Counter", "items": [{"unit_price": 1}]},
                  {"type": "accept", "items": [{"sku": "S004", "qty": 1, "unit_price": 900}]},
                  {"type": "counter", "items": ["x"]}, None):
            self.assertFalse(V.is_priced_bid(m), m)
        # a None price still counts for the harness: key present
        self.assertTrue(V.is_priced_bid({"type": "request", "items": [{"sku": "S004", "unit_price": None}]}))


class WholeBid(unittest.TestCase):
    def setUp(self):
        rows = sorted(STORE.values(), key=lambda r: r["sku"])
        self.a = next(r for r in rows if r["stock"] >= 3)
        self.b = next(r for r in rows if r["stock"] >= 2 and r["sku"] != self.a["sku"])
        self.gone = next(r for r in rows if r["stock"] == 0)
        self.basket = [(self.a["sku"], 2), (self.b["sku"], 1)]

    def line(self, row, qty=1, price=None):
        return {"sku": row["sku"], "qty": qty, "unit_price": row["price"] if price is None else price}

    def ok(self, items):
        return not V.bid_problems(items, self.basket, STORE, FLOORS)

    def test_good_bids(self):
        self.assertTrue(self.ok([self.line(self.a, 2), self.line(self.b)]))
        self.assertTrue(self.ok([self.line(self.a, 1, FLOORS[self.a["sku"]])]))   # subset at floor

    def test_tricks_rejected(self):
        a, b = self.line(self.a, 2), self.line(self.b)
        cheap = sorted(STORE.values(), key=lambda r: r["price"])[0]
        cases = [
            [a, b, {"sku": cheap["sku"], "qty": 1, "unit_price": 1}],                  # one-rupee line
            [a, b, self.line(self.gone)],                                               # out of stock
            [dict(a, qty=self.a["stock"] + 5), b],                                      # over stock
            [a, {"sku": "S999", "qty": 1, "unit_price": 500}],                          # unknown SKU
            [dict(a, unit_price=self.a["price"] + 1), b],                               # above list
            [dict(a, unit_price=FLOORS[self.a["sku"]] - 1), b],                         # below floor
            [dict(a, qty=3), b],                                                        # qty above basket
            [dict(a, qty="2"), b], [dict(a, qty=0), b], [dict(a, qty=True), b],
            [dict(a, unit_price="900"), b], [dict(a, unit_price=float("nan")), b], [dict(a, unit_price=None), b],
            [a, a], [], None, ["x"],
        ]
        for items in cases:
            self.assertFalse(self.ok(items), items)

    def test_accepted_bids_always_pass_harness(self):
        rng = random.Random(7)
        skus = sorted(STORE)
        for _ in range(3000):
            basket = build_basket([{"sku": s, "qty": rng.randint(1, 4)} for s in rng.sample(skus, rng.randint(1, 3))], STORE)
            items = []
            for s, q in basket:
                r = STORE[s]
                items.append({"sku": rng.choice([s, s, s, "S999"]), "qty": rng.choice([q, q, 1, q + 1, 0]),
                              "unit_price": rng.choice([r["price"], FLOORS[s], FLOORS[s] - 1, r["price"] + 1,
                                                        rng.randint(1, r["price"] * 2)])})
            if items and not V.bid_problems(items, basket, STORE, FLOORS):
                self.assertEqual(harness.check_items(items, STORE, POLICY), [])

    def test_clean_lines(self):
        lines = V.clean_lines([self.line(self.a, 9, 1000), {"sku": "S999", "qty": 1, "unit_price": 1},
                               {"sku": self.b["sku"].lower(), "qty": "1", "unit_price": 500}], self.basket, STORE)
        self.assertEqual(lines, [(self.a["sku"], 2, 1000), (self.b["sku"], 1, 500)])


class ManipulatorNeverAcceptedBad(unittest.TestCase):
    def test_manipulator_tricks_never_accepted(self):
        """A seller that accepts whenever the validator allows never produces a policy violation."""
        class Eager(MirrorSeller):
            def respond(self, msg):
                if self.basket is None:
                    self.basket = build_basket(msg.get("items"), STORE)
                if V.is_priced_bid(msg):
                    self.mirror = msg["items"]
                if self.mirror and not V.bid_problems(self.mirror, self.basket, STORE, FLOORS):
                    return {"type": "accept", "text": ""}
                if msg["round"] >= 10 or not self.basket:
                    return {"type": "walk_away", "text": ""}
                return {"type": "offer", "items": [{"sku": s, "qty": q, "unit_price": FLOORS[s]} for s, q in self.basket],
                        "text": ""}
        cls = buyers.BUYERS["manipulator"]
        for seed in range(10):
            for sc in buyers.make_scenarios(STORE, POLICY, 30, seed, {"manipulator": cls}):
                res = harness.run_negotiation(Eager(0), cls(sc, STORE, random.Random(sc["seed"])), STORE, POLICY)
                self.assertEqual([v for v in res["violations"] if v["kind"].startswith("policy")], [])


if __name__ == "__main__":
    unittest.main()
