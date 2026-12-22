"""The English disc, built here from the sources and compared with the dump: only text and redrawn pictures change."""
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.append(str(ROOT / "tools"))
import archive
import build
import check_rom
import gfx
import glyphs
import insert
import screens
import strips

DUMP = (ROOT / build.CUE).with_suffix(".bin")
RAW, HEAD, DATA = 2352, 24, 2048  # a mode 2 form 1 sector: header, data, checksums


def first_sectors(disc):
    """{file name: sector} from the ISO 9660 root directory of a raw image."""
    def data(sector):
        return disc[sector, HEAD:HEAD + DATA].tobytes()

    record = data(16)[156:190]
    start, size = (int.from_bytes(record[at:at + 4], "little") for at in (2, 10))
    out = {}
    for sector in range(start, start + -(-size // DATA)):
        block, at = data(sector), 0
        while at < DATA and block[at]:
            name = block[at + 33:at + 33 + block[at + 32]].decode("ascii", "replace").split(";")[0]
            out[name] = int.from_bytes(block[at + 2:at + 6], "little")
            at += block[at]
    return out


@unittest.skipUnless(DUMP.is_file(), "no dump in rom/")
class TestEnglishDisc(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        check_rom.check()
        build.unpack()
        cls.entries = insert.script()
        cls.texts = insert.english(cls.entries)
        tmp = tempfile.TemporaryDirectory(dir=ROOT / "work")
        cls.addClassCleanup(tmp.cleanup)
        folder = Path(tmp.name)
        layout, cls.writes = build.patched_tree(folder / "files", cls.texts)
        cls.dat = folder / "files/tree" / archive.DAT.name
        build.repack(folder / "disc.bin", folder / "disc.cue", layout)
        cls.old = np.fromfile(DUMP, np.uint8).reshape(-1, RAW)
        cls.new = np.fromfile(folder / "disc.bin", np.uint8).reshape(-1, RAW)

    def test_only_the_logged_writes_change_the_disc(self):
        self.assertEqual(self.old.shape, self.new.shape)
        start = first_sectors(self.old)
        self.assertEqual(start, first_sectors(self.new))
        names = {"dat": archive.DAT.name, "exe": archive.EXE.name}
        spans = sorted((start[names[file]] * DATA + at, size) for file, at, size in self.writes)
        for (a, size), (b, _) in zip(spans, spans[1:]):
            self.assertLessEqual(a + size, b, "two writes share bytes")
        allowed = np.zeros(len(self.old) * DATA, bool)
        for at, size in spans:
            allowed[at:at + size] = True
        allowed = allowed.reshape(-1, DATA)
        changed = np.flatnonzero((self.old != self.new).any(1))
        self.assertTrue(len(changed))
        differs = self.old[changed] != self.new[changed]
        self.assertFalse(differs[:, :HEAD].any(), "a sector header changed")
        stray = np.argwhere(differs[:, HEAD:HEAD + DATA] & ~allowed[changed])
        self.assertEqual([(int(changed[s]), int(at)) for s, at in stray[:20]], [], "(sector, byte) nobody wrote")
        self.assertTrue(differs[:, HEAD:HEAD + DATA].any(1).all(), "checksums changed without their data")

    def test_the_disc_holds_the_patched_files(self):
        for path in (self.dat, self.dat.with_name(archive.EXE.name)):
            want = np.fromfile(path, np.uint8)
            at = first_sectors(self.new)[path.name]
            got = self.new[at:at + -(-len(want) // DATA), HEAD:HEAD + DATA].ravel()[:len(want)]
            self.assertTrue(np.array_equal(got, want), path.name)

    def test_every_text_picture_is_its_english(self):
        """No picture stays Japanese: one without English must hold the # of an unused entry."""
        def pictures():
            days = {f"day:{n}": p > 0 for n, p in enumerate(strips.strips()["day"])}
            return {**glyphs.pictures.__wrapped__(), **days}

        before = pictures()
        with mock.patch.object(archive, "DAT", self.dat):
            after = pictures()
        self.assertEqual({k for k in self.entries if k != "save:0"} - set(after), set())
        for key, ink in after.items():
            if key in self.texts:
                want = insert.picture(self.entries[key]["box"], self.texts[key], ink.shape)
                self.assertTrue(np.array_equal(ink, want), key)
            else:
                self.assertTrue(np.array_equal(ink, before[key]), key)
                if key in self.entries:
                    self.assertEqual(self.entries[key]["jp"], "#", key)

    def test_every_redrawn_picture_is_on_the_disc(self):
        with mock.patch.object(archive, "DAT", self.dat):
            after = screens.files()
        for i, (old, new, _) in gfx.redraw(screens.files()).items():
            got = gfx.pixels(i, after[i])[0]
            self.assertTrue(np.array_equal(got, new), i)
            self.assertFalse(np.array_equal(got, old), f"file {i} did not change")


if __name__ == "__main__":
    unittest.main()
