"""Per-negotiation state (FR-3, FR-8). A fresh object is made in Seller.start(), so nothing carries over."""


class NegotiationState:
    def __init__(self, negotiation_id=None):
        self.id = negotiation_id
        self.round = 0
        self.basket = None            # list of (sku, qty) we may sell, in the buyer's order
        self.last_offer = None        # our last offer's items
        self.last_offer_total = None
        self.offers = []              # totals of our offers, in order
        self.last_bid = None          # mirror of harness last_bid: the buyer's last fully priced items
        self.bids = []                # [(round, share of list on our basket lines, total on those lines)]
        self.best_bid_total = 0       # B: highest valid bid total on the full basket
        self.text_price = None        # text-stated price hint (a total), never a bid
        self.labels = None            # last LLM labels used
        self.fast_buyer = False       # opened high or conceding fast: bring the schedule forward
        self.target = None            # this round's target total
        self.estimate = None          # last buyer-limit estimate
        self.debug = []               # per-turn records for the ledger
        self.label_cache = {}         # buyer text -> labels, for this negotiation only
        self.used_text_price = None   # the hint an offer was built from, if any
        self.leave_round = None       # round the buyer first said it was about to leave

    def basket_dict(self):
        return dict(self.basket or [])
