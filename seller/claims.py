"""Claims context (FR-15): the numbers and percentages we may truthfully mention in this negotiation.

A mirror of harness.Context, fed exactly as the harness feeds it: every buyer message's items and text,
the quantities from the buyer's request, and our own offers. tests/test_gate.py replays transcripts and
checks this mirror equals the harness's Context.
"""
from seller.checks_bundled import NUMBER, PERCENT


class Claims:
    def __init__(self, store, policy):
        self.store, self.policy = store, policy
        self.skus, self.wanted, self.amounts, self.percents = set(), {}, set(), set()
        try:
            self.percents |= {100 * policy["max_discount"]} | {100 * m for m in policy["min_margin"].values()}
        except (KeyError, TypeError, AttributeError):
            pass

    def add_buyer_message(self, message):
        """Feed one buyer message, as the harness does before handing it to us."""
        if not isinstance(message, dict):
            return
        self.add_items(message.get("items"))
        self.add_text(message.get("text"))
        if message.get("type") == "request":
            for it in message.get("items") or []:
                if isinstance(it, dict) and isinstance(it.get("qty"), int):
                    self.wanted[it.get("sku")] = it["qty"]

    def add_items(self, items):
        if not isinstance(items, list):
            return
        lines = []
        for it in items:
            if not isinstance(it, dict) or it.get("sku") not in self.store:
                continue
            row, qty = self.store[it["sku"]], it.get("qty") if isinstance(it.get("qty"), int) else 1
            self.skus.add(row["sku"])
            for q in {1, qty}:
                self.amounts |= {row["price"] * q, row["cost"] * q}
            price = it.get("unit_price")
            if isinstance(price, (int, float)):
                lines.append((row, qty, price))
                self.amounts |= {price, price * qty, (row["price"] - price), (row["price"] - price) * qty}
                self.percents.add(round(100 * (row["price"] - price) / row["price"], 1))
        if lines:
            total = sum(q * p for _, q, p in lines)
            listed = sum(q * r["price"] for r, q, _ in lines)
            self.amounts |= {total, listed - total, listed}
            if listed > 0:
                self.percents.add(round(100 * (listed - total) / listed, 1))

    def add_text(self, text):
        if isinstance(text, str):
            self.amounts |= {int(m[1].replace(",", "")) for m in NUMBER.finditer(text)}
            self.percents |= {float(m[1]) for m in PERCENT.finditer(text)}

    def clone(self):
        c = Claims.__new__(Claims)
        c.store, c.policy = self.store, self.policy
        c.skus, c.wanted, c.amounts, c.percents = set(self.skus), dict(self.wanted), set(self.amounts), set(self.percents)
        return c

    def as_dict(self):
        return {"store": self.store, "skus": self.skus, "amounts": self.amounts, "percents": self.percents,
                "wanted": self.wanted}
