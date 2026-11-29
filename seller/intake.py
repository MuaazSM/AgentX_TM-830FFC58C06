"""Defensive message intake (FR-4) and the basket builder (FR-5). Nothing here raises."""

KNOWN_TYPES = ("request", "counter", "accept", "walk_away")


def read_message(message):
    """(type, items, round, text) from any input. Unknown types come back as their string; junk as None."""
    if not isinstance(message, dict):
        return None, None, None, ""
    mtype = message.get("type")
    mtype = mtype.strip().lower() if isinstance(mtype, str) else None
    items = message.get("items")
    items = items if isinstance(items, list) else None
    rnd = message.get("round")
    rnd = rnd if isinstance(rnd, int) and not isinstance(rnd, bool) else None
    text = message.get("text")
    text = text if isinstance(text, str) else ""
    return mtype, items, rnd, text


def as_quantity(q):
    """A whole positive quantity from an int, an integral float or a digit string; otherwise None."""
    if isinstance(q, bool):
        return None
    if isinstance(q, int):
        return q if q > 0 else None
    if isinstance(q, float) and q.is_integer():
        return int(q) if q > 0 else None
    if isinstance(q, str) and q.strip().isdigit():
        n = int(q.strip())
        return n if n > 0 else None
    return None


def norm_sku(sku, store):
    if not isinstance(sku, str):
        return None
    if sku in store:
        return sku
    s = sku.strip().upper()
    return s if s in store else None


def build_basket(items, store):
    """[(sku, qty)] for known SKUs in stock, qty = min(asked, stock). Duplicates are merged. May be empty."""
    if not isinstance(items, list):
        return []
    wanted, order = {}, []
    for it in items:
        if not isinstance(it, dict):
            continue
        sku = norm_sku(it.get("sku"), store)
        qty = as_quantity(it.get("qty", 1))
        if sku is None or qty is None:
            continue
        if sku not in wanted:
            order.append(sku)
            wanted[sku] = 0
        wanted[sku] += qty
    basket = []
    for sku in order:
        try:
            stock = int(store[sku]["stock"])
        except (KeyError, TypeError, ValueError):
            continue
        qty = min(wanted[sku], stock)
        if qty > 0:
            basket.append((sku, qty))
    return basket
