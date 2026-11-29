"""Basket reshaper (FR-10). Code only, deterministic, exhaustive over at most 3 lines x 4 units.

When the buyer's projected willingness (a share of list price) cannot cover the floor of the full basket,
find the sub-basket (fewer lines or units, only what the buyer asked for) with the most profit whose floor
is at or below what the buyer would pay for it. A partial deal beats no deal. A full basket that is
feasible is never reshaped.
"""
import itertools

from seller.strategy import Pricer


def best_subset(basket, store, floors, share):
    """[(sku, qty)] to offer instead of the full basket, or None. share: projected willingness / list."""
    if not basket or share is None or share <= 0:
        return None
    full = Pricer(basket, store, floors)
    if full.F <= share * full.L:
        return None
    best = None
    ranges = [range(0, q + 1) for _, q in basket]
    for qtys in itertools.product(*ranges):
        lines = [(s, q) for (s, _), q in zip(basket, qtys) if q > 0]
        if not lines or lines == list(basket):
            continue
        p = Pricer(lines, store, floors)
        pay = share * p.L
        if p.F > pay:
            continue
        items = p.offer_at(pay)
        profit = sum(i["qty"] * (i["unit_price"] - store[i["sku"]]["cost"]) for i in items)
        key = (profit, len(lines), sum(q for _, q in lines), tuple(lines))
        if best is None or key > best[0]:
            best = (key, lines)
    return best[1] if best else None
