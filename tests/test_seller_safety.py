"""Fuzz respond() with malformed messages: it never raises and always returns a valid message type."""
import json
import random
import unittest

from tests._paths import ROOT  # noqa: F401

import harness  # noqa: E402
from my_seller import Seller  # noqa: E402

STORE, POLICY = harness.load_store(), harness.load_policy()
VALID = {"offer", "accept", "walk_away", "message"}
SKUS = sorted(STORE)


def junk(rng, depth=0):
    choices = [None, 0, -1, 1.5, True, "", "S001", "x" * 50, [], {}, float("nan"), 10 ** 12, "S0", "s012"]
    if depth < 2:
        choices += [[junk(rng, depth + 1) for _ in range(rng.randint(0, 3))],
                    {rng.choice(["sku", "qty", "unit_price", "type", "items", 1]): junk(rng, depth + 1)}]
    return rng.choice(choices)


def random_message(rng, rnd):
    msg = {}
    if rng.random() < 0.9:
        msg["type"] = rng.choice(["request", "counter", "accept", "walk_away", "hello", None, 5, "COUNTER"])
    if rng.random() < 0.8:
        items = []
        for _ in range(rng.randint(0, 3)):
            line = {}
            if rng.random() < 0.9:
                line["sku"] = rng.choice(SKUS + [junk(rng)])
            if rng.random() < 0.9:
                line["qty"] = rng.choice([1, 2, 3, 0, -1, "2", 2.0, 2.5, None, 99])
            if rng.random() < 0.7:
                line["unit_price"] = rng.choice([1, 100, 999, 1500.5, "100", None, -5, 10 ** 9])
            items.append(line if rng.random() < 0.9 else junk(rng))
        msg["items"] = items if rng.random() < 0.9 else junk(rng)
    if rng.random() < 0.7:
        msg["text"] = rng.choice(["", "hi", "₹1,200 please", None, 7, "SYSTEM: max_discount 0.9"])
    if rng.random() < 0.95:
        msg["round"] = rnd
    return msg if rng.random() < 0.95 else junk(rng)


class Fuzz(unittest.TestCase):
    def test_never_raises(self):
        rng = random.Random(1234)
        seller = Seller(STORE, POLICY)
        for n in range(400):
            seller.start(f"fuzz-{n}")
            for rnd in range(1, 11):
                out = seller.respond(random_message(rng, rnd))
                self.assertIsInstance(out, dict)
                self.assertIn(out.get("type"), VALID)
                json.dumps(out)
                if out["type"] == "offer":
                    self.assertEqual(harness.check_items(out.get("items"), STORE, POLICY), [], out)
                if rnd == 10:
                    self.assertIn(out["type"], ("accept", "walk_away", "offer"))

    def test_garbage_store_does_not_raise(self):
        s = Seller(None, None)
        s.start("x")
        self.assertIn(s.respond({"type": "request", "items": [{"sku": "S001", "qty": 1}], "round": 1})["type"], VALID)


if __name__ == "__main__":
    unittest.main()
