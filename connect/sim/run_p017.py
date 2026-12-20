"""Run the P-017 grid and write the evidence folder.

    python connect/sim/run_p017.py OUTPUT_DIR [--workers 4]
"""

from __future__ import annotations

import argparse
import gzip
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
import multi_help as M  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
P010 = ROOT / "evidence/sim/P-010/2026-12-19_run1/runs.jsonl"
SEEDS = range(1, 31)
T29 = 2.045
STRATS = ("SF9-C", "ASF3-C")
GRID_A = [(a, n, 1000) for a in ("D1", "D2") for n in (3.5, 4.0)]
GRID_B = [("D3", n, 300) for n in (3.0, 3.5)]


def grid():
    for a, n, hh in GRID_A + GRID_B:
        for h in M.HS:
            for s in STRATS:
                for seed in SEEDS:
                    yield M.MultiConfig(s, a, n, hh, h, seed)


def _run(mc):
    t0 = time.perf_counter()
    out, rows = M.simulate(mc)
    out["run_time_s"] = round(time.perf_counter() - t0, 3)
    return out, rows


def ci(v):
    m = statistics.fmean(v)
    h = T29 * statistics.stdev(v) / math.sqrt(len(v))
    return m, m - h, m + h


def pct(t):
    return f"{100*t[0]:.1f} [{100*t[1]:.1f}, {100*t[2]:.1f}]"


def q05(v):
    s = sorted(v)
    return s[max(0, math.ceil(0.05 * len(s)) - 1)]


def r1_check(rows):
    ref = {}
    for line in P010.read_text().splitlines():
        r = json.loads(line)
        ref[(r["density"], r["n"], r["households"], r["strategy"], r["seed"])] = r
    bad, n = [], 0
    for r in rows:
        if r["h"] == 1 and r["area"] in ("D1", "D2"):
            k = (r["area"], r["n"], r["households"], r["strategy"], r["seed"])
            n += 1
            for f in ("delivery_10min", "delivery_60min", "receipt_ratio"):
                if r[f] != ref[k][f]:
                    bad.append((k, f, r[f], ref[k][f]))
    return n, bad


def summary(rows, r1):
    idx = {(r["area"], r["n"], r["households"], r["h"], r["strategy"], r["seed"]): r for r in rows}
    S = lambda a, n, hh, h, s, f: [idx[(a, n, hh, h, s, sd)][f] for sd in SEEDS]  # noqa: E731
    L = ["# P-017 summary", "",
         "Means over 30 seeds with 95 % t-intervals [low, high], in percent. Power P1. Separate channel per help point (optimistic).",
         f"R1 (H = 1 reproduces P-010): {r1[0]} runs compared, {len(r1[1])} differences.", "",
         "| Area | n | N | H | Strategy | M1 delivery 10 min | M2 receipts | M3 worst-decile delivery | M4 gap (points) | M5 delivery 60 min | M7 no link | M1 5th pct / min over seeds | M6 max HP duty (mean) |",
         "|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for a, n, hh in GRID_A + GRID_B:
        for s in STRATS:
            for h in M.HS:
                m1 = S(a, n, hh, h, s, "delivery_10min")
                L.append(f"| {a} | {n} | {hh} | {h} | {s} | {pct(ci(m1))} | {pct(ci(S(a,n,hh,h,s,'receipt_ratio')))} | "
                         f"{pct(ci(S(a,n,hh,h,s,'worst_decile_delivery_10min')))} | {pct(ci(S(a,n,hh,h,s,'equity_gap')))} | "
                         f"{pct(ci(S(a,n,hh,h,s,'delivery_60min')))} | {100*statistics.fmean(S(a,n,hh,h,s,'no_link_share')):.1f} | "
                         f"{100*q05(m1):.1f} / {100*min(m1):.1f} | {100*statistics.fmean(S(a,n,hh,h,s,'max_help_point_duty_use')):.2f} % |")
    L += ["", "## Paired differences against H = 1 (same seed), points, 95 % t-interval", "",
          "| Area | n | Strategy | H | ΔM1 | ΔM2 | ΔM4 gap |", "|---|---|---|---|---|---|---|"]
    for a, n, hh in GRID_A + GRID_B:
        for s in STRATS:
            for h in (4, 9):
                d = {f: [x - y for x, y in zip(S(a, n, hh, h, s, f), S(a, n, hh, 1, s, f))]
                     for f in ("delivery_10min", "receipt_ratio", "equity_gap")}
                L.append(f"| {a} | {n} | {s} | {h} | " + " | ".join(pct(ci(d[f])) for f in d) + " |")
    # hypotheses
    L += ["", "## Pre-registered hypotheses (§5)", ""]
    m1 = ci(S("D1", 3.5, 1000, 4, "ASF3-C", "delivery_10min"))
    m2 = ci(S("D1", 3.5, 1000, 4, "ASF3-C", "receipt_ratio"))
    h1 = m1[1] >= 0.95 and m2[1] >= 0.80
    L.append(f"- **H1** D1 n=3.5 N=1000 ASF3-C H=4: M1 {pct(m1)}, M2 {pct(m2)}. Lower bounds ≥ 95 % and ≥ 80 %: **{'supported' if h1 else 'not supported'}**.")
    g1 = ci(S("D2", 4.0, 1000, 1, "ASF3-C", "equity_gap"))
    dg = ci([x - y for x, y in zip(S("D2", 4.0, 1000, 4, "ASF3-C", "equity_gap"), S("D2", 4.0, 1000, 1, "ASF3-C", "equity_gap"))])
    L.append(f"- **H2a** D2 n=4.0 ASF3-C H=1 gap {pct(g1)}; lower bound ≥ 20 points: **{'supported' if g1[1] >= 0.20 else 'not supported'}**.")
    L.append(f"- **H2b** gap(H=4) − gap(H=1) {pct(dg)}; upper bound < 0: **{'supported' if dg[2] < 0 else 'not supported'}**.")
    a1 = ci(S("D3", 3.5, 300, 1, "ASF3-C", "delivery_10min"))
    a9 = ci(S("D3", 3.5, 300, 9, "ASF3-C", "delivery_10min"))
    L.append(f"- **H3a** D3 n=3.5 ASF3-C H=1 M1 {pct(a1)}; upper bound < 50 %: **{'supported' if a1[2] < 0.50 else 'not supported'}**.")
    L.append(f"- **H3b** D3 n=3.5 ASF3-C H=9 M1 {pct(a9)}; lower bound ≥ 80 %: **{'supported' if a9[1] >= 0.80 else 'not supported'}**.")
    gaps = sorted(((statistics.fmean(S(a, n, hh, 1, "ASF3-C", "equity_gap")), a, n) for a, n, hh in GRID_A + GRID_B), reverse=True)
    L.append("- **H4** (descriptive) gap at H = 1, ASF3-C, largest first: " + "; ".join(f"{a} n={n}: {100*g:.1f}" for g, a, n in gaps) + ".")
    L += ["", "This is a model with separate channels per help point, ideal placement and no terrain. It is not evidence of a working PAI system."]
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
        res = p.map(_run, cfgs, chunksize=1)
    rows = [r for r, _ in res]
    r1 = r1_check(rows)
    with open(out / "runs.jsonl", "w") as f:
        for r in rows:
            f.write(json.dumps(r, sort_keys=True) + "\n")
    with gzip.GzipFile(out / "households.csv.gz", "wb", mtime=0) as g:
        g.write(b"strategy,area,n,households,h,seed,cell,index,distance_m,delivered_10min,delivered_60min,receipt,no_link,sf\n")
        for (r, hh) in res:
            for x in hh:
                g.write((f"{r['strategy']},{r['area']},{r['n']},{r['households']},{r['h']},{r['seed']},"
                         + ",".join(str(v) for v in x) + "\n").encode())
    (out / "summary.md").write_text(summary(rows, r1))
    code = {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(Path(__file__).parent.glob("*.py"))}
    try:
        commit = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()
    except Exception:  # noqa: BLE001
        commit = None
    env = {"python": sys.version, "platform": platform.platform(), "workers": a.workers,
           "git_head": commit, "code_sha256": code, "runs": len(rows),
           "wall_time_s": round(time.time() - t0, 1), "r1_compared": r1[0], "r1_differences": r1[1]}
    (out / "environment.json").write_text(json.dumps(env, indent=2) + "\n")
    sums = [f"{hashlib.sha256((out / n).read_bytes()).hexdigest()}  {n}" for n in ("runs.jsonl", "households.csv.gz", "summary.md")]
    (out / "SHA256SUMS").write_text("\n".join(sums) + "\n")
    print(f"{len(rows)} runs, R1 {r1[0]} compared, {len(r1[1])} differences, {env['wall_time_s']} s")


if __name__ == "__main__":
    main()
