"""tools/cover.py finds a text on a screen only when all of it is there."""
import sys
import unittest
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.append(str(ROOT / "tools"))
import cover
import insert


class TestWhole(unittest.TestCase):
    def setUp(self):
        self.ink = insert.picture("item", "Healing Herb", cover.SHAPE["item"])
        self.screen = np.zeros((240, 320, 3), int) + (0, 60, 130)
        area = self.screen[40:56, 24:144]
        shade = np.zeros_like(self.ink)
        shade[1:, 1:] = self.ink[:-1, :-1]
        area[shade] = 8
        area[self.ink] = 248

    def test_there(self):
        self.assertTrue(cover.whole(self.screen, self.ink, 24, 40))

    def test_elsewhere_or_covered(self):
        self.assertFalse(cover.whole(self.screen, self.ink, 25, 40))
        self.screen[40:56, 60:70] = 200  # an icon on top
        self.assertFalse(cover.whole(self.screen, self.ink, 24, 40))

    def test_empty_box(self):
        self.screen[:] = (0, 60, 130)
        self.assertFalse(cover.whole(self.screen, self.ink, 24, 40))

    def test_every_label_has_an_address(self):
        if not cover.archive.EXE.is_file():
            self.skipTest("no unpacked disc")
        ids = cover.addresses()
        self.assertEqual(len(set(ids.values())), len(ids))
        self.assertTrue({"menu:73","card:36", "file:1171", "day:0"} <= set(ids))


if __name__ == "__main__":
    unittest.main()
