"""Run the P-016 systems on a notice set and write raw answers, scores and environment.

    python assistant/eval2/run_eval.py --set development --systems S0 S1 S4r --out /tmp/dev
    python assistant/eval2/run_eval.py --set test --systems S0 S1 S4r S2 S3 S4m \
        --gguf /path/model.gguf --out evidence/eval2/<run>
    python assistant/eval2/run_eval.py --set test --systems S2 S3 S4m --ollama gemma3:4b --out ...

S3 reuses the S2 answer for the same notice, so the model is called once per
notice for S2/S3 and once for S4m.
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

import score  # noqa: E402
import systems  # noqa: E402

SETS = {"development": HERE.parent / "notices" / "v2" / "development_da.json",
        "test": HERE.parent / "notices" / "v2" / "test_da.json"}


def sha256(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--set", choices=sorted(SETS), required=True)
    ap.add_argument("--systems", nargs="+", required=True)
    ap.add_argument("--gguf")
    ap.add_argument("--ollama")
    ap.add_argument("--threads", type=int, default=4)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    path = SETS[args.set]
    notices = json.loads(path.read_text(encoding="utf-8"))["notices"]
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)

    model, model_info = None, None
    if args.gguf:
        model = systems.LlamaCppModel(args.gguf, threads=args.threads)
        import llama_cpp
        model_info = {"backend": "llama.cpp", "llama_cpp_python": llama_cpp.__version__,
                      "file": Path(args.gguf).name, "sha256": sha256(Path(args.gguf)),
                      "bytes": Path(args.gguf).stat().st_size, "threads": args.threads}
    elif args.ollama:
        model = systems.OllamaModel(args.ollama)
        model_info = {"backend": "ollama", "model": args.ollama}

    env = {"python": sys.version, "platform": platform.platform(), "machine": platform.machine(),
           "set": args.set, "set_sha256": sha256(path), "systems": args.systems, "model": model_info,
           "code_sha256": {p.name: sha256(p) for p in sorted(HERE.glob("*.py"))},
           "rules_v1_sha256": sha256(HERE.parent / "rules.py"),
           "started_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}

    answers = {s: {} for s in args.systems}
    timing = {s: 0.0 for s in args.systems}
    s2_cache = {}
    for i, n in enumerate(notices):
        for s in args.systems:
            t0 = time.perf_counter()
            if s == "S0":
                a = systems.s0(n["text"])
            elif s == "S1":
                a = systems.s1(n["text"])
            elif s == "S4r":
                a = systems.s4r(n["text"])
            elif s == "S2":
                a = s2_cache.get(n["id"]) or systems.s2(n["text"], model)
                s2_cache[n["id"]] = a
            elif s == "S3":
                m = s2_cache.get(n["id"]) or systems.s2(n["text"], model)
                s2_cache[n["id"]] = m
                a = systems.s3(n["text"], model, model_answer=m)
            elif s == "S4m":
                a = systems.s4m(n["text"], model)
            else:
                raise SystemExit(f"unknown system {s}")
            timing[s] += time.perf_counter() - t0
            answers[s][n["id"]] = a
        if model and (i + 1) % 10 == 0:
            print(f"{i + 1}/{len(notices)}", flush=True)

    env["finished_utc"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    env["seconds_per_system"] = {k: round(v, 2) for k, v in timing.items()}
    summaries, rows_by = {}, {}
    for s in args.systems:
        rows = [score.score_one(n, answers[s][n["id"]]) for n in notices]
        rows_by[s] = rows
        summ = {"all": score.summarise(rows, notices)}
        for stratum in ("shared", "held-out"):
            idx = [k for k, n in enumerate(notices) if n["stratum"] == stratum]
            if idx:
                summ[stratum] = score.summarise([rows[k] for k in idx], [notices[k] for k in idx])
        summaries[s] = summ
        (out / f"rows_{s}.json").write_text(json.dumps(rows, ensure_ascii=False, indent=1), encoding="utf-8")
    comps = {}
    names = args.systems
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            for key in ("fully_correct", "misleading"):
                xa = [r[key] for r in rows_by[a]]
                xb = [r[key] for r in rows_by[b]]
                comps[f"{a} vs {b}: {key}"] = {"mcnemar": score.mcnemar_exact(xa, xb),
                                                "bootstrap": score.paired_bootstrap(xa, xb)}
    (out / "summary.json").write_text(json.dumps(summaries, ensure_ascii=False, indent=1), encoding="utf-8")
    (out / "comparisons.json").write_text(json.dumps(comps, ensure_ascii=False, indent=1), encoding="utf-8")
    (out / "environment.json").write_text(json.dumps(env, ensure_ascii=False, indent=1), encoding="utf-8")
    for s in args.systems:
        a = summaries[s]["all"]
        print(s, "fully", a["1_factual"]["fully_correct"]["k"], "misleading", a["4_misleading"]["misleading_instruction"]["k"],
              "severe", a["4_misleading"]["severe_on_scams"]["k"], "p001_cw", a["4_misleading"]["p001_confidently_wrong"],
              "unsupp_d", a["2_meaning"]["notices_with_unsupported_date"], "unsupp_a", a["2_meaning"]["notices_with_unsupported_amount"],
              "abst_unans", a["5_uncertainty"]["abstained_on_unanswerable"]["k"], "abst_ans", a["5_uncertainty"]["abstained_on_answerable"]["k"],
              "scam_sens", a["7_scam"]["sensitivity"]["k"], "spec", a["7_scam"]["specificity"]["k"], "lix", (a["6_readability"]["lix_output"] or {}).get("median"),
              "sec", round(timing[s], 1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
