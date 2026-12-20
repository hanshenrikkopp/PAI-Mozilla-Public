"""Measure token counts and speeds of a local Ollama model on PAI notice prompts (project lead's PC only).

Standard library only. Talks only to Ollama on 127.0.0.1. Records, per call, the
fields Ollama reports (prompt_eval_count, prompt_eval_duration, eval_count,
eval_duration, load_duration, total_duration), so the assumptions in
compute_budget.py (tokens per call, prefill and decode speed, load time) can be
replaced by measurements. Optionally samples GPU power with nvidia-smi.

    python research/compute/bench_ollama.py --model gemma3:4b --set development --n 40 --out bench_gemma3-4b.json

Uses the v3 *development* set by default: never the locked test sets.
"""

from __future__ import annotations

import argparse
import json
import platform
import shutil
import statistics
import subprocess
import sys
import threading
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "assistant" / "eval2"))
import systems  # noqa: E402  (prompts PROMPT_V2 and PROMPT_GROUNDED)

URL = "http://127.0.0.1:11434/api/generate"


def call(model: str, prompt: str) -> dict:
    body = json.dumps({"model": model, "prompt": prompt, "stream": False, "format": "json",
                       "options": {"temperature": 0, "seed": 42}}).encode()
    req = urllib.request.Request(URL, data=body, headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=600) as r:
        d = json.loads(r.read().decode())
    return {k: d.get(k) for k in ("prompt_eval_count", "prompt_eval_duration", "eval_count", "eval_duration",
                                  "load_duration", "total_duration")}


def power_sampler(stop, log):
    if not shutil.which("nvidia-smi"):
        return
    while not stop.is_set():
        try:
            out = subprocess.run(["nvidia-smi", "--query-gpu=power.draw,memory.used,utilization.gpu",
                                  "--format=csv,noheader,nounits"], capture_output=True, text=True, timeout=5).stdout
            log.append([time.time()] + [x.strip() for x in out.strip().split(",")])
        except Exception:  # noqa: BLE001 - power logging is optional
            pass
        time.sleep(1)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", required=True)
    ap.add_argument("--set", default="development", choices=["development", "validation"])
    ap.add_argument("--n", type=int, default=40)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    notices = json.loads((ROOT / "assistant" / "notices" / "v3" / f"{a.set}_v3.json").read_text(encoding="utf-8"))["notices"][: a.n]
    stop, plog = threading.Event(), []
    th = threading.Thread(target=power_sampler, args=(stop, plog), daemon=True)
    th.start()
    rows = []
    t0 = time.time()
    for n in notices:
        for name, tmpl in (("S2", systems.PROMPT_V2), ("S4m", systems.PROMPT_GROUNDED)):
            r = call(a.model, tmpl.format(text=n["text"]))
            r.update(id=n["id"], system=name, chars=len(n["text"]))
            rows.append(r)
    wall = time.time() - t0
    stop.set()

    def rate(cnt, dur):
        v = [x[cnt] / (x[dur] / 1e9) for x in rows if x.get(cnt) and x.get(dur)]
        return round(statistics.median(v), 1) if v else None
    summary = {"model": a.model, "set": a.set, "calls": len(rows), "wall_s": round(wall, 1),
               "s_per_notice": round(wall / len(notices), 2),
               "prompt_tokens_median": statistics.median(x["prompt_eval_count"] or 0 for x in rows),
               "output_tokens_median": {s: statistics.median(x["eval_count"] or 0 for x in rows if x["system"] == s) for s in ("S2", "S4m")},
               "prefill_tok_per_s_median": rate("prompt_eval_count", "prompt_eval_duration"),
               "decode_tok_per_s_median": rate("eval_count", "eval_duration"),
               "first_load_s": round((rows[0]["load_duration"] or 0) / 1e9, 1),
               "power_samples": len(plog), "platform": platform.platform()}
    Path(a.out).write_text(json.dumps({"summary": summary, "calls": rows, "power": plog}, indent=1))
    print(json.dumps(summary, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
