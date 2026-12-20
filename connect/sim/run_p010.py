"""Run the P-010 grid and write the evidence folder.

    python connect/sim/run_p010.py OUTPUT_DIR [--workers 4]
"""

from __future__ import annotations

import argparse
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
import collective_sim as C  # noqa: E402

DENSITIES = ("D1", "D2")
NS = (3.5, 4.0)
SEEDS = range(1, 31)
T29 = 2.045


def grid():
    # largest populations first, so the pool finishes evenly
    for hh in sorted(C.SIZES, reverse=True):
        for d in DENSITIES:
            for n in NS:
                for s in C.STRATEGIES:
                    for seed in SEEDS:
                        yield C.CollectiveConfig(s, d, n, hh, seed)


def _run(c):
    t0 = time.perf_counter()
    r = C.simulate(c)
    r["run_time_s"] = round(time.perf_counter() - t0, 3)
    return r


def ci(values):
    m = statistics.fmean(values)
    h = T29 * statistics.stdev(values) / math.sqrt(len(values))
    return m, m - h, m + h


def fmt(t):
    return f"{100*t[0]:.1f} [{100*t[1]:.1f}, {100*t[2]:.1f}]"


def summary(rows) -> str:
    idx = {(r["density"], r["n"], r["households"], r["strategy"], r["seed"]): r for r in rows}
    L = ["# P-010 summary", "",
         "Means over 30 seeds with 95 % t-intervals [low, high], in percent. Power P1.", "",
         "| Density | n | Households | Strategy | Delivery | Receipts | Help-point duty use (mean) | Pending at end (mean) | Collective receipts (mean entries) |",
         "|---|---|---|---|---|---|---|---|---|"]
    rule1, holds = [], {}
    for d in DENSITIES:
        for n in NS:
            for hh in C.SIZES:
                for s in C.STRATEGIES:
                    rs = [idx[(d, n, hh, s, seed)] for seed in SEEDS]
                    dl = ci([r["delivery_10min"] for r in rs])
                    rc = ci([r["receipt_ratio"] for r in rs])
                    holds[(d, n, hh, s)] = dl[0] >= 0.8 and rc[0] >= 0.8
                    hp = statistics.fmean(r["help_point_max_duty_use"] for r in rs)
                    pe = statistics.fmean(r["pending_at_end"] for r in rs)
                    cr = statistics.fmean(r["collective_receipts"] for r in rs)
                    me = statistics.fmean(r["mean_entries"] for r in rs)
                    L.append(f"| {d} | {n} | {hh} | {s} | {fmt(dl)} | {fmt(rc)} | {100*hp:.2f} % | {pe:.0f} | "
                             + (f"{cr:.0f} ({me:.1f})" if s.endswith("-C") else "–") + " |")
                for base in ("SF9", "ASF3"):
                    dd = [idx[(d, n, hh, base + "-C", sd)]["delivery_10min"] - idx[(d, n, hh, base, sd)]["delivery_10min"] for sd in SEEDS]
                    dr = [idx[(d, n, hh, base + "-C", sd)]["receipt_ratio"] - idx[(d, n, hh, base, sd)]["receipt_ratio"] for sd in SEEDS]
                    cd, cr_ = ci(dd), ci(dr)
                    helps = cr_[0] >= 0.05 - 1e-12 and cr_[1] > 0 and cd[0] >= -0.02 - 1e-12
                    rule1.append(f"| {d} | {n} | {hh} | {base} | {100*cd[0]:+.1f} [{100*cd[1]:+.1f}, {100*cd[2]:+.1f}] | "
                                 f"{100*cr_[0]:+.1f} [{100*cr_[1]:+.1f}, {100*cr_[2]:+.1f}] | {'yes' if helps else 'no'} |")
    L += ["", "## Rule 1: collective minus individual receipts (paired by seed, points, 95 % interval)", "",
          "| Density | n | Households | Base | Δ delivery | Δ receipts | Helps |", "|---|---|---|---|---|---|---|"] + rule1
    L += ["", "## Rule 2: largest N at which a strategy holds (mean delivery and receipts ≥ 80 %)", "",
          "| Density | n | " + " | ".join(C.STRATEGIES) + " |", "|---|---|" + "---|" * len(C.STRATEGIES)]
    for d in DENSITIES:
        for n in NS:
            cells = []
            for s in C.STRATEGIES:
                ok = [hh for hh in C.SIZES if holds[(d, n, hh, s)]]
                cells.append(str(max(ok)) if ok else "none")
            L.append(f"| {d} | {n} | " + " | ".join(cells) + " |")
    return "\n".join(L) + "\n"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--workers", type=int, default=4)
    args = ap.parse_args()
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    started = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    t0 = time.perf_counter()
    with Pool(args.workers) as pool:
        rows = pool.map(_run, list(grid()), chunksize=2)
    with open(out / "runs.jsonl", "w", encoding="utf-8", newline="\n") as f:
        for r in rows:
            f.write(json.dumps(r, sort_keys=True) + "\n")
    (out / "summary.md").write_text(summary(rows), encoding="utf-8", newline="\n")
    commit = subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
    dirty = subprocess.run(["git", "status", "--porcelain", "connect"], capture_output=True, text=True).stdout
    env = {"protocol": "P-010 v1.0", "commit": commit, "connect_dir_clean": dirty == "",
           "python": sys.version, "platform": platform.platform(), "workers": args.workers,
           "started_utc": started, "wall_time_s": round(time.perf_counter() - t0, 1), "runs": len(rows)}
    (out / "environment.json").write_text(json.dumps(env, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(env, indent=2))


if __name__ == "__main__":
    main()
