"""FS2_FILE.DAT: no header; its directory is a table of u16 start sectors in the EXE (docs/re/archive.md).

    python -X utf8 tools/archive.py unpack      -> work/files/0000.bin .. (one per directory entry)
    python -X utf8 tools/archive.py list        -> index, sector, size, first bytes"""
import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EXE = ROOT / "work/tree/SLPS_019.03"
DAT = ROOT / "work/tree/FS2_FILE.DAT"
LOAD = 0x80169000 - 0x800  # RAM address of EXE file offset 0
TABLE = 0x801C4F68 - LOAD
STREAMS = 0x22C4 // 2  # entry index where the 17 start/end pairs of streamed ranges begin (FUN_80187c6c)
N_STREAMS = 17


def directory(exe=None):
    """[(start, end)] sectors of the plain files, and of the streams (u16 values that wrap past 0xFFFF)."""
    exe = exe or EXE.read_bytes()
    t = struct.unpack_from(f"<{STREAMS + 2 * N_STREAMS}H", exe, TABLE)
    files = list(zip(t, t[1:STREAMS + 1]))
    streams, high, prev = [], 0, t[STREAMS - 1]
    for v in t[STREAMS:]:
        if v < prev:
            high += 0x10000
        streams.append(high + v)
        prev = v
    return files, list(zip(streams[::2], streams[1::2]))


if __name__ == "__main__":
    files, streams = directory()
    dat = DAT.read_bytes()
    out = ROOT / "work/files"
    if sys.argv[1:] == ["unpack"]:
        out.mkdir(parents=True, exist_ok=True)
        for i, (a, b) in enumerate(files):
            (out / f"{i:04d}.bin").write_bytes(dat[a * 2048:b * 2048])
    elif sys.argv[1:] == ["list"]:
        for i, (a, b) in enumerate(files):
            print(f"{i:4d} {a:5x} {(b - a) * 2048:7x} {dat[a * 2048:a * 2048 + 24].hex(' ', 4)}")
        for i, (a, b) in enumerate(streams):
            print(f"stream {i:2d} {a:5x}..{b:5x} {dat[a * 2048:a * 2048 + 24].hex(' ', 4)}")
    else:
        sys.exit(__doc__)
