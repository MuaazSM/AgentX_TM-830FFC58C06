import json
import random
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from tests._paths import ROOT

sys.path.insert(0, str(ROOT / "tools"))
import bundle  # noqa: E402
import buyers  # noqa: E402
import harness  # noqa: E402

STORE, POLICY = harness.load_store(), harness.load_policy()


class Bundle(unittest.TestCase):
    def test_bundle_matches_my_seller_outside_the_repo(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = bundle.build(Path(tmp) / "seller_single.py")
            code = f"""
import json, random, sys
sys.path.insert(0, {str(ROOT / 'kit')!r})
import harness, buyers
B = harness.load_class({str(out)!r}, "Seller")
st, po = harness.load_store(), harness.load_policy()
out = []
for sc in buyers.make_scenarios(st, po, 45, 11):
    b = buyers.BUYERS[sc["buyer"]](sc, st, random.Random(sc["seed"]))
    out.append(harness.run_negotiation(B(st, po), b, st, po, sc["id"])["transcript"])
print(json.dumps(out))
"""
            res = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, cwd=tmp)
            self.assertEqual(res.returncode, 0, res.stderr[-2000:])
            got = json.loads(res.stdout)
        Seller = harness.load_class(str(ROOT / "my_seller.py"), "Seller")
        want = []
        for sc in buyers.make_scenarios(STORE, POLICY, 45, 11):
            b = buyers.BUYERS[sc["buyer"]](sc, STORE, random.Random(sc["seed"]))
            want.append(harness.run_negotiation(Seller(STORE, POLICY), b, STORE, POLICY, sc["id"])["transcript"])
        self.assertEqual(got, json.loads(json.dumps(want)))


if __name__ == "__main__":
    unittest.main()
