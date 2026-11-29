"""Closing rule (FR-12) and the per-turn decision (PRD Figure 4). Code only.

    round 10:  accept the last priced bid if the whole bid is valid (every line at or above floor),
               otherwise walk away. Never an offer in round 10: a counter after it would be a deadlock.
    earlier:   accept a valid bid at or above this round's target (which is also what we would offer);
               otherwise offer at the target, with best-price wording in rounds 8 and 9.
"""
from seller import templates, validator
from seller.strategy import Pricer


def bid_lines(bid):
    return [(i["sku"], i["qty"]) for i in bid]


def final_round(state, store, floors, params=None):
    """Round 10. Default (the project rule): accept a valid last bid, otherwise walk away.

    With params["final_round_offer"] switched on (off by default, for measurement only) the seller instead
    makes one last offer at its projected willingness when that beats the bid and clears the floor; a
    buyer that counters it leaves a deadlock.
    """
    bid_ok = state.last_bid is not None and not validator.bid_problems(state.last_bid, state.basket, store, floors)
    if params and params.get("final_round_offer") and state.basket and state.estimate is not None:
        pricer = Pricer(state.basket, store, floors)
        w = state.estimate.willingness(10) * pricer.L * (1 - params.get("final_delta", 0.0))
        bid_total = validator.total(state.last_bid) if bid_ok else 0
        if w >= pricer.F and w > bid_total * (1 + params.get("final_gain", 0.02)):
            items = pricer.offer_at(min(w, state.last_offer_total or pricer.L))
            return {"type": "offer", "items": items}, [templates.best_price(items, store, validator.total(items))]
    if bid_ok:
        return {"type": "accept"}, [templates.accept(validator.total(state.last_bid))]
    return {"type": "walk_away"}, [templates.WALK_AWAY]


def decide(state, store, floors, target_total, text_price=None, params=None):
    """(reply, candidate texts) for rounds 1-9, given this round's target total for the full basket."""
    pricer = Pricer(state.basket, store, floors)
    c = pricer.c_for(target_total)
    bid = state.last_bid
    bid_ok = bid is not None and not validator.bid_problems(bid, state.basket, store, floors)
    if bid_ok:
        need = Pricer(bid_lines(bid), store, floors).total(c)
        if validator.total(bid) >= need:
            return {"type": "accept"}, [templates.accept(validator.total(bid))]

    items = pricer.items(c)
    if text_price is not None:
        # PRD 6.5: a price stated only in text is a hint, never a bid. Offer exactly that total when it is at
        # or above this round's target (or, in rounds 8 and 9, at or above the floor), never above our
        # standing offer and never below a valid bid already made.
        cap = state.last_offer_total if state.last_offer_total is not None else pricer.L
        usable = text_price >= target_total or (state.round in (8, 9) and text_price >= pricer.F)
        if usable and pricer.F <= text_price <= cap:
            candidate = pricer.offer_at(text_price)
            if validator.total(candidate) >= max(pricer.F, state.best_bid_total):
                items = candidate
                state.used_text_price = text_price
    total = validator.total(items)
    if state.round >= 8:
        text = templates.best_price(items, store, total)
    elif bid is not None and validator.has_bad_line(bid, state.basket, store):
        text = templates.clean_lines_only(items, store, total)
    else:
        text = templates.offer(items, store, total)
    return {"type": "offer", "items": items}, [text]
