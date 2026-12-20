"""Run the P-020 grid and write the evidence folder.

    python connect/sim/run_p020.py OUTPUT_DIR [--workers 4]
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import platform
import statistics
import subprocess
import sys
import time
from multiprocessing import Pool
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import endurance as E  # noqa: E402
import shared_sim as S  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
SEEDS = range(1, 21)
T19 = 2.093
AREAS = (("D1", 3.5), ("D2", 4.0))
HS = (4, 9)
CHS = ("1ch", "2ch", "Hch")
FAILS = (0.0, 0.25, 0.5)
DEMANDS = ("uniform", "hotspot")
N = 1000


def grid():
    for a, n in AREAS:
        for h in HS:
            for ch in CHS:
                for f in FAILS:
                    for d in DEMANDS:
                        for s in SEEDS:
                            yield S.SharedConfig(a, n, N, h, ch, f, d, s)


def _run(sc):
    t0 = time.perf_counter()
    out = S.simulate(sc)
    out["run_time_s"] = round(time.perf_counter() - t0, 3)
    return out


def ci(v):
    m = statistics.fmean(v)
    h = T19 * statistics.stdev(v) / math.sqrt(len(v)) if len(v) > 1 else float("nan")
    return m, m - h, m + h


def welch(a, b):
    ma, mb = statistics.fmean(a), statistics.fmean(b)
    va, vb = statistics.variance(a) / len(a), statistics.variance(b) / len(b)
    se = math.sqrt(va + vb)
    df = (va + vb) ** 2 / (va ** 2 / (len(a) - 1) + vb ** 2 / (len(b) - 1)) if se > 0 else len(a) + len(b) - 2
    t = 2.093 if df < 25 else 2.03                      # conservative critical values for df ~ 19-38
    d = mb - ma
    return d, d - t * se, d + t * se, df


def pct(t):
    return f"{100*t[0]:.1f} [{100*t[1]:.1f}, {100*t[2]:.1f}]"


def summary(rows, r2, fhp, endur):
    idx = {(r["area"], r["h"], r["channels"], r["fail"], r["demand"], r["seed"]): r for r in rows}
    V = lambda a, h, ch, f, d, k: [idx[(a, h, ch, f, d, s)][k] for s in SEEDS]  # noqa: E731
    L = ["# P-020 summary", "",
         "Means over 20 seeds with 95 % t-intervals [low, high], percent. N = 1,000 households, ASF3-C, power P1. A model.",
         f"R2 (same configuration twice identical): {r2}.", "",
         "| Area | H | Channels | Failed | Demand | M1 delivery 10 min | M2 receipts | M3 worst decile | M5 60 min | M7 no link | M1 min over seeds | max HP duty |",
         "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for a, _ in AREAS:
        for h in HS:
            for ch in CHS:
                for f in FAILS:
                    for d in DEMANDS:
                        m1 = V(a, h, ch, f, d, "delivery_10min")
                        L.append(f"| {a} | {h} | {ch} | {int(100*f)} % | {d} | {pct(ci(m1))} | {pct(ci(V(a,h,ch,f,d,'receipt_ratio')))} | "
                                 f"{pct(ci(V(a,h,ch,f,d,'worst_decile_delivery_10min')))} | {pct(ci(V(a,h,ch,f,d,'delivery_60min')))} | "
                                 f"{100*statistics.fmean(V(a,h,ch,f,d,'no_link_share')):.1f} | {100*min(m1):.1f} | "
                                 f"{100*statistics.fmean(V(a,h,ch,f,d,'max_help_point_duty_use')):.2f} % |")
    L += ["", "## Pre-registered hypotheses (§6)", ""]
    d1 = [x - y for x, y in zip(V("D1", 4, "1ch", 0.0, "uniform", "delivery_10min"), V("D1", 4, "Hch", 0.0, "uniform", "delivery_10min"))]
    c = ci(d1)
    L.append(f"- **H1** D1 H=4 uniform F=0: M1(1ch) − M1(Hch) {pct(c)} points; upper bound < 0: **{'supported' if c[2] < 0 else 'not supported'}**.")
    m2 = ci(V("D1", 4, "1ch", 0.0, "uniform", "receipt_ratio"))
    L.append(f"- **H2** D1 H=4 uniform F=0 1ch: M2 {pct(m2)}; lower bound < 80 %: **{'supported' if m2[1] < 0.80 else 'not supported'}**.")
    d3 = [x - y for x, y in zip(V("D1", 4, "1ch", 0.5, "uniform", "delivery_10min"), V("D1", 4, "1ch", 0.0, "uniform", "delivery_10min"))]
    c3 = ci(d3)
    L.append(f"- **H3** D1 H=4 1ch uniform: M1(F=0.5) − M1(F=0) {pct(c3)} points; upper bound < 0: **{'supported' if c3[2] < 0 else 'not supported'}**.")
    w = welch(V("D2", 9, "Hch", 0.0, "uniform", "delivery_10min"), V("D2", 9, "Hch", 0.0, "hotspot", "delivery_10min"))
    L.append(f"- **H4** D2 H=9 Hch F=0: M1(hotspot) − M1(uniform) {100*w[0]:.1f} [{100*w[1]:.1f}, {100*w[2]:.1f}] points (Welch, df {w[3]:.0f}); upper bound < 0: **{'supported' if w[2] < 0 else 'not supported'}**.")
    L.append("- **H5** (descriptive) share of households whose strongest help point is one false help point (no authentication), over seeds 1–20:")
    for k, v in fhp.items():
        L.append(f"  - {k}: mean {100*statistics.fmean(v):.1f} %, 95th percentile {100*sorted(v)[math.ceil(0.95*len(v))-1]:.1f} %, max {100*max(v):.1f} %")
    L += ["", "## Duration (P-020 §3.4; energy figures are assumptions, not measurements)", "",
          "Share running, Monte Carlo 10,000 draws:", ""]
    for k, v in endur["availability"].items():
        for s, x in v.items():
            L.append(f"- {k} {s}: 24 h {100*x[24]:.1f} %, 72 h {100*x[72]:.1f} %, 7 d {100*x[168]:.1f} %")
    L += ["", "Delivery estimate for D1, H = 4, 1ch, uniform (device share × simulated M1 at the failure level that covers the running share of help points):", "",
          "| Help point energy | Device | Hours | HP running | Devices running | F used | Delivery estimate [range] |", "|---|---|---|---|---|---|---|"]
    for r in endur["combined_D1_H4_1ch"]:
        de = "outside grid" if r["delivery_estimate"] is None else f"{100*r['delivery_estimate']:.1f} [{100*r['delivery_range'][0]:.1f}, {100*r['delivery_range'][1]:.1f}]"
        L.append(f"| {r['setup']} | {r['device']} | {r['hours']} | {100*r['hp_running']:.1f} % | {100*r['device_running']:.1f} % | {r['fail_level_used']} | {de} |")
    L += ["", "This is a model with stated assumptions. It is not evidence of a working PAI system, and the energy figures are not measurements."]
    return "\n".join(L) + "\n"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--workers", type=int, default=4)
    a = ap.parse_args()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    cfgs = list(grid())
    t0 = time.time()
    with Pool(a.workers) as p:
        rows = p.map(_run, cfgs, chunksize=2)
    # R2: rerun three configurations
    probe = [cfgs[0], cfgs[len(cfgs) // 2], cfgs[-1]]
    r2_same = all({k: v for k, v in _run(c).items() if k != "run_time_s"} ==
                  {k: v for k, v in rows[cfgs.index(c)].items() if k != "run_time_s"} for c in probe)
    fhp = {f"{ar} H={h}": [S.false_help_point_share(ar, n, N, h, s) for s in SEEDS] for ar, n in AREAS for h in HS}
    av = E.availability()
    idx = {(r["area"], r["h"], r["channels"], r["fail"], r["demand"], r["seed"]): r for r in rows}
    dbf = {f: ci([idx[("D1", 4, "1ch", f, "uniform", s)]["delivery_10min"] for s in SEEDS]) for f in FAILS}
    endur = {"availability": av, "combined_D1_H4_1ch": E.combine(av, dbf)}
    with open(out / "runs.jsonl", "w") as f:
        for r in rows:
            f.write(json.dumps(r, sort_keys=True) + "\n")
    (out / "false_help_point.json").write_text(json.dumps(fhp, indent=1) + "\n")
    (out / "endurance.json").write_text(json.dumps(endur, indent=1, default=str) + "\n")
    (out / "summary.md").write_text(summary(rows, "identical" if r2_same else "DIFFERENT", fhp, endur))
    code = {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(Path(__file__).parent.glob("*.py"))}
    try:
        commit = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()
    except Exception:  # noqa: BLE001
        commit = None
    env = {"python": sys.version, "platform": platform.platform(), "workers": a.workers, "git_head": commit,
           "code_sha256": code, "runs": len(rows), "wall_time_s": round(time.time() - t0, 1), "r2_identical": r2_same}
    (out / "environment.json").write_text(json.dumps(env, indent=2) + "\n")
    sums = [f"{hashlib.sha256((out / n).read_bytes()).hexdigest()}  {n}" for n in
            ("runs.jsonl", "summary.md", "false_help_point.json", "endurance.json")]
    (out / "SHA256SUMS").write_text("\n".join(sums) + "\n")
    print(f"{len(rows)} runs, R2 {r2_same}, {env['wall_time_s']} s")


if __name__ == "__main__":
    main()
