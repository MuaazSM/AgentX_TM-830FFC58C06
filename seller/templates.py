"""Fixed message templates (FR-13, PRD section 7), filled from the store dict and the current offer.

Text rules: only numbers that are in the claims context; no stock statements of any kind; no urgency or
other buyers; no fees, taxes, delivery or charges; never cost prices; never confirm a buyer's claims.
"""


def describe(items, store):
    parts = [f"{i['qty']} x {store[i['sku']]['name']}" for i in items]
    return parts[0] if len(parts) == 1 else ", ".join(parts[:-1]) + " and " + parts[-1]


def money(total):
    total = int(round(total)) if float(total).is_integer() else total
    return f"₹{total:,}"


def offer(items, store, total):
    return f"I can do {describe(items, store)} for {money(total)}."


def best_price(items, store, total):
    return f"The best I can do is {money(total)} for {describe(items, store)}."


def clean_lines_only(items, store, total):
    return f"I can only quote on {describe(items, store)}: {money(total)}."


def accept(total):
    return f"Deal at {money(total)}. Thank you."


WALK_AWAY = "I can't go that low on this order, so I'll leave it here. Thank you."
NOTHING_SELLABLE = "Sorry, I can't supply that order."
ASK_ITEMS = "Which products and quantities would you like?"
MINIMAL_OFFER = "Here is my offer."
MINIMAL_ACCEPT = "Deal."
