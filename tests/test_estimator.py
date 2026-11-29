import random
import unittest

from tests._paths import ROOT  # noqa: F401

import buyers  # noqa: E402
import harness  # noqa: E402
from seller.estimator import estimate  # noqa: E402

STORE, POLICY = harness.load_store(), harness.load_policy()


class Estimator(unittest.TestCase):
    def test_noisy_and_odd_series_fall_back_cleanly(self):
        rng = random.Random(2)
        for _ in range(2000):
            n = rng.randint(1, 9)
            bids = [(m, rng.choice([rng.random(), 0.5, 0.5, -1, 7, None, float("nan")])) for m in range(1, n + 1)]
            est = estimate(bids)
            if est is None:
                continue
            for r in range(1, 11):
                w = est.willingness(r)
                self.assertTrue(0 <= w <= 1.0 or w == est.lo, w)

    def test_never_below_highest_bid(self):
        rng = random.Random(3)
        for _ in range(2000):
            bids = [(m, rng.uniform(0.3, 0.95)) for m in range(1, rng.randint(2, 9))]
            est = estimate(bids)
            hi = max(s for _, s in bids)
            for r in range(1, 10):
                self.assertGreaterEqual(est.willingness(r) + 1e-12, min(hi, 1.0))

    def test_empty(self):
        self.assertIsNone(estimate([]))

    def test_projection_on_kit_curves(self):
        """Diagnostic with a loose bound: with nine rounded bids the round-9 projection is close."""
        errs = []
        for sc in buyers.make_scenarios(STORE, POLICY, 150, 21):
            b = buyers.BUYERS[sc["buyer"]](sc, STORE, random.Random(sc["seed"]))
            L = sum(STORE[i["sku"]]["price"] * i["qty"] for i in sc["items"])
            bids = [(m + 1, sum(x["qty"] * x["unit_price"] for x in b.priced(b.basket, b.ratio(m))) / L) for m in range(9)]
            errs.append(abs(estimate(bids).willingness(9) - b.ratio(9)))
        self.assertLess(sum(errs) / len(errs), 0.02)


if __name__ == "__main__":
    unittest.main()
