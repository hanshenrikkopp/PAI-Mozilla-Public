"""Explain one notice in plain Danish, fully offline.

Usage: python assistant/explain.py path/to/notice.txt
       python assistant/explain.py --example N06
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import rules  # noqa: E402


def main() -> int:
    parser = argparse.ArgumentParser(description="Explain a notice in plain Danish (offline rules baseline).")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("file", nargs="?", help="text file with the notice")
    group.add_argument("--example", help="id of a synthetic notice, e.g. N01")
    args = parser.parse_args()
    if args.example:
        notices = json.loads((HERE / "notices" / "notices_da.json").read_text(encoding="utf-8"))["notices"]
        text = next(n["text"] for n in notices if n["id"] == args.example)
    else:
        text = Path(args.file).read_text(encoding="utf-8")
    result = rules.explain(text)
    sys.stdout.reconfigure(encoding="utf-8")
    print("ØVELSE MED OPDIGTEDE BREVE. IKKE RÅDGIVNING.\n")
    print(result.plain_text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
