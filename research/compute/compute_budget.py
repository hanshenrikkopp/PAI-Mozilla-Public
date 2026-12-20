"""GPU compute budget model for PAI's local-AI evaluation programme (sprint 01, WP3).

Standard library only. Deterministic. Every input is either a recorded
measurement (P-001 run on the project lead's PC, 19.12.2026), a vendor or
source-code specification (cited), or a labelled assumption with a range.
Nothing here is a benchmark: no model was run in this environment.

    python research/compute/compute_budget.py --out research/compute/results

Outputs: memory.csv (per model x quantisation x context), timing.csv (per model
x device), programme.json (GPU-hours per programme, central and range).
"""

from __future__ import annotations

import argparse
import csv
import json
import statistics
from pathlib import Path

HERE = Path(__file__).resolve().parent
META = json.loads((HERE / "hf_model_meta_2026-12-20.json").read_text())

# ---------------------------------------------------------------- quantisation (bits per weight)
# Block sizes from ggml/src/ggml-common.h (llama.cpp master, read 20.12.2026):
#   q4_K 144 B / 256 w = 4.5 bpw; q5_K 176/256 = 5.5; q6_K 210/256 = 6.5625; q8_0 34/32 = 8.5.
# Q4_K_M and Q5_K_M mix in q6_K for some tensors. ASSUMPTION: 25 % of weights at q6_K.
BPW = {"Q4_K_M": 0.75 * 4.5 + 0.25 * 6.5625, "Q5_K_M": 0.75 * 5.5 + 0.25 * 6.5625, "Q8_0": 8.5, "BF16": 16.0}

# ---------------------------------------------------------------- devices
# GTX 980 Ti: 6 GB, 336.6 GB/s, 6.06 TFLOPS FP32, no tensor cores (TechPowerUp GPU database).
# L4: 24 GB, 300 GB/s, 121 TFLOPS FP16 dense (NVIDIA product page: 242 "with sparsity", "one-half lower without").
# i5-7500 CPU: dual-channel DDR4-2400 = 38.4 GB/s theoretical (ASSUMPTION: the PC's RAM size and speed are not recorded).
DEVICES = {
    "GTX980Ti_6GB_local": {"mem_gb": 6.0, "bw_gbs": 336.6, "tflops": 6.06, "usable_mem_gb": 5.4},
    "L4_24GB_external": {"mem_gb": 24.0, "bw_gbs": 300.0, "tflops": 121.0, "usable_mem_gb": 22.5},
    "i5-7500_CPU_local": {"mem_gb": None, "bw_gbs": 38.4, "tflops": 0.25, "usable_mem_gb": None},
}

# ---------------------------------------------------------------- efficiency (calibrated, see calibrate())
EFF_DECODE = {"central": 0.50, "low": 0.35, "high": 0.70}   # share of memory bandwidth reached while decoding
EFF_PREFILL = {"central": 0.30, "low": 0.15, "high": 0.50}  # share of peak FLOPS reached in prompt processing

# ---------------------------------------------------------------- tokens per call (ASSUMPTIONS, ranges)
# Notices are 300-700 characters; prompts add ~600 characters. Danish ~3.5 characters per token (range 3.0-4.5).
TOKENS = {"S2": {"prompt": (300, 450, 650), "output": (80, 120, 180)},
          "S4m": {"prompt": (320, 470, 670), "output": (140, 200, 300)}}

# Models in the programme. params_text excludes vision/audio towers where known; active = weights read per token.
MODELS = {
    "gemma3:4b (P-001)": {"meta": "google/gemma-3-4b-it", "params_total": 4.30e9, "params_text": 3.88e9, "active": 3.88e9},
    "EuroLLM-1.7B-Instruct-2512": {"meta": "utter-project/EuroLLM-1.7B-Instruct-2512", "params_total": 1.66e9, "params_text": 1.66e9, "active": 1.66e9},
    "Qwen3-4B": {"meta": "Qwen/Qwen3-4B", "params_total": 4.02e9, "params_text": 4.02e9, "active": 4.02e9},
    "Gemma-4-E4B-it": {"meta": "google/gemma-4-E4B-it", "params_total": 8.00e9, "params_text": 8.00e9, "active": 4.5e9},
    "EuroLLM-9B-Instruct-2512": {"meta": "utter-project/EuroLLM-9B-Instruct-2512", "params_total": 9.15e9, "params_text": 9.15e9, "active": 9.15e9},
    "Gemma-4-12B-it": {"meta": "google/gemma-4-12B-it", "params_total": 11.96e9, "params_text": 11.4e9, "active": 11.4e9},
    "Qwen3-14B": {"meta": "Qwen/Qwen3-14B", "params_total": 14.77e9, "params_text": 14.77e9, "active": 14.77e9},
    "EuroLLM-22B-Instruct-2512": {"meta": "utter-project/EuroLLM-22B-Instruct-2512", "params_total": 22.64e9, "params_text": 22.64e9, "active": 22.64e9},
    "Gemma-4-31B-it": {"meta": "google/gemma-4-31B-it", "params_total": 31.27e9, "params_text": 30.7e9, "active": 30.7e9},
}
# ASSUMPTIONS on params_text/active: Gemma 3 4B vision tower ~0.42 B; Gemma 4 E4B reads ~4.5 B per token (per-layer
# embeddings are looked up, not multiplied); Gemma 4 12B/31B vision towers ~0.55 B. Marked in the report.


def kv_bytes_per_token(meta_id: str, ctx: int) -> float:
    """fp16 KV cache bytes for one sequence of length ctx, averaged per token. Conservative (ignores K=V sharing)."""
    m = META.get(meta_id) or {}
    a = m.get("arch")
    if meta_id.startswith("utter-project/EuroLLM-9B"):
        a = META["utter-project/EuroLLM-9B-Instruct"]["arch"]       # ASSUMPTION: 2512 keeps the v1 architecture
    if a is None:                                                    # EuroLLM-22B: architecture not readable (gated)
        a = {"num_hidden_layers": 56, "num_key_value_heads": 8, "head_dim": 128, "hidden_size": 6144, "num_attention_heads": 48}
    L = a["num_hidden_layers"]
    hd = a.get("head_dim") or a["hidden_size"] // a["num_attention_heads"]
    kv = a["num_key_value_heads"]
    win = a.get("sliding_window")
    n_full = m.get("n_full_attention_layers")
    shared = a.get("num_kv_shared_layers") or 0
    if n_full is None and a.get("sliding_window_pattern"):
        n_full = L // a["sliding_window_pattern"]
    if not win or win >= ctx or n_full is None:
        return 2 * 2 * L * kv * hd * ctx / ctx
    n_slide = L - n_full
    own = (L - shared) / L                                           # layers that keep their own cache
    g_kv = a.get("num_global_key_value_heads") or kv
    g_hd = a.get("global_head_dim") or hd
    full = 2 * 2 * n_full * g_kv * g_hd * ctx
    slide = 2 * 2 * n_slide * kv * hd * min(win, ctx)
    return own * (full + slide) / ctx


def memory_gb(model: str, quant: str, ctx: int, batch: int = 1) -> dict:
    p = MODELS[model]
    w = p["params_total"] * BPW[quant] / 8 / 1e9
    kv = kv_bytes_per_token(p["meta"], ctx) * ctx * batch / 1e9
    overhead = 0.6 + 0.05 * w                                       # ASSUMPTION: runtime buffers + CUDA context
    return {"weights_gb": round(w, 2), "kv_gb": round(kv, 2), "overhead_gb": round(overhead, 2),
            "total_gb": round(w + kv + overhead, 2)}


def seconds_per_call(model: str, quant: str, device: str, system: str, case: str = "central") -> float:
    d, p = DEVICES[device], MODELS[model]
    i = {"low": 0, "central": 1, "high": 2}
    slow = case == "slow"
    k = "high" if slow else ("low" if case == "fast" else "central")
    tp, to = TOKENS[system]["prompt"][i[k]], TOKENS[system]["output"][i[k]]
    ed = EFF_DECODE["low" if slow else ("high" if case == "fast" else "central")]
    ep = EFF_PREFILL["low" if slow else ("high" if case == "fast" else "central")]
    active_bytes = p["active"] * BPW[quant] / 8
    decode_tps = ed * d["bw_gbs"] * 1e9 / active_bytes
    prefill_tps = ep * d["tflops"] * 1e12 / (2 * p["active"])
    return tp / prefill_tps + to / decode_tps + 0.05


def calibrate() -> dict:
    """Compare the central model with the one recorded measurement (P-001, gemma3:4b Q4_K_M, GTX 980 Ti).

    Recorded warm runs: 32.2 s / 12 notices, 26.2 s / 10, 28.2 s / 10 (evidence/llm/2026-12-19_gemma3-4b_P-001/runs.json).
    Ollama did not log token counts, so the comparison checks plausibility, not a fit.
    """
    measured = [32.2 / 12, 26.2 / 10, 28.2 / 10]
    pred = {c: seconds_per_call("gemma3:4b (P-001)", "Q4_K_M", "GTX980Ti_6GB_local", "S2", c)
            for c in ("fast", "central", "slow")}
    cold_extra_s = 104.8 - 32.2                                     # first run included loading the model
    return {"measured_s_per_notice": [round(x, 2) for x in measured], "measured_mean": round(statistics.mean(measured), 2),
            "predicted_s_per_call": {k: round(v, 2) for k, v in pred.items()},
            "model_load_s_measured": round(cold_extra_s, 1), "model_file_bytes": 3350272403}


# ---------------------------------------------------------------- programmes
SETS = {"P016_dev": 80, "P016_test": 160, "P019_val": 168, "P019_test": 336}


def programme(name: str) -> dict:
    """Return the list of (model, quant, calls) for a programme. Each notice costs one S2 call and one S4m call."""
    small = ["gemma3:4b (P-001)", "EuroLLM-1.7B-Instruct-2512", "Qwen3-4B", "Gemma-4-E4B-it"]
    mid = ["EuroLLM-9B-Instruct-2512", "Gemma-4-12B-it", "Qwen3-14B"]
    big = ["EuroLLM-22B-Instruct-2512", "Gemma-4-31B-it"]
    jobs = []
    eval_notices = SETS["P016_test"] + SETS["P019_val"] + SETS["P019_test"]       # 664
    dev_notices = SETS["P016_dev"] + 168                                           # P-016 dev + P-019 dev
    if name == "minimal":
        # 2 models, Q4 only, each set twice (determinism check), prompt fixed in advance
        for m in ["gemma3:4b (P-001)", "EuroLLM-9B-Instruct-2512"]:
            jobs.append((m, "Q4_K_M", 2 * eval_notices))
    elif name == "realistic":
        # 7 models; Q4 for all, Q8 for the three mid models (quantisation effect);
        # 2 deterministic repeats; 5 sampled seeds on the two locked test sets; 3 prompt variants on dev sets only
        for m in small + mid:
            jobs.append((m, "Q4_K_M", 2 * eval_notices + 5 * (SETS["P016_test"] + SETS["P019_test"]) + 3 * dev_notices))
        for m in mid:
            jobs.append((m, "Q8_0", 2 * eval_notices))
    elif name == "extended":
        for m in small + mid + big:
            jobs.append((m, "Q4_K_M", 2 * eval_notices + 5 * (SETS["P016_test"] + SETS["P019_test"]) + 3 * dev_notices))
        for m in mid:
            jobs.append((m, "Q8_0", 2 * eval_notices))
        for m in small:
            jobs.append((m, "BF16", 2 * eval_notices))
    else:
        raise ValueError(name)
    return {"jobs": jobs}


def gpu_hours(name: str, device: str, case: str) -> dict:
    p = programme(name)
    total_s, rows, skipped = 0.0, [], []
    for m, q, n in p["jobs"]:
        mem = memory_gb(m, q, 4096)
        if mem["total_gb"] > DEVICES[device]["usable_mem_gb"]:
            skipped.append(f"{m} {q} ({mem['total_gb']} GB)")
            continue
        per_notice = seconds_per_call(m, q, device, "S2", case) + seconds_per_call(m, q, device, "S4m", case)
        load = 20 * mem["weights_gb"]                                # ASSUMPTION from P-001: ~21 s per GB, cold disk
        s = n * per_notice + 4 * load
        rows.append({"model": m, "quant": q, "notices": n, "s_per_notice": round(per_notice, 2), "hours": round(s / 3600, 2)})
        total_s += s
    raw = total_s / 3600
    out = {"programme": name, "device": device, "case": case, "inference_hours": round(raw, 1), "jobs": rows, "skipped_memory": skipped}
    # ASSUMPTION: factor 1.5 for setup, downloads, debugging, failed and repeated runs; plus fine-tuning in "extended"
    ft = 0.0
    if name == "extended":
        # QLoRA on 4 small models, 3 seeds each, ~2 M training tokens x 3 epochs.
        # FLOPs ~ 6 x params x tokens; ASSUMPTION 25 % of dense FP16 peak.
        for m in ["EuroLLM-1.7B-Instruct-2512", "Qwen3-4B", "Gemma-4-E4B-it", "EuroLLM-9B-Instruct-2512"]:
            flops = 6 * MODELS[m]["active"] * 2e6 * 3
            ft += 3 * flops / (0.25 * DEVICES[device]["tflops"] * 1e12) / 3600
    out["finetune_hours"] = round(ft, 1)
    out["gpu_hours_with_overhead"] = round(1.5 * raw + ft, 1)
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(HERE / "results"))
    a = ap.parse_args()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    with (out / "memory.csv").open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["model", "licence", "quant", "ctx", "weights_gb", "kv_gb", "overhead_gb", "total_gb",
                    "fits_GTX980Ti_6GB", "fits_24GB"])
        for m, p in MODELS.items():
            lic = (META.get(p["meta"]) or {}).get("license")
            for q in BPW:
                for ctx in (2048, 4096, 8192, 32768):
                    g = memory_gb(m, q, ctx)
                    w.writerow([m, lic, q, ctx, g["weights_gb"], g["kv_gb"], g["overhead_gb"], g["total_gb"],
                                g["total_gb"] <= DEVICES["GTX980Ti_6GB_local"]["usable_mem_gb"],
                                g["total_gb"] <= DEVICES["L4_24GB_external"]["usable_mem_gb"]])
    with (out / "timing.csv").open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["model", "quant", "device", "case", "s_per_notice_S2_plus_S4m"])
        for m in MODELS:
            for dev in DEVICES:
                for case in ("fast", "central", "slow"):
                    w.writerow([m, "Q4_K_M", dev, case, round(seconds_per_call(m, "Q4_K_M", dev, "S2", case)
                                                             + seconds_per_call(m, "Q4_K_M", dev, "S4m", case), 2)])
    res = {"calibration": calibrate(), "programmes": []}
    for name in ("minimal", "realistic", "extended"):
        for dev in ("GTX980Ti_6GB_local", "L4_24GB_external"):
            for case in ("fast", "central", "slow"):
                res["programmes"].append(gpu_hours(name, dev, case))
    # split: what cannot run on the local 6 GB GPU must run externally
    res["split_local_external"] = []
    for name in ("minimal", "realistic", "extended"):
        for case in ("fast", "central", "slow"):
            loc = gpu_hours(name, "GTX980Ti_6GB_local", case)
            local_jobs = {(j["model"], j["quant"]) for j in loc["jobs"]}
            ext = gpu_hours(name, "L4_24GB_external", case)
            ext_rows = [j for j in ext["jobs"] if (j["model"], j["quant"]) not in local_jobs]
            ext_h = sum(j["hours"] for j in ext_rows)
            res["split_local_external"].append({
                "programme": name, "case": case,
                "local_GTX980Ti_hours_with_overhead": round(1.5 * loc["inference_hours"], 1),
                "external_L4_hours_with_overhead": round(1.5 * ext_h + ext["finetune_hours"], 1),
                "external_jobs": [f"{j['model']} {j['quant']}" for j in ext_rows]})
    (out / "programme.json").write_text(json.dumps(res, indent=1))
    for r in res["split_local_external"]:
        print("SPLIT", r["programme"], r["case"], "local", r["local_GTX980Ti_hours_with_overhead"], "external", r["external_L4_hours_with_overhead"])
    print(json.dumps(res["calibration"]))
    for r in res["programmes"]:
        print(r["programme"], r["device"], r["case"], "inference h", r["inference_hours"], "finetune h", r["finetune_hours"],
              "total h", r["gpu_hours_with_overhead"], "skipped", len(r["skipped_memory"]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
