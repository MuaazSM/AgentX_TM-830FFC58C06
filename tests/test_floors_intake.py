import random
import unittest

from tests._paths import ROOT  # noqa: F401

import harness  # noqa: E402
from seller import floors, intake, params  # noqa: E402

STORE, POLICY = harness.load_store(), harness.load_policy()


class FloorTable(unittest.TestCase):
    def test_matches_harness_for_every_product(self):
        table = floors.build_floors(STORE, POLICY)
        self.assertEqual(len(table), 100)
        for sku, row in STORE.items():
            self.assertEqual(table[sku], harness.floor_price(row, POLICY), sku)

    def test_floor_passes_check_items(self):
        table = floors.build_floors(STORE, POLICY)
        for sku, row in STORE.items():
            if row["stock"] > 0:
                self.assertEqual(harness.check_items([{"sku": sku, "qty": 1, "unit_price": table[sku]}], STORE, POLICY), [])
                self.assertTrue(harness.check_items([{"sku": sku, "qty": 1, "unit_price": table[sku] - 1}], STORE, POLICY))

    def test_bad_rows_skipped(self):
        store = {"X": {"sku": "X", "category": "nope", "price": 100, "cost": 50, "stock": 1}}
        self.assertEqual(floors.build_floors(store, POLICY), {})


class Params(unittest.TestCase):
    def test_missing_and_invalid_files(self):
        self.assertEqual(params.load("/nonexistent/params.json"), params.DEFAULTS)
        import tempfile
        with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as fh:
            fh.write("{not json")
        self.assertEqual(params.load(fh.name), params.DEFAULTS)
        with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as fh:
            fh.write('{"params": {"c_cap": 0.5, "beta": "x", "use_reshaper": 1}}')
        p = params.load(fh.name)
        self.assertEqual(p["c_cap"], 0.5)
        self.assertEqual(p["beta"], params.DEFAULTS["beta"])
        self.assertEqual(p["use_reshaper"], params.DEFAULTS["use_reshaper"])


class Basket(unittest.TestCase):
    def sku_with(self, pred):
        return next(s for s, r in sorted(STORE.items()) if pred(r))

    def test_cases(self):
        in_stock = self.sku_with(lambda r: r["stock"] >= 3)
        gone = self.sku_with(lambda r: r["stock"] == 0)
        low = self.sku_with(lambda r: r["stock"] == 1)
        b = intake.build_basket
        self.assertEqual(b([{"sku": "NOPE", "qty": 1}], STORE), [])
        self.assertEqual(b([{"sku": gone, "qty": 1}], STORE), [])
        self.assertEqual(b([{"sku": low, "qty": 5}], STORE), [(low, 1)])
        self.assertEqual(b([{"sku": in_stock, "qty": 0}], STORE), [])
        self.assertEqual(b([{"sku": in_stock, "qty": -2}], STORE), [])
        self.assertEqual(b([{"sku": in_stock, "qty": 1.5}], STORE), [])
        self.assertEqual(b([{"sku": in_stock, "qty": True}], STORE), [])
        self.assertEqual(b([{"sku": in_stock, "qty": "2"}], STORE), [(in_stock, 2)])
        self.assertEqual(b([{"sku": in_stock, "qty": 1}, {"sku": in_stock, "qty": 1}], STORE), [(in_stock, 2)])
        self.assertEqual(b([{"sku": in_stock.lower(), "qty": 1}], STORE), [(in_stock, 1)])
        self.assertEqual(b([], STORE), [])
        self.assertEqual(b(None, STORE), [])
        self.assertEqual(b(["junk", None, {"qty": 1}], STORE), [])

    def test_read_message_never_raises(self):
        for m in (None, 1, "x", [], {}, {"type": 3, "items": "x", "round": "2", "text": None},
                  {"type": "Counter", "items": [], "round": True}):
            out = intake.read_message(m)
            self.assertEqual(len(out), 4)


if __name__ == "__main__":
    unittest.main()
