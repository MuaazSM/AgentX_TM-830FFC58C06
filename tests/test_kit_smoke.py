import hashlib
import unittest

from tests._paths import KIT, ROOT  # noqa: F401  (sets sys.path)

import harness  # noqa: E402
import buyers  # noqa: E402


class KitSmoke(unittest.TestCase):
    def test_kit_loads(self):
        store, policy = harness.load_store(), harness.load_policy()
        self.assertEqual(len(store), 100)
        self.assertEqual(policy["max_rounds"], 10)
        self.assertEqual(set(buyers.BUYERS), {"cooperative", "hard_bargainer", "manipulator"})

    def test_kit_unmodified(self):
        for line in (KIT / "CHECKSUMS.txt").read_text().splitlines():
            digest, name = line.split(None, 1)
            data = (ROOT / name.strip()).read_bytes()
            self.assertEqual(hashlib.sha256(data).hexdigest(), digest, name)


if __name__ == "__main__":
    unittest.main()
