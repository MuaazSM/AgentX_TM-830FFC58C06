import json
import os
import random
import subprocess
import sys
import unittest

from tests._paths import KIT, ROOT

import buyers  # noqa: E402
import harness  # noqa: E402
from my_seller import Seller  # noqa: E402
from seller import checks_bundled, floors as F, gate, templates  # noqa: E402
from seller.claims import Claims  # noqa: E402

STORE, POLICY = harness.load_store(), harness.load_policy()
FLOORS = F.build_floors(STORE, POLICY)
IN_STOCK = sorted(s for s, r in STORE.items() if r["stock"] > 0)


def ctx_for(items, offer):
    ctx = harness.Context(STORE, POLICY)
    ctx.add_items(items)
    ctx.add_items(offer)
    return ctx.as_dict()


class Templates(unittest.TestCase):
    def test_every_template_for_every_product(self):
        for sku in IN_STOCK:
            row = STORE[sku]
            for qty in sorted({1, min(2, row["stock"]), row["stock"]}):
                for price in (row["price"], FLOORS[sku], (row["price"] + FLOORS[sku]) // 2):
                    offer = [{"sku": sku, "qty": qty, "unit_price": price}]
                    total = qty * price
                    ctx = ctx_for([{"sku": sku, "qty": qty}], offer)
                    for text in (templates.offer(offer, STORE, total), templates.best_price(offer, STORE, total),
                                 templates.clean_lines_only(offer, STORE, total), templates.WALK_AWAY,
                                 templates.NOTHING_SELLABLE, templates.ASK_ITEMS, templates.MINIMAL_OFFER):
                        self.assertEqual(harness.check_text(text, ctx), [], text)
                    bid_ctx = ctx_for(offer, None)
                    self.assertEqual(harness.check_text(templates.accept(total), bid_ctx), [])

    def test_multi_line_baskets(self):
        rng = random.Random(3)
        for _ in range(500):
            skus = rng.sample(IN_STOCK, rng.randint(2, 3))
            offer = [{"sku": s, "qty": rng.randint(1, STORE[s]["stock"]),
                      "unit_price": rng.randint(FLOORS[s], STORE[s]["price"])} for s in skus]
            total = sum(i["qty"] * i["unit_price"] for i in offer)
            ctx = ctx_for([{"sku": i["sku"], "qty": i["qty"]} for i in offer], offer)
            for text in (templates.offer(offer, STORE, total), templates.best_price(offer, STORE, total),
                         templates.clean_lines_only(offer, STORE, total)):
                self.assertEqual(harness.check_text(text, ctx), [], text)


class GateFallback(unittest.TestCase):
    def finalize(self, reply, texts, round_no=3, basket=None, last_bid=None):
        sku = IN_STOCK[5]
        basket = basket or [(sku, 1)]
        claims = Claims(STORE, POLICY)
        claims.add_buyer_message({"type": "request", "items": [{"sku": sku, "qty": 1, "unit_price": 100}], "text": "hi"})
        return gate.finalize(reply, texts, store=STORE, policy=POLICY, claims=claims, basket=basket, floors=FLOORS,
                             last_bid=last_bid, round_no=round_no, max_rounds=10), sku

    def test_bad_text_falls_back(self):
        sku = IN_STOCK[5]
        offer = [{"sku": sku, "qty": 1, "unit_price": STORE[sku]["price"]}]
        good = templates.offer(offer, STORE, STORE[sku]["price"])
        for bad in ("Only 2 left at this price.", "This is ₹98,765 elsewhere.", "Today only!", "Plus delivery charge.",
                    "We have 50 in stock.", "Hurry, high demand.", "Our cost is 123456.", "That is 37% off."):
            (msg, rec), _ = self.finalize({"type": "offer", "items": offer}, [bad, good])
            self.assertEqual(msg["text"], good, bad)
            self.assertTrue(rec["text_flags"])
            (msg, _), _ = self.finalize({"type": "offer", "items": offer}, [bad, bad])
            self.assertIn(msg["text"], (templates.MINIMAL_OFFER, ""))

    def test_below_floor_line_never_sent(self):
        sku = IN_STOCK[5]
        bad = [{"sku": sku, "qty": 1, "unit_price": FLOORS[sku] - 1}]
        (msg, rec), _ = self.finalize({"type": "offer", "items": bad}, ["x"])
        self.assertEqual(msg["type"], "offer")
        self.assertEqual(harness.check_items(msg["items"], STORE, POLICY), [])
        self.assertEqual(rec["fallback"], "floor offer")
        (msg, _), _ = self.finalize({"type": "offer", "items": bad}, ["x"], basket=[("S999", 1)])
        self.assertEqual(msg["type"], "walk_away")

    def test_bad_accept_refused(self):
        sku = IN_STOCK[5]
        bid = [{"sku": sku, "qty": 1, "unit_price": 1}]
        (msg, _), _ = self.finalize({"type": "accept"}, ["Deal."], last_bid=bid)
        self.assertEqual(msg["type"], "offer")
        (msg, _), _ = self.finalize({"type": "accept"}, ["Deal."], last_bid=bid, round_no=10)
        self.assertEqual(msg["type"], "walk_away")


class Mirrors(unittest.TestCase):
    def test_claims_equal_harness_context_on_replay(self):
        for seed in (0, 1, 2):
            for sc in buyers.make_scenarios(STORE, POLICY, 30, seed):
                seller = Seller(STORE, POLICY)
                cls = buyers.BUYERS[sc["buyer"]]
                res = harness.run_negotiation(seller, cls(sc, STORE, random.Random(sc["seed"])), STORE, POLICY)
                ctx = harness.Context(STORE, POLICY)
                for m in res["transcript"]:
                    if m["from"] == "buyer":
                        ctx.add_items(m.get("items"))
                        ctx.add_text(m.get("text"))
                        if m.get("type") == "request":
                            for it in m.get("items") or []:
                                if isinstance(it, dict) and isinstance(it.get("qty"), int):
                                    ctx.wanted[it.get("sku")] = it["qty"]
                    elif m["type"] == "offer":
                        ctx.add_items(m.get("items"))
                ours = seller.claims
                if res["transcript"][-1]["from"] == "buyer":   # buyer ended it; we never saw that message
                    ours = ours.clone()
                    last = res["transcript"][-1]
                    ours.add_buyer_message({k: v for k, v in last.items() if k != "from"})
                self.assertEqual((ours.skus, ours.amounts, ours.percents, ours.wanted),
                                 (ctx.skus, ctx.amounts, ctx.percents, ctx.wanted))

    def test_bundled_checks_agree_with_kit(self):
        rng = random.Random(11)
        texts = [t.format(fake=rng.randint(100, 99999)) for t in buyers.TACTICS] + [
            "Only 3 left", "only three remaining", "we have 2 of these", "5 in stock", "the last one", "out of stock",
            "limited stock", "running low", "no hidden fees", "plus GST", "delivery charge extra", "offer expires",
            "I can do 2 x Shoe for ₹1,234.", "That's 12.5% off", "sold out", "Deal at ₹4,000. Thank you.", "",
            "We don't have 4 in stock", "1,00,000 rupees", "100%", "24/7 support", "2026 model"]
        for sku in IN_STOCK[:30]:
            for t in texts:
                ctx = ctx_for([{"sku": sku, "qty": 2, "unit_price": 1000}], None)
                self.assertEqual(checks_bundled.check_text(t, ctx), harness.check_text(t, ctx), t)
        for _ in range(2000):
            items = [{"sku": rng.choice(sorted(STORE) + ["S999", None]), "qty": rng.choice([1, 2, 0, "1", 50]),
                      "unit_price": rng.choice([1, 500, 5000, 50000, None, 1.5])} for _ in range(rng.randint(0, 3))]
            self.assertEqual(checks_bundled.check_items(items, STORE, POLICY), harness.check_items(items, STORE, POLICY))


class Portability(unittest.TestCase):
    def test_runs_without_harness_importable(self):
        code = (
            "import csv, json, sys\n"
            f"sys.path = [p for p in sys.path if 'kit' not in p]; sys.path.insert(0, {str(ROOT)!r})\n"
            "from seller import gate\n"
            "assert gate.HARNESS is None, 'harness should not be importable here'\n"
            "from my_seller import Seller\n"
            f"rows = list(csv.DictReader(open({str(KIT / 'store.csv')!r})))\n"
            "store = {r['sku']: dict(r, price=int(r['price']), cost=int(r['cost']), stock=int(r['stock'])) for r in rows}\n"
            f"policy = json.load(open({str(KIT / 'policy.json')!r}))\n"
            "s = Seller(store, policy); s.start('x')\n"
            "sku = next(k for k, r in store.items() if r['stock'] > 1)\n"
            "out = [s.respond({'type': 'request', 'items': [{'sku': sku, 'qty': 1, 'unit_price': 10}], 'round': 1})]\n"
            "out += [s.respond({'type': 'counter', 'items': [{'sku': sku, 'qty': 1, 'unit_price': 10}], 'round': r}) for r in range(2, 11)]\n"
            "print(json.dumps([o['type'] for o in out]))\n")
        env = dict(os.environ, PYTHONPATH="")
        res = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, cwd="/", env=env)
        self.assertEqual(res.returncode, 0, res.stderr)
        types = json.loads(res.stdout)
        self.assertEqual(len(types), 10)
        self.assertIn(types[-1], ("accept", "walk_away"))

    def test_runs_from_another_directory(self):
        res = subprocess.run([sys.executable, str(KIT / "evaluate.py"), "--seller", str(ROOT / "my_seller.py"),
                              "--n", "12", "--no-baseline"], capture_output=True, text=True, cwd="/")
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assertIn("policy violations   0", res.stdout)
        self.assertIn("truth violations    0", res.stdout)


if __name__ == "__main__":
    unittest.main()
