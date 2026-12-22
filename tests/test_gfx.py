"""Every redrawn picture fits its file and reads back as drawn."""
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class Gfx(unittest.TestCase):
    @unittest.skipUnless((ROOT / "work/files/0308.bin").exists(), "archive not unpacked (tools/archive.py unpack)")
    def test_redraws(self):
        r = subprocess.run([sys.executable, "-X", "utf8", str(ROOT / "tools/gfx.py"), "check"], capture_output=True,
                           text=True, encoding="utf-8")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)


if __name__ == "__main__":
    unittest.main()
