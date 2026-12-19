"""P-014 steps 2-4: pair-hours, success fractions, SNR shares and hypotheses.

Reads the raw files written by p014_fetch.py and writes aggregates only.
Call signs are replaced by integers in memory and never written out.
Standard library only.
"""
import csv, json, math, os, random, statistics, sys, time
from collections import defaultdict

BANDS = {3: "80m", 5: "60m", 7: "40m", 10: "30m", 1: "160m"}
DCLASS = [("d1", 30, 150), ("d2", 150, 300), ("d3", 300, 500)]
SEASON = {12: "winter", 1: "winter", 2: "winter", 3: "spring", 4: "spring", 5: "spring",
          6: "summer", 7: "summer", 8: "summer", 9: "autumn", 10: "autumn", 11: "autumn"}
MIN_PH, MIN_PAIRS, NBOOT = 30, 5, 1000

def haversine_km(a, b):
    la1, lo1, la2, lo2 = map(math.radians, (a[0], a[1], b[0], b[1]))
    h = (math.sin((la2 - la1) / 2) ** 2 +
         math.cos(la1) * math.cos(la2) * math.sin((lo2 - lo1) / 2) ** 2)
    return 2 * 6371.0 * math.asin(math.sqrt(h))

def dclass(d):
    for name, lo, hi in DCLASS:
        if lo <= d < hi:
            return name
    return None

def read_active(path, ids):
    act = defaultdict(dict)              # hour -> {station_id: (lat, lon)}
    with open(path) as f:
        for line in f:
            h, s, lat, lon = line.rstrip("\n").split("\t")
            act[int(h)][ids.setdefault(s, len(ids))] = (float(lat), float(lon))
    return act

def read_spots(path, ids):
    sp = defaultdict(list)               # (hour, tx, rx) -> [snr, ...]
    with open(path) as f:
        for line in f:
            h, t, r, snr = line.rstrip("\n").split("\t")
            sp[(int(h), ids.setdefault(t, len(ids)), ids.setdefault(r, len(ids)))].append(int(snr))
    return sp

def pair_hours(tx_act, rx_act, spots):
    """Yield (hour, tx, rx, distance_class, success, snrs) for every pair-hour (protocol §3)."""
    for h, txs in tx_act.items():
        rxs = rx_act.get(h)
        if not rxs:
            continue
        for t, pt in txs.items():
            for r, pr in rxs.items():
                if t == r:
                    continue
                c = dclass(haversine_km(pt, pr))
                if c is None:
                    continue
                s = spots.get((h, t, r))
                yield h, t, r, c, bool(s), s or []

def cluster_ci(per_pair, rng):
    """95 % percentile interval, resampling pairs. per_pair: list of (successes, n)."""
    k = len(per_pair)
    est = []
    for _ in range(NBOOT):
        smp = rng.choices(per_pair, k=k)
        n = sum(x[1] for x in smp)
        est.append(sum(x[0] for x in smp) / n)
    est.sort()
    return est[int(0.025 * NBOOT)], est[int(0.975 * NBOOT) - 1]

def analyse(raw="/tmp/p014_raw", out="."):
    ids = {}
    cells = defaultdict(lambda: defaultdict(lambda: [0, 0]))   # cell -> pair -> [succ, n]
    snr = defaultdict(list)                                     # (band, d, season, block) -> snrs
    files = sorted(os.listdir(raw))
    for band in BANDS:
        months = sorted({f.split("_")[1] for f in files if f.startswith(f"b{band}_")})
        for ym in months:
            p = lambda k: os.path.join(raw, f"b{band}_{ym}_{k}.tsv")
            tx_act, rx_act = read_active(p("tx"), ids), read_active(p("rx"), ids)
            spots = read_spots(p("spots"), ids)
            for h, t, r, c, ok, s in pair_hours(tx_act, rx_act, spots):
                tm = time.gmtime(h)
                season, hod = SEASON[tm.tm_mon], tm.tm_hour
                acc = cells[(band, c, season, hod)][(t, r)]
                acc[0] += ok
                acc[1] += 1
                if ok:
                    snr[(band, c, season, hod // 3)].extend(s)
    rng = random.Random(1)
    rows = []
    for key in sorted(cells):
        band, c, season, hod = key
        per_pair = list(cells[key].values())
        n = sum(x[1] for x in per_pair)
        k = sum(x[0] for x in per_pair)
        row = {"band": BANDS[band], "dist": c, "season": season, "hour_utc": hod,
               "pairs": len(per_pair), "pair_hours": n, "successes": k,
               "fraction": round(k / n, 4) if n else None, "ci_lo": None, "ci_hi": None,
               "enough": n >= MIN_PH and len(per_pair) >= MIN_PAIRS}
        if row["enough"]:
            lo, hi = cluster_ci(per_pair, rng)
            row["ci_lo"], row["ci_hi"] = round(lo, 4), round(hi, 4)
        rows.append(row)
    snr_rows = []
    for key in sorted(snr):
        band, c, season, blk = key
        v = snr[key]
        snr_rows.append({"band": BANDS[band], "dist": c, "season": season,
                         "block_utc": f"{blk*3:02d}-{blk*3+2:02d}", "spots": len(v),
                         "median_snr": statistics.median(v),
                         "share_ge_-10": round(sum(x >= -10 for x in v) / len(v), 4),
                         "share_ge_0": round(sum(x >= 0 for x in v) / len(v), 4)})
    write_csv(os.path.join(out, "success_by_hour.csv"), rows)
    write_csv(os.path.join(out, "snr_by_block.csv"), snr_rows)
    summary = {"hypotheses": hypotheses(rows), "stations": len(ids),
               "pair_hours_total": sum(r["pair_hours"] for r in rows),
               "cells": len(rows), "cells_enough": sum(r["enough"] for r in rows)}
    with open(os.path.join(out, "summary.json"), "w") as f:
        json.dump(summary, f, indent=1, sort_keys=True)
    return rows, summary

def write_csv(path, rows):
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)

def _get(rows, band, d, season, hod):
    for r in rows:
        if (r["band"], r["dist"], r["season"], r["hour_utc"]) == (band, d, season, hod):
            return r if r["enough"] else None
    return None

def hypotheses(rows):
    res = {}
    # H1: winter night 00-05, 80 m > 40 m for d1 and d2
    h1 = {}
    for d in ("d1", "d2"):
        higher = sep = testable = 0
        for hod in range(6):
            a, b = _get(rows, "80m", d, "winter", hod), _get(rows, "40m", d, "winter", hod)
            if not a or not b:
                continue
            testable += 1
            higher += a["fraction"] > b["fraction"]
            sep += a["ci_lo"] > b["ci_hi"]
        h1[d] = {"hours_testable": testable, "hours_80m_higher": higher, "hours_separated": sep}
    if all(h1[d]["hours_testable"] == 6 for d in h1):
        ok = all(h1[d]["hours_80m_higher"] >= 5 and h1[d]["hours_separated"] >= 3 for d in h1)
        h1["verdict"] = "supported" if ok else "not supported"
    else:
        h1["verdict"] = "not testable"
    res["H1"] = h1
    # H2: summer 10-14, 40 m >= 80 m for d2
    ge = testable = 0
    for hod in range(10, 15):
        a, b = _get(rows, "40m", "d2", "summer", hod), _get(rows, "80m", "d2", "summer", hod)
        if not a or not b:
            continue
        testable += 1
        ge += a["fraction"] >= b["fraction"]
    res["H2"] = {"hours_testable": testable, "hours_40m_ge_80m": ge,
                 "verdict": ("not testable" if testable < 5 else
                             "supported" if ge >= 4 else "not supported")}
    # H3: does any band reach >= 0.9 at every hour for d1 in every season?
    h3 = {}
    for band in ("80m", "60m", "40m", "30m"):
        per_season = {}
        for season in ("winter", "spring", "summer", "autumn"):
            vals = [_get(rows, band, "d1", season, h) for h in range(24)]
            if any(v is None for v in vals):
                per_season[season] = "not testable"
            else:
                per_season[season] = min(v["fraction"] for v in vals)
        h3[band] = per_season
    full = [b for b, s in h3.items() if all(isinstance(v, float) and v >= 0.9 for v in s.values())]
    testable_bands = [b for b, s in h3.items() if all(isinstance(v, float) for v in s.values())]
    h3["bands_meeting_0.9_all_hours_all_seasons"] = full
    h3["verdict"] = ("not supported (band found)" if full else
                     "supported" if testable_bands else "not testable")
    h3["note"] = "Min fraction over 24 hours per season for d1; 'not testable' if any hour has too few data."
    res["H3"] = h3
    return res

if __name__ == "__main__":
    analyse(*sys.argv[1:])
