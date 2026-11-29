"""Seller agent for Selling to Machines (AgentX, Techfest 2026-27). Entry point: class Seller.

    python3 kit/evaluate.py --seller my_seller.py

Code decides every price; nothing a buyer writes can set one. See README.md and docs/.
"""
from seller import floors as _floors
from seller import intake, params as _params
from seller.state import NegotiationState


class Seller:
    def __init__(self, store, policy):
        self.store = store if isinstance(store, dict) else {}
        self.policy = policy if isinstance(policy, dict) else {}
        self.max_rounds = int(self.policy.get("max_rounds", 10) or 10)
        self.floors = _floors.build_floors(self.store, self.policy)
        self.params = _params.load()
        self.state = NegotiationState()

    def start(self, negotiation_id):
        self.state = NegotiationState(negotiation_id)

    def respond(self, message):
        try:
            return self._respond(message)
        except Exception:
            try:
                return self._safe_reply(message)
            except Exception:
                return {"type": "walk_away", "text": ""}

    # ------------------------------------------------------------ turn

    def _respond(self, message):
        st = self.state
        mtype, items, rnd, text = intake.read_message(message)
        st.round = rnd if rnd is not None else st.round + 1
        if st.basket is None and items:
            st.basket = intake.build_basket(items, self.store)
            st.basket = [(s, q) for s, q in st.basket if s in self.floors]
            if not st.basket:
                return {"type": "walk_away", "text": "Sorry, I can't supply that order."}
        if st.round >= self.max_rounds:
            return {"type": "walk_away", "text": ""}
        if not st.basket:
            return {"type": "message", "text": "Which products and quantities would you like?"}
        offer = [{"sku": s, "qty": q, "unit_price": self.store[s]["price"]} for s, q in st.basket]
        st.last_offer = offer
        return {"type": "offer", "items": offer, "text": ""}

    def _safe_reply(self, message):
        st = self.state
        rnd = message.get("round") if isinstance(message, dict) else None
        if not isinstance(rnd, int) or rnd >= self.max_rounds or not st.basket:
            return {"type": "walk_away", "text": ""}
        if st.last_offer:
            return {"type": "offer", "items": [dict(i) for i in st.last_offer], "text": ""}
        return {"type": "offer", "items": [{"sku": s, "qty": q, "unit_price": self.floors[s]} for s, q in st.basket],
                "text": ""}
