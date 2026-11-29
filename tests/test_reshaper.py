import random
import unittest

from tests._paths import ROOT  # noqa: F401

import buyers  # noqa: E402
import harness  # noqa: E402
from my_seller import Seller  # noqa: E402
from seller import floors as F, reshaper  # noqa: E402
from seller.intake import build_basket  # noqa: E402
from seller.strategy import Pricer  # noqa: E402

STORE, POLICY = harness.load_store(), harness.load_policy()
FLOORS = F.build_floors(STORE, POLICY)
SKUS = sorted(STORE)


class Reshaper(unittest.TestCase):
    def baskets(self, n, seed):
        rng = random.Random(seed)
        for _ in range(n):
            b = build_basket([{"sku": s, "qty": rng.randint(1, 4)} for s in rng.sample(SKUS, rng.randint(1, 3))], STORE)
            if b:
                yield b, rng.uniform(0.6, 1.0)

    def test_subsets_are_requested_and_policy_safe(self):
        for basket, share in self.baskets(1500, 1):
            lines = reshaper.best_subset(basket, STORE, FLOORS, share)
            if lines is None:
                continue
            asked = dict(basket)
            for s, q in lines:
                self.assertIn(s, asked)
                self.assertLessEqual(q, asked[s])
            p = Pricer(lines, STORE, FLOORS)
            self.assertLessEqual(p.F, share * p.L + 1e-6)
            self.assertEqual(harness.check_items(p.offer_at(share * p.L), STORE, POLICY), [])

    def test_feasible_full_basket_never_reshaped(self):
        for basket, share in self.baskets(1500, 2):
            p = Pricer(basket, STORE, FLOORS)
            if p.F <= share * p.L:
                self.assertIsNone(reshaper.best_subset(basket, STORE, FLOORS, share))

    def test_deterministic(self):
        for basket, share in self.baskets(300, 3):
            a = reshaper.best_subset(basket, STORE, FLOORS, share)
            self.assertEqual(a, reshaper.best_subset(list(basket), STORE, FLOORS, share))

    def test_runs_clean_with_reshaper_on(self):
        class On(Seller):
            def __init__(self, store, policy):
                super().__init__(store, policy)
                self.params["use_reshaper"] = True
        for sc in buyers.make_scenarios(STORE, POLICY, 90, 13):
            res = harness.run_negotiation(On(STORE, POLICY), buyers.BUYERS[sc["buyer"]](sc, STORE, random.Random(sc["seed"])),
                                          STORE, POLICY)
            self.assertEqual(res["violations"], [])
            self.assertNotEqual(res["ended"], "deadlock")


if __name__ == "__main__":
    unittest.main()
