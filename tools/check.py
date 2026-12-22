"""check.py: the repo's one-command check (tests + text lint). The pre-commit hook runs this; exit code gates the commit.

One pytest process per test file, all at once: the LZSS tests take about 8 s each.
"""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

if __name__ == "__main__":
    files = sorted((ROOT / "tests").glob("test_*.py"))
    assert files, "no tests found"
    runs = [subprocess.Popen([sys.executable, "-X", "utf8", "-m", "pytest", "-q", "-p", "no:cacheprovider", str(f)], cwd=ROOT) for f in files]
    sys.exit(int(any([r.wait() for r in runs])))
