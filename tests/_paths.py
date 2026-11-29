"""Put the repo root and kit/ on sys.path so tests can import the kit and the seller."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
KIT = ROOT / "kit"
for p in (str(ROOT), str(KIT)):
    if p not in sys.path:
        sys.path.insert(0, p)
