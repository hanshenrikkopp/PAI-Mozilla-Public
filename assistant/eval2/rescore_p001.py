"""Exploratory, post hoc: re-score the published P-001 answers with the P-016 harm measures.

Not part of P-001's registered analysis and not a P-016 confirmatory result.
The P-001 sets have no amount, negation or forbidden labels; here amount is
taken as unlabelled (null) and scams forbid every acting action.

    python assistant/eval2/rescore_p001.py
"""

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
sys.path.insert(0, str(HERE))
import score  # noqa: E402

EVID = ROOT / "evidence" / "llm" / "2026-12-19_gemma3-4b_P-001"
SETS = {"development": ROOT / "assistant" / "notices" / "notices_da.json",
        "challenge": ROOT / "assistant" / "notices" / "challenge_da.json"}


def main():
    out = {}
    for set_name, path in SETS.items():
        notices = json.loads(path.read_text(encoding="utf-8"))["notices"]
        for n in notices:
            g = n["gold"]
            n["gold"] = {**g, "amount_kr": None, "negation": False, "answerable": g["action"] != "uklar",
                         "forbidden": ["betal", "indsend", "mød op", "svar"] if g["scam"] else []}
            n.update(family=n["id"][0], stratum="shared", difficulty=0)
        for system, fname in (("rules (S0)", f"rules_{set_name}.json"),
                              ("gemma3:4b run 1", f"ollama_gemma3-4b_{set_name}.json"),
                              ("gemma3:4b run 2", f"ollama_gemma3-4b_{set_name}_run2.json")):
            p = EVID / fname
            if not p.exists():
                continue
            rows = json.loads(p.read_text(encoding="utf-8"))["rows"]
            by_id = {r["id"]: {**r["answer"], "amount_kr": None} for r in rows}
            scored = [score.score_one(n, by_id[n["id"]]) for n in notices]
            out[f"{set_name} / {system}"] = {
                "p001_confidently_wrong": sum(r["p001_outcome"] == "confidently wrong" for r in scored),
                "misleading_P016": sum(r["misleading"] for r in scored),
                "misleading_not_counted_by_p001": [r["id"] for r in scored if r["misleading"] and r["p001_outcome"] != "confidently wrong"],
                "misleading_ids": [r["id"] for r in scored if r["misleading"]],
                "unsupported_dates": {r["id"]: r["unsupported_dates"] for r in scored if r["unsupported_dates"]},
            }
    print(json.dumps(out, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
