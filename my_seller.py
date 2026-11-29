"""Seller agent for Selling to Machines (AgentX, Techfest 2026-27). Entry point: class Seller.

    python3 kit/evaluate.py --seller my_seller.py

Code decides every price; nothing a buyer writes can set one. Every reply passes the output gate.
See README.md and docs/.
"""
from seller import floors as _floors
from seller import closing, estimator, gate, intake, llm, params as _params, phrasing, reshaper, signals, \
    strategy, templates, validator
from seller.claims import Claims
from seller.state import NegotiationState


class Seller:
    def __init__(self, store, policy):
        self.store = store if isinstance(store, dict) else {}
        self.policy = policy if isinstance(policy, dict) else {}
        try:
            self.max_rounds = int(self.policy.get("max_rounds", 10) or 10)
        except (TypeError, ValueError):
            self.max_rounds = 10
        self.floors = _floors.build_floors(self.store, self.policy)
        self.params = _params.load()
        self.llm_mode = llm.seller_mode()          # off (default) | labels | labels+phrasing
        self.llm_model = llm.seller_model()
        self.start(None)

    def start(self, negotiation_id):
        self.state = NegotiationState(negotiation_id)
        self.claims = Claims(self.store, self.policy)

    def respond(self, message):
        try:
            self.claims.add_buyer_message(message)
        except Exception:
            pass
        try:
            reply, texts = self._decide(message)
        except Exception:
            reply, texts = self._safe_decision(message)
        if self.llm_mode == "labels+phrasing" and texts and texts[0]:
            try:
                better = phrasing.rephrase(texts[0], model=self.llm_model)
                if better:
                    texts = [better] + list(texts)
            except Exception:
                pass
        try:
            msg, record = gate.finalize(reply, texts, store=self.store, policy=self.policy, claims=self.claims,
                                        basket=self.state.basket, floors=self.floors, last_bid=self.state.last_bid,
                                        round_no=self.state.round, max_rounds=self.max_rounds)
        except Exception:
            return self._last_resort()
        if msg["type"] == "offer":
            self.state.last_offer = [dict(i) for i in msg["items"]]
            self.state.last_offer_total = validator.total(msg["items"])
            self.state.offers.append(self.state.last_offer_total)
        st = self.state
        st.debug.append(dict(record, round=st.round, sent=msg["type"], target=st.target,
                             target_rules=getattr(st, "target_rules", None), labels=st.labels,
                             text_price=st.used_text_price, text=msg.get("text")))
        return msg

    # ------------------------------------------------------------ decision

    def _decide(self, message):
        st = self.state
        mtype, items, rnd, text = intake.read_message(message)
        st.round = rnd if rnd is not None else st.round + 1
        if st.basket is None and items:
            st.basket = [(s, q) for s, q in intake.build_basket(items, self.store) if s in self.floors]
            if not st.basket:
                return {"type": "walk_away"}, [templates.NOTHING_SELLABLE]
        self._track_bid(message)
        if st.round >= self.max_rounds:
            if self.params.get("final_round_offer") and st.basket and st.bids:
                self._projected(strategy.Pricer(st.basket, self.store, self.floors))
            return closing.final_round(st, self.store, self.floors, self.params)
        if not st.basket:
            return {"type": "message"}, [templates.ASK_ITEMS]
        pricer = strategy.Pricer(st.basket, self.store, self.floors)
        self._classify(pricer)
        if self.params["use_leave_signal"] and not st.fast_buyer and signals.leave_signal(text):
            st.fast_buyer = True      # bring the remaining concessions forward
            st.leave_round = st.round
        projected = self._projected(pricer)
        labels = self._labels(text)
        st.labels = labels
        shift = signals.label_shift(labels, st, self.params["k"])
        st.target_rules = strategy.target(st.round, st, pricer, self.params, projected=projected)
        st.target = strategy.target(st.round, st, pricer, self.params, projected=projected, label_shift=shift) \
            if shift else st.target_rules
        if shift:
            # the rule is about the offer, not only the target: whole-rupee rounding must not take the labelled
            # offer more than k% below the offer the rules alone would make in this same state
            rules_total = pricer.total(pricer.c_for(st.target_rules))
            least = (1 - self.params["k"] / 100.0) * rules_total
            if pricer.total(pricer.c_for(st.target)) < least:
                st.target = pricer.total(pricer.c_at_least(least))
        reshaped = self._reshape(pricer)
        if reshaped is not None:
            return reshaped
        hint = None
        st.used_text_price = None
        if self.params["use_text_hint"] and not validator.is_priced_bid(message) and \
                not (labels and labels.get("manipulation")):
            hint = signals.stated_total(labels, text, pricer.L)
            st.text_price = hint if hint is not None else st.text_price
        return closing.decide(st, self.store, self.floors, st.target, text_price=hint, params=self.params)

    def _labels(self, text):
        """LLM labels for this buyer text (cached per negotiation), or None when the LLM is off or fails."""
        if self.llm_mode == "off" or not text:
            return None
        st = self.state
        if text not in st.label_cache:
            try:
                st.label_cache[text] = signals.read_labels(text, model=self.llm_model)
            except Exception:
                st.label_cache[text] = None
        return st.label_cache[text]

    def _reshape(self, pricer):
        """Late in the negotiation, offer the most profitable sub-basket the buyer can afford when the full
        basket's floor is above its projected willingness (FR-10). None to keep the full basket."""
        st, p = self.state, self.params
        if not p.get("use_reshaper") or st.estimate is None or st.round < p["reshape_round"]:
            return None
        share = st.estimate.willingness(st.round)
        lines = reshaper.best_subset(st.basket, self.store, self.floors, share)
        if not lines:
            return None
        sub = strategy.Pricer(lines, self.store, self.floors)
        items = sub.offer_at(max(sub.F, share * sub.L * (1 - p["delta"])))
        total = validator.total(items)
        if st.last_offer_total is not None and total > st.last_offer_total:
            return None
        bid = st.last_bid
        if bid is not None and not validator.bid_problems(bid, st.basket, self.store, self.floors) and \
                validator.total(bid) >= total:
            return {"type": "accept"}, [templates.accept(validator.total(bid))]
        text = templates.best_price(items, self.store, total) if st.round >= 8 else templates.offer(items, self.store, total)
        return {"type": "offer", "items": items}, [text]

    def _projected(self, pricer):
        """The buyer's projected willingness for an offer this round, as a basket total, or None."""
        st, p = self.state, self.params
        if not p.get("use_estimator") or not st.bids:
            return None
        est = estimator.estimate([(m, s) for m, s, _ in st.bids], fallback_mult=p["fallback_mult"],
                                 max_rmse=p["max_rmse"], tie=p["fit_tie"], at_round=p["R_final"])
        st.estimate = est
        return est.willingness(st.round) * pricer.L

    def _classify(self, pricer):
        """A buyer whose opening bid on our lines is already at or near our floor may close (or leave) early."""
        st = self.state
        if st.fast_buyer or not st.bids or pricer.L <= 0:
            return
        floor_share = pricer.F / pricer.L
        first = st.bids[0][1]
        step = max((b[1] - a[1] for a, b in zip(st.bids, st.bids[1:])), default=0.0)
        if first >= floor_share - self.params.get("fast_open_gap", 0.0) or \
                step >= self.params.get("fast_step", 0.25) * (1 - floor_share):
            st.fast_buyer = True

    def _track_bid(self, message):
        """Mirror the harness's last fully priced bid and record the bid on our lines as a share of list."""
        st = self.state
        if not validator.is_priced_bid(message):
            return
        st.last_bid = message["items"]
        lines = validator.clean_lines(st.last_bid, st.basket, self.store)
        share = validator.bid_share(lines, self.store)
        if share is not None:
            st.bids.append((st.round, share, sum(q * p for _, q, p in lines)))
        if not validator.bid_problems(st.last_bid, st.basket, self.store, self.floors) and \
                len(st.last_bid) == len(st.basket) and all(i["qty"] == dict(st.basket)[i["sku"]] for i in st.last_bid):
            st.best_bid_total = max(st.best_bid_total, validator.total(st.last_bid))

    # ------------------------------------------------------------ guards

    def _safe_decision(self, message):
        """Used when the decision raised: repeat the standing offer, or accept-or-walk in the last round."""
        st = self.state
        rnd = message.get("round") if isinstance(message, dict) else None
        rnd = rnd if isinstance(rnd, int) else st.round
        if rnd >= self.max_rounds or not st.basket:
            if st.basket and st.last_bid is not None and \
                    not validator.bid_problems(st.last_bid, st.basket, self.store, self.floors):
                return {"type": "accept"}, [templates.MINIMAL_ACCEPT]
            return {"type": "walk_away"}, [templates.WALK_AWAY]
        items = st.last_offer or gate.floor_offer(st.basket, self.floors)
        return {"type": "offer", "items": [dict(i) for i in items]}, [templates.MINIMAL_OFFER]

    def _last_resort(self):
        st = self.state
        if st.last_offer and st.round < self.max_rounds:
            return {"type": "offer", "items": [dict(i) for i in st.last_offer], "text": ""}
        return {"type": "walk_away", "text": ""}
