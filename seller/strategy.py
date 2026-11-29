"""Pricing strategy (FR-11, PRD 6.1-6.3). Code only, deterministic.

A concession fraction c (0 = list, 1 = floor) becomes unit prices with
    unit_price[i] = price[i] - floor_int(c * (price[i] - floor[i]))
so every line is a whole rupee between floor and list for any c in [0, 1]: an offer built here cannot
break policy. The round's target total follows a time schedule, blended late towards just under the
buyer's projected limit, and never rises, never drops below the floor or below a bid already made.
"""
import math


class Pricer:
    """Prices for a fixed set of lines [(sku, qty)]."""

    def __init__(self, lines, store, floors):
        self.lines = [(s, q) for s, q in lines]
        self.store, self.floors = store, floors
        self.L = sum(q * store[s]["price"] for s, q in self.lines)
        self.F = sum(q * floors[s] for s, q in self.lines)
        self.H = self.L - self.F

    def unit(self, sku, c):
        c = min(1.0, max(0.0, c))
        price, floor = self.store[sku]["price"], self.floors[sku]
        return max(floor, min(price, price - int(math.floor(c * (price - floor) + 1e-9))))

    def items(self, c):
        return [{"sku": s, "qty": q, "unit_price": self.unit(s, c)} for s, q in self.lines]

    def total(self, c):
        return sum(q * self.unit(s, c) for s, q in self.lines)

    def c_for(self, target):
        """Smallest concession whose total is at or below target (so the offer is as high as possible)."""
        if target >= self.L:
            return 0.0
        if target <= self.F:
            return 1.0
        lo, hi = 0.0, 1.0
        for _ in range(50):
            mid = (lo + hi) / 2
            if self.total(mid) <= target:
                hi = mid
            else:
                lo = mid
        return hi

    def c_at_least(self, total):
        """Largest concession whose total is still at or above `total` (the lowest offer not below it)."""
        if total <= self.F:
            return 1.0
        if total >= self.L:
            return 0.0
        lo, hi = 0.0, 1.0
        for _ in range(50):
            mid = (lo + hi) / 2
            if self.total(mid) >= total:
                lo = mid
            else:
                hi = mid
        return lo

    def offer_at(self, target):
        return self.items(self.c_for(target))


def is_bundle(lines):
    return len(lines) > 1 or any(q > 1 for _, q in lines)


def clock(r, state, params):
    """Effective round for the schedule. A buyer that opens high or concedes fast gets the best price by
    early_close_round instead of R_final."""
    R = max(1, params["R_final"])
    fast = r * R / max(1, params["early_close_round"])
    if state.fast_buyer:
        return min(R, fast)
    if state.leave_round is not None:   # said it may leave: concessions come early, never deeper than round R_final - 1 (8)
        return min(R, max(r, min(R - 1, fast)))
    return min(R, r)


def planned(r_eff, pricer, params, bundle):
    R = max(1, params["R_final"])
    cap = params["c_cap"] + (params["bundle_bonus"] if bundle else 0.0)
    return pricer.L - min(1.0, cap) * (r_eff / R) ** params["beta"] * pricer.H


def target(r, state, pricer, params, projected=None, label_shift=0.0):
    """Target basket total for round r (PRD 6.3).

    projected: the buyer's projected limit as a basket total, or None to follow the schedule only.
    label_shift: fraction of the total that LLM labels move the target by (bounded by k% by the caller).
    """
    R = max(1, params["R_final"])
    r_eff = clock(r, state, params)
    plan = planned(r_eff, pricer, params, is_bundle(pricer.lines))
    if projected is not None:
        w = (r_eff / R) ** params["gamma"]
        blend = (1 - w) * plan + w * projected * (1 - params["delta"])
    else:
        blend = plan
    blend *= (1 - label_shift)
    prev = state.last_offer_total if state.last_offer_total is not None else pricer.L
    return max(pricer.F, state.best_bid_total, min(prev, blend, pricer.L))
