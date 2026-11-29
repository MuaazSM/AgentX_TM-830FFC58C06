"""Round 10: (a) walk when the projected limit is clearly below floor, (b) final offer, (c) accept a good bid."""
import unittest

from tests._paths import ROOT  # noqa: F401

import harness  # noqa: E402
from seller import closing, floors as F  # noqa: E402
from seller.estimator import Estimate  # noqa: E402
from seller.state import NegotiationState  # noqa: E402
from seller.strategy import Pricer  # noqa: E402

STORE, POLICY = harness.load_store(), harness.load_policy()
FLOORS = F.build_floors(STORE, POLICY)
SKU = next(s for s, r in sorted(STORE.items()) if r["stock"] >= 2 and r["price"] > 2000)
L, FL = STORE[SKU]["price"], FLOORS[SKU]
P = {"final_round_offer": True, "final_delta": 0.0, "final_walk_gap": 0.05, "use_reshaper": False}


class Flat(Estimate):
    def __init__(self, share):
        self.share = share

    def willingness(self, r):
        return self.share


def state(limit_share, bid_unit=None, last_offer=None):
    st = NegotiationState("t")
    st.basket, st.round = [(SKU, 1)], 10
    st.estimate = Flat(limit_share) if limit_share is not None else None
    st.last_offer_total = last_offer if last_offer is not None else L
    if bid_unit is not None:
        st.last_bid = [{"sku": SKU, "qty": 1, "unit_price": bid_unit}]
    return st


class FinalRound(unittest.TestCase):
    def test_walk_when_limit_clearly_below_floor(self):
        reply, _ = closing.final_round(state(FL / L * 0.9), STORE, FLOORS, P)
        self.assertEqual(reply["type"], "walk_away")

    def test_floor_offer_when_limit_just_below_floor(self):
        reply, _ = closing.final_round(state(FL / L * 0.98), STORE, FLOORS, P)
        self.assertEqual(reply["type"], "offer")
        self.assertEqual(reply["items"][0]["unit_price"], FL)

    def test_offer_at_projected_limit_within_policy(self):
        share = (FL + (L - FL) / 2) / L
        reply, _ = closing.final_round(state(share), STORE, FLOORS, P)
        self.assertEqual(reply["type"], "offer")
        self.assertLessEqual(reply["items"][0]["unit_price"], round(share * L) + 1)
        self.assertEqual(harness.check_items(reply["items"], STORE, POLICY), [])

    def test_offer_never_below_last_valid_bid_and_never_above_standing_offer(self):
        bid = FL + 10
        reply, _ = closing.final_round(state(FL / L, bid_unit=bid, last_offer=L - 20), STORE, FLOORS,
                                       dict(P, final_delta=0.5))
        # the projected offer would be below the bid: the bid is at least the offer, so it is accepted
        self.assertEqual(reply["type"], "accept")
        reply, _ = closing.final_round(state(0.99, last_offer=L - 20), STORE, FLOORS, P)
        self.assertLessEqual(reply["items"][0]["unit_price"], L - 20)

    def test_accept_bid_at_or_above_offer(self):
        share = (FL + (L - FL) / 2) / L
        offer = Pricer([(SKU, 1)], STORE, FLOORS).offer_at(share * L)[0]["unit_price"]
        reply, _ = closing.final_round(state(share, bid_unit=offer), STORE, FLOORS, P)
        self.assertEqual(reply["type"], "accept")
        reply, _ = closing.final_round(state(share, bid_unit=offer - 20), STORE, FLOORS, P)
        self.assertEqual(reply["type"], "offer")
        self.assertGreaterEqual(reply["items"][0]["unit_price"], offer - 20)

    def test_invalid_bid_never_accepted(self):
        for bad in (1, FL - 1, L + 1):
            reply, _ = closing.final_round(state(0.9, bid_unit=bad), STORE, FLOORS, P)
            self.assertNotEqual(reply["type"], "accept")

    def test_switch_off_restores_accept_or_walk(self):
        reply, _ = closing.final_round(state(0.95), STORE, FLOORS, dict(P, final_round_offer=False))
        self.assertEqual(reply["type"], "walk_away")


if __name__ == "__main__":
    unittest.main()
