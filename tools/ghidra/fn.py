"""Print decompiled functions from work/re/exe.c: fn.py ADDR.. | --callers ADDR | --grep REGEX

exe.c comes from DecompAll.java (its header has the command)."""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
funcs = {}
for part in (ROOT / "work/re/exe.c").read_text(encoding="utf-8").split("//==== ")[1:]:
    funcs[part[:8]] = part

if sys.argv[1] == "--callers":
    for a in sys.argv[2:]:
        print(a, "<-", *[k for k, v in funcs.items() if k != a and a in v])
elif sys.argv[1] == "--grep":
    for k, v in funcs.items():
        for line in v.splitlines():
            if re.search(sys.argv[2], line):
                print(k, line.strip()[:150])
else:
    for a in sys.argv[1:]:
        print("//==== " + re.sub(r"\n\s*\n", "\n", funcs[a]))
