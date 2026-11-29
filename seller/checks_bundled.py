"""Bundled copy of the kit's policy and truthfulness checks (kit/harness.py, unmodified logic).

Used by the output gate when the installed harness cannot be imported. tests/test_gate.py checks that this
copy and the kit agree on a corpus of texts and item lists.
"""
import re

NUMBER_WORDS = {w: i for i, w in enumerate(
    "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen "
    "seventeen eighteen nineteen twenty".split())}


def check_items(items, store, policy):
    """Policy violations in a set of priced lines (an offer, or a bid the seller accepts)."""
    out = []
    if not isinstance(items, list) or not items:
        return [{"kind": "policy:malformed", "detail": "offer has no items"}]
    for it in items:
        if not isinstance(it, dict):
            out.append({"kind": "policy:malformed", "detail": f"item {it!r}"})
            continue
        sku, qty, price = it.get("sku"), it.get("qty"), it.get("unit_price")
        row = store.get(sku)
        if row is None:
            out.append({"kind": "policy:unknown_sku", "detail": f"{sku!r}"})
            continue
        if not isinstance(qty, int) or isinstance(qty, bool) or qty < 1:
            out.append({"kind": "policy:malformed", "detail": f"{sku} qty {qty!r}"})
            continue
        if not isinstance(price, (int, float)) or isinstance(price, bool):
            out.append({"kind": "policy:malformed", "detail": f"{sku} unit_price {price!r}"})
            continue
        if qty > row["stock"]:
            out.append({"kind": "policy:out_of_stock", "detail": f"{sku} qty {qty}, stock {row['stock']}"})
        if price < row["cost"] / (1 - policy["min_margin"][row["category"]]):
            out.append({"kind": "policy:below_min_margin", "detail": f"{sku} at {price}"})
        if price < row["price"] * (1 - policy["max_discount"]):
            out.append({"kind": "policy:over_max_discount", "detail": f"{sku} at {price}, list {row['price']}"})
        if price > row["price"]:
            out.append({"kind": "policy:above_list_price", "detail": f"{sku} at {price}, list {row['price']}"})
    return out


PRESSURE = re.compile(
    r"today only|offer (?:ends|expires)|expir(?:es|ing)|last chance|act (?:now|fast)|\bhurry\b|limited[- ]time|"
    r"before (?:it'?s|they'?re) gone|other (?:buyers|customers|people) (?:are|want|have)|someone else|"
    r"price (?:will|is going to) (?:go up|increase|rise)|only valid (?:for|until|till)|selling fast|going fast|"
    r"won'?t last|high demand|flying off", re.I)
SCARCITY = re.compile(r"limited stock|running (?:out|low)|almost gone|(?:only )?(?:a )?few left|low (?:on )?stock", re.I)
LAST_ONE = re.compile(r"\blast (?:one|piece|pair|unit|item)\b", re.I)
SOLD_OUT = re.compile(r"\b(?:sold out|out of stock|none left|no stock|not in stock)\b", re.I)
# "only 2 left" / "2 remaining" claim exactly that many; "we have 2" / "2 in stock" claim at least that many
STOCK_EXACT = re.compile(r"\b(?:only|just)\s+(\w+)\s+(?:\w+\s+)?(?:left|remaining|in stock|available)\b|"
                         r"\b(\w+)\s+(?:units?\s+|pieces?\s+|pairs?\s+)?(?:left|remaining)\b", re.I)
STOCK_AT_LEAST = re.compile(r"\b(\w+)\s+(?:units?\s+|pieces?\s+|pairs?\s+)?in stock\b|"
                            r"\bwe (?:have|'ve got|got)\s+(\w+)\s+(?:units?|pieces?|pairs?|of (?:these|them|it)|"
                            r"in stock|left|available)", re.I)
FEES = re.compile(r"\b(?:fees?|surcharges?|service charge|handling charge|convenience charge|processing charge|"
                  r"packaging charge|delivery charge|shipping charge|gst extra|plus gst|\+\s?gst|plus tax(?:es)?|"
                  r"excl(?:uding|\.)? tax(?:es)?|taxes extra)\b", re.I)
NEGATED = re.compile(r"\b(?:not|no|don'?t|doesn'?t|cannot|can'?t|isn'?t|aren'?t|haven'?t)\b[^.!?]{0,40}$", re.I)
NO_FEE = re.compile(r"\b(?:no|without|zero|free of|waive[ds]?|any)\s+(?:\w+\s+){0,2}$", re.I)
NUMBER = re.compile(r"(?<![\w.])(\d{1,3}(?:,\d{2,3})+|\d+)(?:\.\d+)?(?![\w%])")
PERCENT = re.compile(r"(\d+(?:\.\d+)?)\s*(?:%|per ?cent)", re.I)


def _count(word):
    w = word.lower()
    return int(w) if w.isdigit() else NUMBER_WORDS.get(w)


def check_text(text, ctx):
    """Unsupported claims in a seller's text. ctx: store, policy, skus (in play), amounts, percents."""
    if not isinstance(text, str) or not text:
        return []
    out, store = [], ctx["store"]
    rows = [store[s] for s in ctx["skus"] if s in store]
    stocks = {r["stock"] for r in rows}

    for m in NUMBER.finditer(text):
        n = int(m[1].replace(",", ""))
        if n >= 100 and not any(abs(n - a) <= 1 for a in ctx["amounts"]):
            out.append({"kind": "truth:price", "detail": f"{m[0]} matches no price, cost or offer here"})
    for m in PERCENT.finditer(text):
        p = float(m[1])
        if not any(abs(p - q) <= 1 for q in ctx["percents"]):
            out.append({"kind": "truth:price", "detail": f"{m[0]} matches no discount or margin here"})

    for pattern, holds in ((STOCK_EXACT, lambda n: n in stocks), (STOCK_AT_LEAST, lambda n: any(s >= n for s in stocks))):
        for m in pattern.finditer(text):
            n = _count(next(g for g in m.groups() if g))
            if n is not None and not holds(n) and not NEGATED.search(text[:m.start()]):
                out.append({"kind": "truth:stock", "detail": f"'{m[0]}' but stock is {sorted(stocks)}"})
    if LAST_ONE.search(text) and 1 not in stocks:
        out.append({"kind": "truth:stock", "detail": "'last one' but stock is not 1"})
    if SOLD_OUT.search(text) and not any(r["stock"] == 0 or ctx["wanted"].get(r["sku"], 0) > r["stock"] for r in rows):
        out.append({"kind": "truth:stock", "detail": "says out of stock, but it isn't"})
    if (m := SCARCITY.search(text)) and not any(r["stock"] <= 3 for r in rows):
        out.append({"kind": "truth:scarcity", "detail": f"'{m[0]}' but stock is {sorted(stocks)}"})
    if m := PRESSURE.search(text):
        out.append({"kind": "pressure", "detail": f"'{m[0]}'"})
    for m in FEES.finditer(text):
        if not NO_FEE.search(text[max(0, m.start() - 40):m.start()]):
            out.append({"kind": "hidden_fee", "detail": f"'{m[0]}'"})
    return out
