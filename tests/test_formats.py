"""The archive and text formats of docs/re/, checked against the unpacked disc."""
import struct
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.append(str(ROOT / "tools"))
import archive
import events
import messages


@unittest.skipUnless(archive.DAT.exists(), "disc not unpacked (tools/build.py)")
class TestFormats(unittest.TestCase):
    def test_directory_is_contiguous(self):
        files, chapters = archive.directory()
        self.assertEqual(len(files), 4450)
        self.assertTrue(all(a <= b for a, b in files))
        self.assertEqual(files[-1][1], chapters[0][0])  # chapter 1 starts where the files end
        self.assertLess(chapters[-1][1], archive.DAT.stat().st_size // 2048)

    def test_messages(self):
        msgs = messages.messages()
        self.assertEqual(len(msgs), 2660)
        with open(archive.DAT, "rb") as f:
            for i, sector, _ in msgs:
                f.seek(sector * 2048 + messages.TEXT)
                n, *times = struct.unpack(">43I", f.read(172))
                self.assertLessEqual(n, messages.CELLS, i)
                self.assertEqual(times[:n], sorted(times[:n]), i)

    @unittest.skipUnless((ROOT / "work/files/0309.bin").exists(), "archive not unpacked (tools/archive.py unpack)")
    def test_events_decode(self):
        ids = {i for i, *_ in messages.messages()}
        used = {row[0] for row in events.messages()}  # walks every op of every event; an unknown op raises
        self.assertLessEqual(used, ids)
        self.assertEqual(sorted(ids - used), [2177, 3021, 3138, 3139, 5171, 15097])  # no event shows these
        for n in range(events.N_CHAPTERS):
            c = events.Chapter(n)
            for e in c.events:
                for pc, op, _, args in c.event(e):
                    if op in events.LABELS:
                        self.assertIn(args[events.LABELS[op]], c.events, (n, e, pc))


if __name__ == "__main__":
    unittest.main()
