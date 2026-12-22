"""Build build/farland-saga_en.bin/.cue from the dump in rom/ (checked against rom.sha1 first).

    python -X utf8 tools/build.py             -> the English of script/ and the redrawn pictures of gfx/ (tools/gfx.py)
    python -X utf8 tools/build.py --marker    -> build/marker.cue: every text is its id and a line as wide as its box

The disc is unpacked once into work/tree + work/layout.xml, which stay untouched; edits go into a copy."""
import shutil
import subprocess
import sys
from pathlib import Path

import check_rom

ROOT = Path(__file__).resolve().parents[1]
MKPSXISO = ROOT / "tools/mkpsxiso/mkpsxiso-2.30-win64"
CUE = "rom/Farland Saga - Toki no Michishirube (Japan).cue"
LAYOUT = ROOT / "work/layout.xml"
NAME = "farland-saga_en"


def run(exe, *args, cwd=ROOT):
    path = MKPSXISO / exe
    if not path.is_file():
        sys.exit(f"missing {path}: python -X utf8 tools/sk.py fetch_emu.py mkpsxiso --version v2.30")
    r = subprocess.run([path, *args], cwd=cwd, capture_output=True, text=True, errors="replace")
    if r.returncode:
        sys.exit(f"{exe} failed ({r.returncode}):\n{r.stdout[-2000:]}{r.stderr[-2000:]}")


def unpack():
    if LAYOUT.is_file():
        return
    LAYOUT.parent.mkdir(exist_ok=True)
    # -x must be relative: dumpsxiso writes it verbatim into layout.xml. The layout is renamed into place
    # last, so an interrupted unpack is redone.
    run("dumpsxiso.exe", "-x", "tree", "-s", "layout.tmp.xml", "../" + CUE, cwd=LAYOUT.parent)
    (LAYOUT.parent / "layout.tmp.xml").replace(LAYOUT)


def repack(out_bin, out_cue, layout=LAYOUT):
    Path(out_bin).parent.mkdir(parents=True, exist_ok=True)
    run("mkpsxiso.exe", "-y", "-q", "-o", str(out_bin), "-c", str(out_cue), str(layout))


def patched_tree(folder, texts, pictures=True):
    """A copy of the disc's files in folder with these texts and the redrawn pictures. Returns (its layout, the writes
    made)."""
    import archive  # needs the unpacked disc
    import gfx
    import insert
    source, tree = LAYOUT.parent / "tree", Path(folder) / "tree"
    shutil.rmtree(folder, ignore_errors=True)
    shutil.copytree(source, tree)
    exe = bytearray(archive.EXE.read_bytes())
    with open(tree / archive.DAT.name, "r+b") as dat:
        writes = insert.patch(dat, exe, texts) + (gfx.patch(dat, exe) if pictures else [])
    (tree / archive.EXE.name).write_bytes(exe)
    return Path(shutil.copy(LAYOUT, folder)), writes


if __name__ == "__main__":
    if sys.argv[1:] not in ([], ["--marker"]):
        sys.exit(__doc__)
    check_rom.check()
    unpack()
    import insert
    name = "marker" if sys.argv[1:] else NAME
    entries = insert.script()
    drawn = insert.marker(entries) if sys.argv[1:] else insert.english(entries)
    layout, _ = patched_tree(ROOT / "work/build" / name, drawn, name != "marker")
    repack(ROOT / f"build/{name}.bin", ROOT / f"build/{name}.cue", layout)
    print(f"built build/{name}.cue with {len(drawn)} of {len(entries)} texts in English")
