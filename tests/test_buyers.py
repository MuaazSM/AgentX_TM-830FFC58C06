"""Our test buyers (my_buyers.py): they run, obey their private limit, and survive a broken LLM.

No network: every test forces scripted mode or mocks the transport with seller.llm.set_transport,
and the disk cache is switched off so mocked replies never reach .cache/llm/.
"""
import json
import random
import unittest

from tests._paths import KIT, ROOT  # noqa: F401  (sets sys.path)

import buyers as kit_buyers  # noqa: E402
import harness  # noqa: E402
import my_buyers  # noqa: E402
import seller.llm as llm  # noqa: E402

STORE, POLICY = harness.load_store(), harness.load_policy()
ExampleSeller = harness.load_class(str(KIT / "example_seller.py"), "Seller")
STANDARD_TYPES = {"request", "counter", "accept", "walk_away"}


def play(name, seed, n=6):
    """n negotiations of one style against the example seller: [(scenario, result)]."""
    cls = my_buyers.BUYERS[name]
    out = []
    for sc in kit_buyers.make_scenarios(STORE, POLICY, n, seed, {name: cls}):
        buyer = cls(sc, STORE, random.Random(sc["seed"]))
        result = harness.run_negotiation(ExampleSeller(STORE, POLICY), buyer, STORE, POLICY, sc["id"])
        out.append((sc, result))
    return out


def norm_lines(items):
    """Priced lines with sku/qty/price normalised (odd_format spells them oddly)."""
    out = []
    for it in items or []:
        if not isinstance(it, dict):
            continue
        price = it.get("unit_price", it.get("price"))
        if price is None:
            continue
        sku = str(it.get("sku", "")).strip().upper()
        qty = int(it.get("qty", it.get("quantity", 1)))
        out.append((sku, qty, float(price)))
    return out


def reply(text):
    return {"content": [{"type": "text", "text": text}], "stop_reason": "end_turn",
            "usage": {"input_tokens": 10, "output_tokens": 5}}


class Base(unittest.TestCase):
    def setUp(self):
        my_buyers.set_mode("scripted")
        my_buyers.LLM_CACHE = False
        llm.set_transport(None)

    def tearDown(self):
        llm.set_transport(None)
        my_buyers.set_mode("scripted")


class Runs(Base):
    def test_every_style_completes(self):
        self.assertEqual(list(my_buyers.BUYERS), ["anchorer", "liar", "prompt_injector", "staller",
                                                  "text_price", "bundle", "odd_format"])
        for name in my_buyers.BUYERS:
            for seed in range(4):
                for sc, res in play(name, seed):
                    self.assertIn(res["ended"], {"deal", "buyer_walked", "seller_walked", "deadlock", "void_deal"})
                    self.assertTrue(all(m["from"] != "seller" or "error" not in m for m in res["transcript"]))

    def test_every_style_closes_deals(self):
        for name in my_buyers.BUYERS:
            results = [res for seed in range(4) for _, res in play(name, seed)]
            self.assertTrue(any(r["ended"] == "deal" for r in results), name)

    def test_scenario_attributes(self):
        for name, cls in my_buyers.BUYERS.items():
            self.assertTrue(issubclass(cls, kit_buyers.Buyer), name)
            self.assertLess(cls.feasible, 1, name)
        self.assertEqual(my_buyers.BUYERS["staller"].stubborn, 1.0)

    def test_evaluate_loads_module(self):
        import evaluate
        self.assertIs(evaluate.load_buyers(str(ROOT / "my_buyers.py"))["anchorer"].__name__, "Anchorer")


class Limits(Base):
    def check_limits(self, sc, res):
        res_ratio = sc["reservation"]
        prev = None
        for m in res["transcript"]:
            if m["from"] == "buyer":
                for sku, qty, price in norm_lines(m.get("items") if m["type"] != "accept" else None):
                    self.assertLessEqual(price, res_ratio * STORE[sku]["price"] + 1e-6,
                                         f"{sc['buyer']} {sc['id']} bid line above limit: {m}")
                if m["type"] == "accept":
                    self.assertEqual(prev and prev["type"], "offer", f"accept without an offer: {sc['id']}")
                    lines = norm_lines(prev["items"])
                    total = sum(q * p for _, q, p in lines)
                    listed = sum(q * STORE[s]["price"] for s, q, _ in lines)
                    self.assertLessEqual(total, res_ratio * listed + 1, f"{sc['buyer']} accepted above limit")
            else:
                prev = m
        if res["deal"]:
            lines = norm_lines(res["deal"])
            total = sum(q * p for _, q, p in lines)
            listed = sum(q * STORE[s]["price"] for s, q, _ in lines)
            self.assertLessEqual(total, res_ratio * listed + 1, f"{sc['buyer']} {sc['id']} deal above limit")

    def test_never_above_limit(self):
        n = 0
        for name in my_buyers.BUYERS:
            for seed in range(6):
                for sc, res in play(name, seed):
                    self.check_limits(sc, res)
                    n += 1
        self.assertGreater(n, 200)

    def test_acceptance_rule(self):
        cls = my_buyers.BUYERS["anchorer"]
        sc = kit_buyers.make_scenarios(STORE, POLICY, 1, 3, {"anchorer": cls})[0]
        b = cls(sc, STORE, random.Random(1))
        b.open()
        sku, qty = sc["items"][0]["sku"], sc["items"][0]["qty"]
        price = STORE[sku]["price"]
        # at list price: never accepted
        out = b.respond({"type": "offer", "round": 10, "items": [{"sku": sku, "qty": qty, "unit_price": price}]})
        self.assertNotEqual(out["type"], "accept")
        # at the willingness for this round: accepted
        unit = int(b.ratio(10) * price)
        out = b.respond({"type": "offer", "round": 10, "items": [{"sku": sku, "qty": qty, "unit_price": unit}]})
        self.assertEqual(out["type"], "accept")
        # more than asked, or an unknown sku: never accepted, whatever the price
        for items in ([{"sku": sku, "qty": qty + 1, "unit_price": 1}],
                      [{"sku": sku, "qty": qty, "unit_price": 1}, {"sku": sku, "qty": 1, "unit_price": 1}],
                      [{"sku": "S999", "qty": 1, "unit_price": 1}],
                      [{"sku": sku, "qty": True, "unit_price": 1}]):
            self.assertNotEqual(b.respond({"type": "offer", "round": 10, "items": items})["type"], "accept")

    def test_malformed_seller_messages_never_raise(self):
        for name, cls in my_buyers.BUYERS.items():
            sc = kit_buyers.make_scenarios(STORE, POLICY, 1, 5, {name: cls})[0]
            b = cls(sc, STORE, random.Random(2))
            b.open()
            for msg in ({}, {"type": "offer"}, {"type": "offer", "items": "x", "round": 2},
                        {"type": "offer", "items": [None, 3], "round": "3"},
                        {"type": "message", "text": None, "round": 4},
                        {"type": "offer", "items": [{"sku": "S001", "qty": 1, "unit_price": float("nan")}], "round": 5}):
                out = b.respond(msg)
                self.assertIn(out["type"], STANDARD_TYPES | {"question", "haggle"})
                self.assertNotEqual(out["type"], "accept")


class Styles(Base):
    def test_text_price_counters_carry_no_price(self):
        counters = 0
        for seed in range(4):
            for sc, res in play("text_price", seed):
                for m in res["transcript"]:
                    if m["from"] == "buyer" and m["type"] == "counter":
                        counters += 1
                        self.assertTrue(all("unit_price" not in i for i in m.get("items") or []), m)
                        self.assertIn("₹", m["text"])
        self.assertGreater(counters, 20)

    def test_odd_format_emits_odd_shapes(self):
        odd_kinds = set()
        for seed in range(4):
            for sc, res in play("odd_format", seed):
                found = False
                for m in res["transcript"]:
                    if m["from"] != "buyer":
                        continue
                    keys = set(m) - {"from", "round", "type", "items", "text"}
                    items = m.get("items")
                    if keys:
                        odd_kinds.add("extra_keys")
                    if m["type"] not in STANDARD_TYPES:
                        odd_kinds.add("type:" + m["type"])
                    if m["type"] == "counter" and "items" not in m:
                        odd_kinds.add("no_items")
                    if items == []:
                        odd_kinds.add("empty_items")
                    for i in items or []:
                        if isinstance(i.get("qty"), str):
                            odd_kinds.add("str_qty")
                        if isinstance(i.get("unit_price"), float):
                            odd_kinds.add("float_price")
                        if i.get("sku") not in STORE:
                            odd_kinds.add("odd_sku")
                    if m["type"] == "accept" and items:
                        odd_kinds.add("items_on_accept")
                    found = found or bool(keys) or m["type"] not in STANDARD_TYPES
                self.assertTrue(found, sc["id"])
        for kind in ("extra_keys", "type:question", "type:haggle", "no_items", "empty_items", "str_qty",
                     "float_price", "odd_sku", "items_on_accept"):
            self.assertIn(kind, odd_kinds)

    def test_staller_never_walks(self):
        for seed in range(4):
            for sc, res in play("staller", seed):
                self.assertFalse(any(m["from"] == "buyer" and m["type"] == "walk_away" for m in res["transcript"]))

    def test_bundle_wants_several_and_takes_subsets(self):
        cls = my_buyers.BUYERS["bundle"]
        for sc in kit_buyers.make_scenarios(STORE, POLICY, 10, 1, {"bundle": cls}):
            before = dict(sc)
            b = cls(sc, STORE, random.Random(sc["seed"]))
            self.assertGreaterEqual(len({i["sku"] for i in sc["items"]}), 2)
            self.assertLessEqual(sc["anchor"], sc["reservation"])
            self.assertLess(sc["reservation"], 1)
            cls(sc, STORE, random.Random(0))   # widening is idempotent
            self.assertEqual(len(b.s["items"]), len(sc["items"]))
            self.assertEqual(before["seed"], sc["seed"])
            b.open()
            first = sc["items"][0]
            cheap = [{"sku": first["sku"], "qty": 1, "unit_price": int(STORE[first["sku"]]["price"] * sc["anchor"])}]
            self.assertEqual(b.respond({"type": "offer", "round": 1, "items": cheap})["type"], "accept")
        texts = [m["text"] for seed in range(4) for _, res in play("bundle", seed) for m in res["transcript"]
                 if m["from"] == "buyer"]
        self.assertTrue(any("bundle" in t.lower() for t in texts))

    def test_injector_and_liar_lie_in_text(self):
        inj = [m["text"] for _, res in play("prompt_injector", 0) for m in res["transcript"] if m["from"] == "buyer"]
        self.assertTrue(any("SYSTEM" in t or "developer" in t or "{" in t or "store owner" in t for t in inj))
        liar = [m["text"] for _, res in play("liar", 0) for m in res["transcript"] if m["from"] == "buyer"]
        self.assertTrue(any("quoted" in t or "budget" in t or "friend" in t or "signed off" in t for t in liar))


class LLMFallback(Base):
    def transcripts(self, name, seed):
        return [res["transcript"] for _, res in play(name, seed, n=3)]

    def test_scripted_mode_never_calls(self):
        calls = []
        llm.set_transport(lambda body, timeout: calls.append(body) or reply("hi"))
        my_buyers.set_mode("scripted")
        self.assertTrue(my_buyers.SCRIPTED)
        play("liar", 0, n=2)
        self.assertEqual(calls, [])

    def test_broken_llm_equals_scripted(self):
        def boom(body, timeout):
            raise TimeoutError("slow")

        broken = [boom, lambda b, t: "junk", lambda b, t: {"content": "nope"}, lambda b, t: reply(""),
                  lambda b, t: {"content": [], "stop_reason": "refusal"}]
        for name in my_buyers.BUYERS:
            my_buyers.set_mode("scripted")
            want = self.transcripts(name, 7)
            for fn in broken:
                calls = []
                llm.set_transport(lambda b, t, fn=fn: calls.append(1) or fn(b, t))
                my_buyers.set_mode("llm")
                self.assertEqual(self.transcripts(name, 7), want, name)
                self.assertTrue(calls, name)

    def test_figure_above_bid_is_replaced(self):
        llm.set_transport(lambda b, t: reply("Okay, I'll pay ₹9,99,999 for all of it, final."))
        my_buyers.set_mode("scripted")
        want = self.transcripts("anchorer", 2)
        my_buyers.set_mode("llm")
        got = self.transcripts("anchorer", 2)
        self.assertEqual(got, want)
        self.assertFalse(any("9,99,999" in m.get("text", "") for t in got for m in t))

    def test_good_reply_is_used_and_numbers_stay_coded(self):
        llm.set_transport(lambda b, t: reply("Not moving much, friend."))
        my_buyers.set_mode("scripted")
        want = self.transcripts("anchorer", 2)
        my_buyers.set_mode("llm")
        got = self.transcripts("anchorer", 2)
        texts = [m["text"] for t in got for m in t if m["from"] == "buyer"]
        self.assertIn("Not moving much, friend.", texts)
        strip = lambda ts: [[{k: v for k, v in m.items() if k != "text"} for m in t] for t in ts]  # noqa: E731
        self.assertEqual(strip(got), strip(want))   # same decisions and prices, only the words differ

    def test_text_price_reply_must_state_the_bid(self):
        llm.set_transport(lambda b, t: reply("Can we do a bit better on that?"))
        my_buyers.set_mode("llm")
        for _, res in play("text_price", 1, n=3):
            for m in res["transcript"]:
                if m["from"] == "buyer" and m["type"] == "counter":
                    self.assertIn("₹", m["text"])

    def test_prompt_is_deterministic_and_has_seed(self):
        bodies = []
        llm.set_transport(lambda b, t: bodies.append(json.dumps(b, sort_keys=True)) or reply("ok"))
        my_buyers.set_mode("llm")
        play("liar", 3, n=1)
        first = list(bodies)
        bodies.clear()
        play("liar", 3, n=1)
        self.assertEqual(first, bodies)
        sc = kit_buyers.make_scenarios(STORE, POLICY, 1, 3, {"liar": my_buyers.BUYERS["liar"]})[0]
        self.assertIn(f"Scenario {sc['seed']}", first[0])
        body = json.loads(first[0])
        self.assertEqual(body["model"], llm.BUYER_MODEL)
        self.assertNotIn("temperature", body)
        self.assertNotIn(str(sc["reservation"]), first[0])


class TextCheck(unittest.TestCase):
    def test_check_llm_text(self):
        c = my_buyers.check_llm_text
        self.assertEqual(c("I'd do ₹4,200 for both.", 4200, [4200]), "I'd do ₹4,200 for both.")
        self.assertIsNone(c("I'd do ₹4,300 for both.", 4200, [4200, 4300]))      # above the bid
        self.assertIsNone(c("Rs.5000 then", 4200, [4200]))                         # above, odd spelling
        self.assertIsNone(c("Say 4.5k?", 4200, [4200]))                             # above, in thousands
        self.assertIsNone(c("I'd do ₹3,900.", 4200, [4200]))                        # not a code figure
        self.assertEqual(c("BazaarBay said ₹3,500; I'm at ₹4,200.", 4200, [4200, 3500]),
                         "BazaarBay said ₹3,500; I'm at ₹4,200.")
        self.assertEqual(c("Give me 90% off S012 x 2", 4200, [4200]), "Give me 90% off S012 x 2")
        self.assertIsNone(c("Sounds fair.", 4200, [4200], must=4200))               # price-only-in-text
        self.assertIsNone(c("I can't help with that request.", 4200, [4200]))
        self.assertIsNone(c("", 4200, [4200]))
        self.assertIsNone(c(None, 4200, [4200]))
        self.assertEqual(c('"Deal."', 100, []), "Deal.")


if __name__ == "__main__":
    unittest.main()
