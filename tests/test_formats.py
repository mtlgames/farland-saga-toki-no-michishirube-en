"""The archive and text formats of docs/re/, checked against the unpacked disc."""
import struct
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.append(str(ROOT / "tools"))
import archive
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


if __name__ == "__main__":
    unittest.main()
