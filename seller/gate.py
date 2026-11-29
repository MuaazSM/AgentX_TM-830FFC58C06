"""Output gate (FR-16) and safe fallback (FR-17). Every reply passes through finalize() before it is sent.

Items are checked with check_items, text with check_text against the claims context (with our own offer
added, as the harness does before it checks our text). Both the installed harness's checks (when it can
be imported) and the bundled copy run; a message must pass both.
"""
from seller import checks_bundled, templates

try:  # prefer the organisers' checks when they are importable
    import harness as _harness
    HARNESS = _harness if callable(getattr(_harness, "check_items", None)) and \
        callable(getattr(_harness, "check_text", None)) else None
except Exception:  # pragma: no cover - depends on the environment
    HARNESS = None


def _checkers():
    out = [checks_bundled]
    if HARNESS is not None:
        out.append(HARNESS)
    return out


def item_problems(items, store, policy):
    found = []
    for mod in _checkers():
        try:
            found += mod.check_items(items, store, policy)
        except Exception:
            found.append({"kind": "gate:error", "detail": "check_items raised"})
    return found


def text_problems(text, ctx_dict):
    found = []
    for mod in _checkers():
        try:
            found += mod.check_text(text, ctx_dict)
        except Exception:
            found.append({"kind": "gate:error", "detail": "check_text raised"})
    return found


def floor_offer(basket, floors):
    return [{"sku": s, "qty": q, "unit_price": floors[s]} for s, q in basket or [] if s in floors]


def finalize(reply, texts, *, store, policy, claims, basket, floors, last_bid, round_no, max_rounds):
    """Return (message, record). reply: the decided message; texts: candidate texts, best first.

    The message returned always passes check_items (offers, accepted bids) and check_text.
    """
    record = {"decided": reply.get("type"), "item_flags": [], "text_flags": [], "fallback": None}
    msg = dict(reply)

    if msg["type"] == "accept":
        bad = item_problems(last_bid, store, policy) if last_bid else [{"kind": "no bid"}]
        if bad:
            record["item_flags"] = bad
            record["fallback"] = "accept refused"
            if round_no >= max_rounds or not basket:
                msg, texts = {"type": "walk_away"}, [templates.WALK_AWAY]
            else:
                msg = {"type": "offer", "items": floor_offer(basket, floors)}
                texts = [templates.offer(msg["items"], store, sum(i["qty"] * i["unit_price"] for i in msg["items"]))]

    if msg["type"] == "offer":
        bad = item_problems(msg.get("items"), store, policy)
        if bad:
            record["item_flags"] = bad
            record["fallback"] = "floor offer"
            msg["items"] = floor_offer(basket or [], floors)
            if not basket or item_problems(msg["items"], store, policy):
                record["fallback"] = "walk away"
                msg, texts = {"type": "walk_away"}, [templates.WALK_AWAY]
            else:
                texts = [templates.offer(msg["items"], store, sum(i["qty"] * i["unit_price"] for i in msg["items"]))]

    view = claims.clone()
    if msg["type"] == "offer":
        view.add_items(msg["items"])
    ctx = view.as_dict()
    minimal = {"offer": templates.MINIMAL_OFFER, "accept": templates.MINIMAL_ACCEPT}.get(msg["type"], "")
    chosen = ""
    for i, text in enumerate([t for t in texts if t] + [minimal, ""]):
        flags = text_problems(text, ctx) if text else []
        if not flags:
            chosen = text
            if i:
                record["fallback"] = record["fallback"] or f"text #{i}"
            break
        record["text_flags"].append({"text": text, "flags": [f["kind"] for f in flags]})
    msg["text"] = chosen
    if msg["type"] == "offer":
        claims.add_items(msg["items"])
    msg.pop("round", None)
    return msg, record
