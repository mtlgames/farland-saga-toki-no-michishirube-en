import filecmp
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.append(str(ROOT / "tools"))
import build
import check_rom

DUMP = (ROOT / build.CUE).with_suffix(".bin")


class TestRomCheck(unittest.TestCase):
    def test_wrong_or_missing_dump_is_refused(self):
        with tempfile.TemporaryDirectory() as tmp:
            listing = Path(tmp) / "rom.sha1"
            for name in ("README.md", "no-such-file"):
                listing.write_text(f"{'0' * 40}  {name}\n", encoding="utf-8")
                with self.assertRaises(SystemExit):
                    check_rom.check(listing)


@unittest.skipUnless(DUMP.is_file(), "no dump in rom/")
class TestIdentity(unittest.TestCase):
    def test_repack_without_edits_is_the_dump(self):
        check_rom.check()
        build.unpack()
        # Repacks the tree the build starts from, so an edit that leaks into work/tree fails here too.
        with tempfile.TemporaryDirectory(dir=ROOT / "work") as tmp:
            out = Path(tmp) / "identity.bin"
            build.repack(out, out.with_suffix(".cue"))
            self.assertTrue(filecmp.cmp(out, DUMP, shallow=False), "rebuilt disc differs from the dump")


if __name__ == "__main__":
    unittest.main()
