"""Turn a loadlog.lua log.txt into file numbers: loadlog.py work/re/c/log.txt"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import archive

start = {a: i for i, (a, b) in enumerate(archive.directory()[0]) if b > a}
for line in open(sys.argv[1], encoding="utf-8"):
    m = re.search(r"(.*)load ra=(\w+) dest=(\w+) sec=(\w+) n=(\d+)", line)
    if m:
        print(m[1].strip(), m[2], m[3], "file", start.get(int(m[4], 16), "?" + m[4]), "n", m[5])
