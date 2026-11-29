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
    """Round 10: the last message we send. With final_round_offer on (default):

    a. If there is no acceptable bid and the projected buyer limit is more than final_walk_gap below the basket
       floor, offer the reshaper's best affordable subset if it finds one (use_reshaper), else walk away.
    b. Otherwise the final offer is max(floor, projected limit x (1 - final_delta)), never below the buyer's last
       valid bid and never above our standing offer.
    c. If the buyer's last priced bid is valid (every line at or above floor) and at least that offer on its own
       lines, accept the bid instead.
    A buyer that neither accepts nor walks after a round 10 offer leaves a deadlock.
    With final_round_offer off: accept a valid last bid, otherwise walk away.
    """
    p = params or {}
    bid = state.last_bid
    bid_ok = bid is not None and not validator.bid_problems(bid, state.basket, store, floors)
    if not p.get("final_round_offer") or not state.basket:
        if bid_ok:
            return {"type": "accept"}, [templates.accept(validator.total(bid))]
        return {"type": "walk_away"}, [templates.WALK_AWAY]

    pricer = Pricer(state.basket, store, floors)
    limit = state.estimate.willingness(10) * pricer.L if state.estimate is not None else None
    bid_total = validator.total(bid) if bid_ok else 0
    delta = p.get("final_delta", 0.0)

    # a. the buyer clearly cannot reach our floor
    if not bid_ok and limit is not None and limit < pricer.F * (1 - p.get("final_walk_gap", 0.0)):
        if p.get("use_reshaper") and pricer.L > 0:
            from seller import reshaper
            share = limit / pricer.L
            lines = reshaper.best_subset(state.basket, store, floors, share)
            if lines:
                sub = Pricer(lines, store, floors)
                items = sub.offer_at(max(sub.F, share * sub.L * (1 - delta)))
                return {"type": "offer", "items": items}, [templates.best_price(items, store, validator.total(items))]
        return {"type": "walk_away"}, [templates.WALK_AWAY]

    # b. the final offer
    target = max(pricer.F, limit * (1 - delta)) if limit is not None else pricer.F
    target = max(target, bid_total)
    target = min(target, state.last_offer_total if state.last_offer_total is not None else pricer.L, pricer.L)
    c = pricer.c_for(target)

    # c. a valid bid at or above that offer (priced on the bid's own lines) is accepted
    if bid_ok and bid_total >= Pricer(bid_lines(bid), store, floors).total(c):
        return {"type": "accept"}, [templates.accept(bid_total)]
    items = pricer.items(c)
    return {"type": "offer", "items": items}, [templates.best_price(items, store, validator.total(items))]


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
