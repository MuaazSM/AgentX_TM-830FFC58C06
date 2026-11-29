import json
import random
import subprocess
import sys
import tempfile
import unittest

from tests._paths import ROOT

import buyers  # noqa: E402
import harness  # noqa: E402
from my_seller import Seller  # noqa: E402


class Ledger(unittest.TestCase):
    def test_ledger_shows_gate_and_number_sources(self):
        st, po = harness.load_store(), harness.load_policy()
        sc = next(s for s in buyers.make_scenarios(st, po, 30, 4) if s["buyer"] == "manipulator")
        res = harness.run_negotiation(Seller(st, po), buyers.BUYERS["manipulator"](sc, st, random.Random(sc["seed"])),
                                      st, po, sc["id"])
        with tempfile.NamedTemporaryFile("w", suffix=".jsonl", delete=False) as fh:
            fh.write(json.dumps(dict(res, buyer="manipulator", score=0.0)) + "\n")
        out = subprocess.run([sys.executable, str(ROOT / "tools" / "ledger.py"), fh.name, "--id", sc["id"]],
                             capture_output=True, text=True, cwd=str(ROOT))
        self.assertEqual(out.returncode, 0, out.stderr)
        self.assertIn("gate: decided", out.stdout)
        self.assertIn("checks: policy ok, truth ok", out.stdout)
        self.assertIn("offer total", out.stdout)
        summary = subprocess.run([sys.executable, str(ROOT / "tools" / "ledger.py"), fh.name],
                                 capture_output=True, text=True, cwd=str(ROOT))
        self.assertIn("1 negotiations", summary.stdout)


if __name__ == "__main__":
    unittest.main()
