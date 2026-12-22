"""Every redrawn picture fits its file, reads back as drawn and keeps no stroke of the Japanese."""
import subprocess
import sys
import unittest
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.append(str(ROOT / "tools"))
import archive


@unittest.skipUnless(archive.DAT.exists(), "disc not unpacked (tools/build.py)")
class Gfx(unittest.TestCase):
    def test_redraws(self):
        r = subprocess.run([sys.executable, "-X", "utf8", str(ROOT / "tools/gfx.py"), "check"], capture_output=True,
                           text=True, encoding="utf-8")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_leftovers(self):
        """A dot that touches the box is Japanese the box missed; a frame line in the same colour is not."""
        import gfx
        old = np.zeros((40, 80), np.uint8)
        old[9, 30] = old[20:24, 61] = gfx.INK  # above the box, right of it
        old[27, :] = gfx.INK  # the frame
        cleared = np.zeros(old.shape, bool)
        cleared[10:27, 20:61] = True
        for opt in ({}, {"clear": "all"}):
            self.assertEqual(gfx.leftovers(old, old, (20, 10, 40, 16), opt, cleared),
                             [(30, 9), *((61, y) for y in range(20, 24))])

    def test_centred(self):
        """A centred label stands where the Japanese stood, to 2 px: the boxes on the screen are the original's."""
        import gfx
        import screens
        out, off = gfx.redraw(screens.files()), []
        moved = {"Use Item", "{Use Item}", "Done"}  # off the middle in the original, right in ours (seen on the screen)
        for where, i, (x, y, w, h), align, text, opt in gfx.rows():
            if align != "c" or not text or text in moved:
                continue
            ink = gfx.SHADOW if text.startswith("{") and text.endswith("}") else int(opt.get("ink", gfx.INK))
            old, new = (np.flatnonzero((px[y:y + h + 1, x:x + w + 1] == ink).any(0)) for px in out[i][:2])
            if not len(old) or not len(new) or abs(old[0] + old[-1] - new[0] - new[-1]) > 4:
                off.append(f"{where}: {text}")
        self.assertEqual(off, [])


if __name__ == "__main__":
    unittest.main()
