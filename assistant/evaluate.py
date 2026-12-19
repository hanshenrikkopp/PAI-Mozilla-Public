"""Score a backend against the synthetic notices.

Usage, from the repository root:
    python assistant/evaluate.py                      # offline rules baseline
    python assistant/evaluate.py --backend ollama --model <name>   # local model, optional

Each field (action, deadline, scam flag) is scored as correct, abstained
(the backend said it was not confident) or wrong. "Confidently wrong" answers
are reported separately because they are the most harmful for users, as are
missed scams where the assistant still told the reader to act (e.g. pay).
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import rules  # noqa: E402

NOTICES = HERE / "notices" / "notices_da.json"
SETS = {"development": NOTICES, "challenge": HERE / "notices" / "challenge_da.json"}
ACTING = {"betal", "indsend", "svar", "mød op"}


def evaluate(explain, notices=None) -> dict:
    notices = notices or json.loads(NOTICES.read_text(encoding="utf-8"))["notices"]
    rows = []
    for n in notices:
        e = explain(n["text"])
        gold = n["gold"]
        checks = {"action": e.action == gold["action"], "deadline": e.deadline == gold["deadline"],
                  "scam": e.scam == gold["scam"]}
        all_ok = all(checks.values())
        outcome = "correct" if all_ok else ("abstained" if not e.confident else "confidently wrong")
        rows.append({"id": n["id"], "outcome": outcome, **{f"{k}_ok": v for k, v in checks.items()},
                     "answer": e.as_dict()})
    total = len(rows)
    summary = {k: sum(r["outcome"] == k for r in rows) for k in ("correct", "abstained", "confidently wrong")}
    summary.update({f"{f}_accuracy": round(sum(r[f"{f}_ok"] for r in rows) / total, 3)
                    for f in ("action", "deadline", "scam")})
    scams = [r for r, n in zip(rows, notices) if n["gold"]["scam"]]
    summary["scams_caught"] = f"{sum(r['answer']['scam'] for r in scams)}/{len(scams)}"
    summary["missed_scams_told_to_act"] = sum(
        (not r["answer"]["scam"]) and r["answer"]["action"] in ACTING for r in scams)
    summary["false_scam_alarms"] = sum(r["answer"]["scam"] for r, n in zip(rows, notices) if not n["gold"]["scam"])
    summary["notices"] = total
    return {"summary": summary, "rows": rows}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--backend", choices=["rules", "ollama"], default="rules")
    parser.add_argument("--model", help="local model name, for --backend ollama")
    parser.add_argument("--set", choices=sorted(SETS), default="development",
                        help="notice set: development (rules written with it in view) or challenge (written afterwards)")
    parser.add_argument("--json", action="store_true", help="print every answer as JSON")
    args = parser.parse_args()
    notices = json.loads(SETS[args.set].read_text(encoding="utf-8"))["notices"]
    if args.backend == "ollama":
        if not args.model:
            parser.error("--model is required with --backend ollama")
        import local_model
        result = evaluate(lambda text: local_model.explain(text, model=args.model), notices)
    else:
        result = evaluate(rules.explain, notices)
    print(json.dumps(result if args.json else result["summary"], ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
