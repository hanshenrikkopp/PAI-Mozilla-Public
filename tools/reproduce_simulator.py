"""Re-run the published simulator test suites and compare with the recorded results.

Each suite runs in a temporary copy, so the repository is not modified.
Exit code 0 means every suite passed and its results matched the recorded file.
Usage (from the repository root): python tools/reproduce_simulator.py
"""

import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
VERSIONS = ("v0.1", "v0.2", "v0.3")


def main() -> int:
    failures = 0
    total = 0
    for version in VERSIONS:
        recorded = json.loads(
            (ROOT / "evidence" / "simulator" / f"{version}-test_results-original.json").read_text(encoding="utf-8"))
        with tempfile.TemporaryDirectory() as tmp:
            work = Path(tmp) / version
            shutil.copytree(ROOT / "simulator" / version, work)
            run = subprocess.run([sys.executable, "-B", "test_simulator.py"], cwd=work,
                                 capture_output=True, text=True, encoding="utf-8")
            produced = json.loads((work / "test_results.json").read_text(encoding="utf-8"))
        passed = produced.get("tests_passed")
        failed = produced.get("tests_failed")
        same = produced == recorded
        total += passed or 0
        ok = run.returncode == 0 and failed == 0 and same
        failures += not ok
        print(f"{version}: {passed} passed, {failed} failed, exit {run.returncode}, "
              f"results {'match' if same else 'DIFFER from'} the recorded file")
        if not ok:
            print(run.stdout[-2000:], run.stderr[-2000:], sep="\n")
    print(f"total: {total} tests passed across {len(VERSIONS)} versions")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
