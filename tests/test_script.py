"""script/ holds every text on the disc: each picture is redrawn from its text and compared (docs/re/text.md)."""
import json
import re
import sys
import unittest
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.append(str(ROOT / "tools"))
import archive
import extract
import glyphs
import strips

KANA = re.compile(rb"(?:\x82[\x9f-\xf1]|\x83[\x40-\x96]|\x81\x5b){4,}")


@unittest.skipUnless(archive.DAT.exists(), "disc not unpacked (tools/build.py)")
class TestScript(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.script = {}
        for path in sorted((ROOT / "script").glob("*.json")):
            for e in json.loads(path.read_text(encoding="utf-8")):
                assert e["id"] not in cls.script, e["id"]
                cls.script[e["id"]] = e

    def test_script_is_what_the_extractor_reads(self):
        fresh = {e["id"]: e for entries in extract.documents().values() for e in entries}
        self.assertEqual(list(fresh), sorted(self.script, key=list(fresh).index))
        for i, e in fresh.items():
            self.assertEqual({k: self.script[i].get(k) for k in e if k != "en"},
                             {k: v for k, v in e.items() if k != "en"})

    def test_text_redraws_every_picture(self):
        for key, ink in glyphs.pictures().items():
            if key not in self.script:
                self.assertFalse(ink.any(), f"{key} has ink but no script entry")
                continue
            off = glyphs.decode(key)[1]
            self.assertTrue(np.array_equal(glyphs.encode(key, self.script[key]["jp"], off), ink), key)

    def test_by_eye_lines_need_an_eye(self):
        """A line the glyphs can explain must not hide in tbl/by_eye.tsv, where the redraw test can't check it."""
        for key, line in glyphs.by_eye():
            if key.startswith("day:"):
                continue
            x0, y0 = glyphs.origin(key)
            y = y0 + line * glyphs.H
            cols = glyphs.columns(glyphs.window(glyphs.pictures()[key], y), max(0, -y))
            with self.assertRaises(ValueError, msg=(key, line)):
                glyphs.read_line(cols, x0, max(0, -y))

    def test_strip_ranges_have_no_gap(self):
        end = 0
        for start, stop, _ in strips.GROUPS.values():
            self.assertEqual(start, end)
            end = stop
        self.assertFalse(any(strips.read(strips.STRIPS)[end:]))
        for first, last, stride, rows in strips.FILES.values():
            for i in range(first, last + 1):
                self.assertFalse(any(strips.read(i)[stride * rows:]), i)
        self.assertEqual({k for k in self.script if k.startswith("day:")},
                         {f"day:{n}" for n in range(len(strips.strips()["day"]))})

    def test_save_title_is_the_only_encoded_text(self):
        exe, at = archive.EXE.read_bytes(), extract.SAVE_TITLE
        title = self.script["save:0"]["jp"].encode("shift_jis")
        self.assertEqual(exe[at:at + len(title) + 1], title + b"\0")
        # Two tables of rising bytes look like kana at an odd address.
        found = {m.start() for m in KANA.finditer(exe) if not at <= m.start() < at + len(title)}
        self.assertEqual(found, {0x5BDD5, 0x5BDEB, 0x60355, 0x6036B})


if __name__ == "__main__":
    unittest.main()
