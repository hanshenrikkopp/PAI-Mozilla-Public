"""Run the P-009 grid and write the evidence folder.

    python connect/sim/run_p009.py OUTPUT_DIR [--workers 4]
"""

from __future__ import annotations

import argparse
import json
import platform
import statistics
import subprocess
import sys
import time
from multiprocessing import Pool
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import adaptive_sf as A  # noqa: E402

DENSITIES = ("D1", "D2")
NS = (2.7, 3.5, 4.0)
POWERS = ("P1", "P2")
SEEDS = range(1, 11)


def grid():
    for d in DENSITIES:
        for n in NS:
            for p in POWERS:
                for s in A.STRATEGIES:
                    for seed in SEEDS:
                        yield A.AdaptiveConfig(s, d, n, p, seed)


def _run(c):
    t0 = time.perf_counter()
    r = A.simulate(c)
    r["run_time_s"] = round(time.perf_counter() - t0, 3)
    return r


def m(rows, key):
    v = [r[key] for r in rows]
    return statistics.fmean(v), min(v), max(v)


def summary(rows) -> str:
    L = ["# P-009 summary", "", "Means over 10 seeds (min–max). Delivery is within 10 minutes.", "",
         "| Density | n | Power | Strategy | Delivery % | Receipts % | Help-point duty use % | Airtime s | SF7/8/9/10/11/12 (mean households) |",
         "|---|---|---|---|---|---|---|---|---|"]
    verdict = {s: {"match": 0, "beat": 0} for s in A.ADAPTIVE}
    detail = []
    for d in DENSITIES:
        for n in NS:
            for p in POWERS:
                cell = {s: [r for r in rows if (r["density"], r["n"], r["power"], r["strategy"]) == (d, n, p, s)]
                        for s in A.STRATEGIES}
                stats = {}
                for s in A.STRATEGIES:
                    rs = cell[s]
                    dm, dl, dh = m(rs, "delivery_10min")
                    rm, rl, rh = m(rs, "receipt_ratio")
                    hp = m(rs, "help_point_max_duty_use")[0]
                    air = m(rs, "airtime_total_s")[0]
                    sfc = "/".join(f"{statistics.fmean(r['sf_counts'][str(x)] for r in rs):.0f}" for x in A.SFS)
                    stats[s] = (dm, rm)
                    L.append(f"| {d} | {n} | {p} | {s} | {100*dm:.1f} ({100*dl:.0f}–{100*dh:.0f}) | "
                             f"{100*rm:.1f} ({100*rl:.0f}–{100*rh:.0f}) | {100*hp:.2f} | {air:.0f} | {sfc} |")
                best = sorted(A.FIXED, key=lambda s: (-stats[s][0], -stats[s][1], A.FIXED[s]))[0]
                bd, br = stats[best]
                for s in A.ADAPTIVE:
                    ad, ar = stats[s]
                    match = ad >= bd - 0.02 - 1e-12 and ar >= br - 0.02 - 1e-12
                    beat = match and (ad >= bd + 0.05 - 1e-12 or ar >= br + 0.05 - 1e-12)
                    verdict[s]["match"] += match
                    verdict[s]["beat"] += beat
                    detail.append(f"| {d} | {n} | {p} | {best} | {s} | {100*(ad-bd):+.1f} | {100*(ar-br):+.1f} | "
                                  f"{'yes' if match else 'no'} | {'yes' if beat else 'no'} |")
    L += ["", "## Rules 1 and 2 per cell (difference to the best fixed SF, percentage points)", "",
          "| Density | n | Power | Best fixed | Adaptive | Δ delivery | Δ receipts | Matches | Beats |",
          "|---|---|---|---|---|---|---|---|---|"] + detail
    L += ["", "## Rule 3: verdict", ""]
    for s in A.ADAPTIVE:
        v = verdict[s]
        L.append(f"- {s}: matches in {v['match']} of 12 cells, beats in {v['beat']} of 12.")
    ok = [s for s in A.ADAPTIVE if verdict[s]["match"] == 12]
    L.append("")
    L.append("Adaptive SF removes the need to choose an SF in advance: " +
             (f"yes ({', '.join(ok)})." if ok else "no (no margin matched in all 12 cells)."))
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
        rows = pool.map(_run, list(grid()), chunksize=4)
    with open(out / "runs.jsonl", "w", encoding="utf-8", newline="\n") as f:
        for r in rows:
            f.write(json.dumps(r, sort_keys=True) + "\n")
    (out / "summary.md").write_text(summary(rows), encoding="utf-8", newline="\n")
    commit = subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
    dirty = subprocess.run(["git", "status", "--porcelain", "connect"], capture_output=True, text=True).stdout
    env = {"protocol": "P-009 v1.0", "commit": commit, "connect_dir_clean": dirty == "",
           "python": sys.version, "platform": platform.platform(), "workers": args.workers,
           "started_utc": started, "wall_time_s": round(time.perf_counter() - t0, 1), "runs": len(rows)}
    (out / "environment.json").write_text(json.dumps(env, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(env, indent=2))


if __name__ == "__main__":
    main()
