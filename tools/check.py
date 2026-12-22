"""One-command check, run by the pre-commit hook: the text lint and every test file, side by side. Exit code gates the
commit; output shows only for what failed."""
import subprocess
import sys
from pathlib import Path

import build

ROOT = Path(__file__).resolve().parents[1]
if (ROOT / build.CUE).is_file():
    build.unpack()  # before the tests, which would each start their own
jobs = {"lint": ["tools/batches.py", "lint"]}
jobs |= {p.stem: ["-m", "unittest", f"tests.{p.stem}"] for p in sorted((ROOT / "tests").glob("test_*.py"))}
running = {name: subprocess.Popen([sys.executable, "-X", "utf8", *args], cwd=ROOT, stdout=subprocess.PIPE,
                                  stderr=subprocess.STDOUT, text=True, encoding="utf-8")
           for name, args in jobs.items()}
failed = []
for name, job in running.items():
    text = job.communicate()[0]
    print(f"{name}: {'ok' if job.returncode == 0 else 'FAILED'} - {text.strip().splitlines()[-1] if text.strip() else ''}")
    if job.returncode:
        failed.append(name)
        print(text)
sys.exit(bool(failed))
