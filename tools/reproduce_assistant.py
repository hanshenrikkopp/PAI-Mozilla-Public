"""Re-run the published notice-assistant evaluations P-016 and P-019 and compare with the evidence.

    python tools/reproduce_assistant.py

Runs the rule systems only (P-016: S0, S1, S4r on the locked v2 test set; P-019: S0, S1, S1b on the
locked v3 test set). Systems that need a local language model (S2, S3, S3b, S4m) are not run; they are
pending in the evidence too. Every output file must be identical to the published one (line endings
normalised, so that the check also holds on Windows), except environment.json (Python version, platform
and times), which is not compared. A published file that is no longer produced is a mismatch too.

Standard library only. Takes a few seconds. Exit code 0 means everything matched.
"""

from __future__ import annotations

import os
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

RUNS = [
    ("P-016", ["assistant/eval2/run_eval.py", "--set", "test", "--systems", "S0", "S1", "S4r"],
     "evidence/eval2/2026-12-20_test_rules"),
    ("P-019", ["assistant/eval3/run_v3.py", "--set", "test"],
     "evidence/eval3/2026-12-20_test"),
]


# Published files that the rule runs do not write: run information and a later, separate analysis.
NOT_PRODUCED = {"environment.json", "posthoc_injection_counterfactual.json"}


def norm(data: bytes) -> bytes:
    return data.replace(b"\r\n", b"\n")


def main() -> int:
    ok = True
    for name, cmd, evidence in RUNS:
        published = ROOT / evidence
        with tempfile.TemporaryDirectory() as tmp:
            subprocess.run([sys.executable, *cmd, "--out", tmp], cwd=ROOT, check=True,
                           stdout=subprocess.DEVNULL, env={**os.environ, "PYTHONIOENCODING": "utf-8"})
            new = Path(tmp)
            names = sorted(p.name for p in new.iterdir() if p.name != "environment.json")
            for fname in sorted({p.name for p in published.iterdir()} - NOT_PRODUCED - set(names)):
                ok = False
                print(f"{name}: {evidence}/{fname} was NOT PRODUCED")
            for fname in names:
                ref = published / fname
                same = ref.exists() and norm(ref.read_bytes()) == norm((new / fname).read_bytes())
                ok &= same
                print(f"{name}: {fname} {'identical to' if same else 'DIFFERS FROM'} {evidence}/{fname}")
    print("all compared files match" if ok else "MISMATCH")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
