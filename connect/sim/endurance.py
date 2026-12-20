"""Energy and availability over 24 h, 72 h and 7 days of outage (protocol P-020 §3.4).

Monte Carlo over stated assumptions. Nothing here is measured and no product is
implied. Standard library only. Deterministic (seed 2020).
"""

from __future__ import annotations

import math
import random

HOURS = (24, 72, 168)
DRAWS = 10_000
SEED = 2020

# ASSUMPTIONS (P-020 §3.4), as (low, high) for uniform draws
HP_LOAD_W = (3.0, 8.0)
USABLE = (0.80, 0.95)
SOLAR_WH_PER_DAY_WINTER = (10.0, 60.0)       # 100 W panel, Danish winter
HP_FAILURE_PER_DAY = (0.01, 0.05)
SETUPS = {"E1_100Wh": (100.0, False), "E2_1280Wh": (1280.0, False), "E3_1280Wh_solar100W": (1280.0, True)}
PHONE_WH = (12.0, 20.0)
PHONE_USE_W = {"active": (0.5, 2.0), "saver": (0.05, 0.3)}   # "saver" added by amendment 1
POWERBANK_WH = 37.0 * 0.8


def help_point_running(setup: str, hours: float, g: random.Random) -> bool:
    cap, solar = SETUPS[setup]
    load = g.uniform(*HP_LOAD_W)
    energy = cap * g.uniform(*USABLE)
    if solar:
        energy += g.uniform(*SOLAR_WH_PER_DAY_WINTER) * hours / 24      # daily yield, spread evenly (optimistic)
    battery_ok = energy >= load * hours
    hazard = g.uniform(*HP_FAILURE_PER_DAY)
    survives = g.random() < math.exp(-hazard * hours / 24)
    return battery_ok and survives


def device_running(hours: float, powerbank: bool, g: random.Random, profile: str = "active") -> bool:
    e = g.uniform(*PHONE_WH) + (POWERBANK_WH if powerbank else 0.0)
    return e >= g.uniform(*PHONE_USE_W[profile]) * hours


def availability() -> dict:
    g = random.Random(SEED)
    out = {"help_points": {}, "devices": {}}
    for s in SETUPS:
        out["help_points"][s] = {h: sum(help_point_running(s, h, g) for _ in range(DRAWS)) / DRAWS for h in HOURS}
    for prof in ("active", "saver"):
        for pb in (False, True):
            out["devices"][f"phone{'+powerbank' if pb else ''} ({prof})"] = {
                h: sum(device_running(h, pb, g, prof) for _ in range(DRAWS)) / DRAWS for h in HOURS}
    return out


def nearest_fail_level(running_share: float) -> float:
    """Map a share of running help points to the simulated failure level F in {0, 0.25, 0.5} (conservative side)."""
    failed = 1 - running_share
    for f in (0.0, 0.25, 0.5):
        if failed <= f + 1e-9:
            return f
    return float("nan")                          # more than half failed: outside the simulated grid


def combine(avail: dict, delivery_by_fail: dict) -> list[dict]:
    """delivery_by_fail: {F: (mean, low, high)} for one configuration. Returns rows per setup, device, hour."""
    rows = []
    for s, hp in avail["help_points"].items():
        for dev, dv in avail["devices"].items():
            for h in HOURS:
                f = nearest_fail_level(hp[h])
                if math.isnan(f):
                    rows.append({"setup": s, "device": dev, "hours": h, "hp_running": hp[h], "device_running": dv[h],
                                 "fail_level_used": None, "delivery_estimate": None,
                                 "note": "more than half of help points down: outside simulated grid"})
                    continue
                m, lo, hi = delivery_by_fail[f]
                rows.append({"setup": s, "device": dev, "hours": h, "hp_running": round(hp[h], 3),
                             "device_running": round(dv[h], 3), "fail_level_used": f,
                             "delivery_estimate": round(dv[h] * m, 3),
                             "delivery_range": (round(dv[h] * lo, 3), round(dv[h] * hi, 3))})
    return rows


if __name__ == "__main__":
    a = availability()
    for k, v in a.items():
        for s, x in v.items():
            print(k, s, {h: round(p, 3) for h, p in x.items()})
