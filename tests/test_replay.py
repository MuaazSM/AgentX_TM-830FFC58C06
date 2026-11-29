import subprocess
import sys
import unittest

from tests._paths import ROOT


class ReplaySelftest(unittest.TestCase):
    def test_build_replay_selftest(self):
        res = subprocess.run([sys.executable, str(ROOT / "tools" / "build_replay.py"), "--selftest"],
                             capture_output=True, text=True, cwd=str(ROOT))
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
        self.assertIn("selftest ok", res.stdout)


if __name__ == "__main__":
    unittest.main()
