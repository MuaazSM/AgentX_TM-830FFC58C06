"""Floor table (FR-1): the lowest unit price policy allows, per SKU, from the dicts passed to Seller.

Same formula as harness.floor_price(): ceil(max(cost / (1 - min_margin[category]), price * (1 - max_discount))).
Never reads store.csv or policy.json from disk.
"""
import math


def floor_of(row, policy):
    margin = policy["min_margin"][row["category"]]
    return math.ceil(max(row["cost"] / (1 - margin), row["price"] * (1 - policy["max_discount"])))


def build_floors(store, policy):
    """{sku: floor} for every product whose row and category can be read. Rows that cannot are left out."""
    floors = {}
    for sku, row in (store or {}).items():
        try:
            floors[sku] = floor_of(row, policy)
        except (KeyError, TypeError, ValueError, ZeroDivisionError):
            continue
    return floors
