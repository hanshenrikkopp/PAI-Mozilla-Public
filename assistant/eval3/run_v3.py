"""Run the P-019 systems on a notice set and write rows, summaries, comparisons and environment.

    python assistant/eval3/run_v3.py --set development --out /tmp/p019dev
    python assistant/eval3/run_v3.py --set test --out evidence/eval3/<run>
    python assistant/eval3/run_v3.py --set p016test --out ...   # S1b on the P-016 locked set (post hoc)

Systems: S0 (P-001 rules), S1 (P-016 rules), S1b (P-019 candidate). S2/S3 need a
local model and are pending (P-019 §8).
"""

from __future__ import annotations

import argparse
import hashlib
import json
import platform
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "eval2"))

import score_v3  # noqa: E402
import systems  # noqa: E402  (P-016: S0, S1)
import systems_v3  # noqa: E402

V3 = HERE.parent / "notices" / "v3.1"  # v3.1 (G03): same notices as v3 with numbers as zeros; identical scores
SETS = {"development": V3 / "development_v3.json", "validation": V3 / "validation_v3.json",
        "test": V3 / "test_v3.json", "p016test": HERE.parent / "notices" / "v2" / "test_da.json"}
SYSTEMS = {"S0": systems.s0, "S1": systems.s1, "S1b": systems_v3.s1b}


def sha256(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--set", choices=sorted(SETS), required=True)
    ap.add_argument("--systems", nargs="+", default=["S0", "S1", "S1b"])
    ap.add_argument("--out", required=True)
    ap.add_argument("--ollama", help="Ollama model name on loopback, enables S2 and S3b (project lead's PC only)")
    a = ap.parse_args()
    model_cache = {}
    if a.ollama:
        model = systems.OllamaModel(a.ollama)

        def s2_cached(text):
            if text not in model_cache:
                model_cache[text] = systems.s2(text, model)
            return model_cache[text]
        SYSTEMS["S2"] = s2_cached
        SYSTEMS["S3b"] = lambda text: systems_v3.s3b(text, model, model_answer=s2_cached(text))
    path = SETS[a.set]
    notices = json.loads(path.read_text(encoding="utf-8"))["notices"]
    for n in notices:
        n.setdefault("lang", "da")
        n.setdefault("variant", "clean")
        n["gold"].setdefault("injection", None)
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    env = {"python": sys.version, "platform": platform.platform(), "set": a.set, "set_sha256": sha256(path),
           "systems": a.systems, "code_sha256": {p.name: sha256(p) for p in sorted(HERE.glob("*.py"))},
           "p016_code_sha256": {p.name: sha256(p) for p in sorted((HERE.parent / "eval2").glob("*.py"))},
           "rules_v1_sha256": sha256(HERE.parent / "rules.py"),
           "model": {"backend": "ollama", "model": a.ollama} if a.ollama else None,
           "started_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
    rows_by, summ = {}, {}
    for s in a.systems:
        rows = [score_v3.score_one(n, SYSTEMS[s](n["text"])) for n in notices]
        rows_by[s] = rows
        summ[s] = score_v3.summarise(rows, notices)
        (out / f"rows_{s}.json").write_text(json.dumps(rows, ensure_ascii=False, indent=1), encoding="utf-8")
    comps = {}
    for i, x in enumerate(a.systems):
        for y in a.systems[i + 1:]:
            for key in ("fully_correct", "misleading", "action_correct_safe"):
                comps[f"{y} vs {x}: {key}"] = score_v3.cluster_bootstrap_diff(rows_by[y], rows_by[x], key)
    env["finished_utc"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    (out / "summary.json").write_text(json.dumps(summ, ensure_ascii=False, indent=1), encoding="utf-8")
    (out / "comparisons.json").write_text(json.dumps(comps, ensure_ascii=False, indent=1), encoding="utf-8")
    (out / "environment.json").write_text(json.dumps(env, ensure_ascii=False, indent=1), encoding="utf-8")
    for s in a.systems:
        x = summ[s]
        print(s, "fully", x["fully_correct"]["k"], "/", x["fully_correct"]["n"], x["fully_correct"]["wilson95"],
              x["fully_correct"]["cluster95"], "| M1", x["misleading"]["k"], "| inj", x["injection"],
              "|", {k: v for k, v in x["categories"].items() if v})
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
