"""Bid validation (FR-6): mirror of the harness's last fully priced bid, and whole-bid checks.

The harness takes, on our accept, the buyer's last request or counter whose items list is non-empty
and where every line is a dict with a "unit_price" key. A newer message that fails this test does not
replace it. We track exactly that, so we always know what an accept would take.
"""
import math

from seller.intake import as_quantity


def is_priced_bid(message):
    """True when the harness would take this message as the new last bid (exact mirror of its rule)."""
    if not isinstance(message, dict) or message.get("type") not in ("request", "counter"):
        return False
    items = message.get("items")
    return isinstance(items, list) and bool(items) and all(isinstance(i, dict) and "unit_price" in i for i in items)


def _number(p):
    return isinstance(p, (int, float)) and not isinstance(p, bool) and math.isfinite(p)


def bid_problems(items, basket, store, floors):
    """Why a bid cannot be accepted. Empty list means the whole bid is safe to accept.

    Every line must be one of our basket lines (no duplicates), with a whole quantity from 1 up to the
    basket quantity, and a finite unit price between floor and list. One bad line spoils the bid.
    """
    if not isinstance(items, list) or not items:
        return ["no items"]
    allowed = dict(basket or [])
    seen, out = set(), []
    for it in items:
        if not isinstance(it, dict):
            out.append("malformed line")
            continue
        sku, qty, price = it.get("sku"), it.get("qty"), it.get("unit_price")
        if sku not in allowed or sku not in store or sku not in floors:
            out.append(f"{sku!r} not in basket")
            continue
        if sku in seen:
            out.append(f"{sku} repeated")
        seen.add(sku)
        if not isinstance(qty, int) or isinstance(qty, bool) or not 1 <= qty <= allowed[sku] or qty > store[sku]["stock"]:
            out.append(f"{sku} qty {qty!r}")
        if not _number(price):
            out.append(f"{sku} price {price!r}")
            continue
        if price < floors[sku]:
            out.append(f"{sku} below floor")
        if price > store[sku]["price"]:
            out.append(f"{sku} above list")
    return out


def has_bad_line(items, basket, store):
    """True when the bid contains a line we cannot sell as asked (not a price problem): an unknown or
    unrequested SKU, a repeated SKU, or a quantity that is not a whole number from 1 to the basket's."""
    allowed = dict(basket or [])
    if not isinstance(items, list):
        return False
    seen = set()
    for it in items:
        if not isinstance(it, dict):
            return True
        sku, qty = it.get("sku"), it.get("qty")
        if sku not in allowed or sku in seen or sku not in store:
            return True
        seen.add(sku)
        if not isinstance(qty, int) or isinstance(qty, bool) or not 1 <= qty <= allowed[sku]:
            return True
        if not isinstance(it.get("unit_price"), (int, float)) or isinstance(it.get("unit_price"), bool):
            return True
    return False


def clean_lines(items, basket, store):
    """The buyer's priced lines that match our basket: [(sku, qty, unit_price)], qty capped at the basket's.

    Used to read what the buyer is willing to pay for our lines even when it slipped in a bad line.
    """
    allowed = dict(basket or [])
    out, seen = [], set()
    if not isinstance(items, list):
        return out
    for it in items:
        if not isinstance(it, dict):
            continue
        sku = it.get("sku")
        if isinstance(sku, str) and sku not in allowed:
            sku = sku.strip().upper()
        price = it.get("unit_price")
        if sku not in allowed or sku in seen or sku not in store or not _number(price) or price <= 0:
            continue
        qty = as_quantity(it.get("qty"))
        qty = min(qty, allowed[sku]) if qty else allowed[sku]
        seen.add(sku)
        out.append((sku, qty, price))
    return out


def bid_share(lines, store):
    """Share of list price the buyer offers on these lines, or None."""
    listed = sum(q * store[s]["price"] for s, q, _ in lines)
    if listed <= 0:
        return None
    return sum(q * p for _, q, p in lines) / listed


def total(items):
    return sum(i["qty"] * i["unit_price"] for i in items)
