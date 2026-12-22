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
import insert
import messages
import strips

KANA = re.compile(rb"(?:\x82[\x9f-\xf1]|\x83[\x40-\x96]|\x81\x5b){4,}")


class Overlay:
    """A file whose writes are kept aside, by offset."""

    def __init__(self, f):
        self.f, self.written, self.seek, self.read = f, {}, f.seek, f.read

    def write(self, data):
        self.written[self.f.tell()] = data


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

    def test_english_fits_its_boxes(self):
        self.assertEqual(insert.problems(), [])

    def test_marker_build_draws_every_text_and_nothing_else(self):
        """Patches copies in memory. Every write must be a text picture, its times, the title or its three offsets."""
        entries = insert.script()
        texts = insert.marker(entries)
        self.assertEqual(set(texts), set(entries))
        exe, before = bytearray(archive.EXE.read_bytes()), archive.EXE.read_bytes()
        with open(archive.DAT, "rb") as f:
            disc = Overlay(f)
            writes = insert.patch(disc, exe, texts)
        spans = sorted((at, at + size) for file, at, size in writes if file == "dat")
        self.assertTrue(all(a[1] <= b[0] for a, b in zip(spans, spans[1:])), "two texts share bytes")
        self.assertEqual(sum(file == "dat" for file, _, _ in writes), len(entries) - 1)
        changed = {i for i, (a, b) in enumerate(zip(before, exe)) if a != b}
        title = range(extract.SAVE_TITLE, extract.SAVE_TITLE + insert.SAVE_SPACE)
        self.assertEqual({i for i in changed if i not in title}, {at - archive.LOAD for at, *_ in insert.SAVE_DIGITS})
        self.assertEqual(len(exe), len(before))
        for i, sector, _ in messages.messages():
            if str(i) not in texts:
                continue
            new = disc.written[sector * 2048]
            ink = insert.picture("dialogue", texts[str(i)], (48, 196))
            self.assertTrue(np.array_equal(messages.lines(new) == insert.INK, ink), i)
            self.assertLessEqual(len(new), messages.TEXT + 0xD0)

    def test_save_title_digits_land_on_their_places(self):
        title, moves = insert.save_title("Farland Saga Save # Stage @@")
        self.assertEqual(title.decode("shift_jis").rstrip("\0"), "Ｆａｒｌａｎｄ\u3000Ｓａｇａ\u3000Ｓａｖｅ\u3000０\u3000Ｓｔａｇｅ\u3000００")
        # 0x48004 + 2 * character + 1, the low byte of a full-width digit
        self.assertEqual([new for _, _, new in moves], [5 + 2 * 18, 5 + 2 * 26, 5 + 2 * 27])
        for bad in ("Farland Saga", "Farland Saga Save # Stage @@ and more text"):
            with self.assertRaises(ValueError):
                insert.save_title(bad)

    def test_timing_keeps_the_pace_of_the_voice(self):
        full, half = np.zeros((48, 196), bool), np.zeros((48, 196), bool)
        full[8, :], half[8, :98] = True, True  # one line of 14 cells, half a line
        times = list(range(0, 14000, 1000))
        self.assertEqual(insert.timing(times, full, full), times)
        self.assertEqual(insert.timing(times, full, half), times[::2])

    def test_save_title_is_the_only_encoded_text(self):
        exe, at = archive.EXE.read_bytes(), extract.SAVE_TITLE
        title = self.script["save:0"]["jp"].encode("shift_jis")
        self.assertEqual(exe[at:at + len(title) + 1], title + b"\0")
        # Two tables of rising bytes look like kana at an odd address.
        found = {m.start() for m in KANA.finditer(exe) if not at <= m.start() < at + len(title)}
        self.assertEqual(found, {0x5BDD5, 0x5BDEB, 0x60355, 0x6036B})


if __name__ == "__main__":
    unittest.main()
