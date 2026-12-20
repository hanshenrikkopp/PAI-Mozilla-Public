"""Several help points, each serving one square cell (protocol P-017).

Splits the area into H equal square cells with one help point at each centre and
runs one P-010 CollectiveSimulation per cell (code frozen at 911eea7; nothing in
lora_sim, adaptive_sf or collective_sim is changed). Cells are assumed to be on
separate, non-interfering channels. Standard library only.
This is a model. Its results are not range figures for real radios.
"""

from __future__ import annotations

import math
import sys
from dataclasses import dataclass
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import collective_sim as C  # noqa: E402
import lora_sim as L  # noqa: E402
from lora_sim import HELP  # noqa: E402

AREAS = {"D1": 1000.0, "D2": 3000.0, "D3": 10000.0}
HS = (1, 4, 9)
WORST_SHARE = 0.10
WINDOW_S = 600.0


@dataclass(frozen=True)
class MultiConfig:
    strategy: str
    area: str
    n: float
    households: int
    h: int
    seed: int
    power: str = "P1"


def cell_counts(households: int, h: int) -> list[int]:
    base, extra = divmod(households, h)
    return [base + (1 if c < extra else 0) for c in range(h)]


def cell_seed(seed: int, h: int, c: int) -> int:
    return seed if h == 1 else seed * 1000 + c


def _density_for(area: str, h: int, count: int) -> str:
    """Density name such that collective_sim.density_key(name, count) is registered."""
    side = AREAS[area] / math.isqrt(h)
    if h == 1 and area in C.SIDES:
        return area                      # same key as P-010, e.g. D1x1000
    name = f"{area}H{h}"
    key = C.density_key(name, count)
    L.DENSITY.setdefault(key, (count, side))
    if L.DENSITY[key] != (count, side):
        raise ValueError(f"density key collision: {key}")
    return name


def cell_configs(mc: MultiConfig) -> list[C.CollectiveConfig]:
    if math.isqrt(mc.h) ** 2 != mc.h:
        raise ValueError("h must be a square number")
    return [C.CollectiveConfig(mc.strategy, _density_for(mc.area, mc.h, cnt), mc.n, cnt,
                               cell_seed(mc.seed, mc.h, c), mc.power)
            for c, cnt in enumerate(cell_counts(mc.households, mc.h))]


def run_cell(cc: C.CollectiveConfig) -> tuple[dict, list[tuple]]:
    sim = C.CollectiveSimulation(cc)
    res = sim.run()
    hx, hy = sim.pos[HELP]
    rows = []
    for h in range(1, sim.n_nodes):
        x, y = sim.pos[h]
        d = math.hypot(x - hx, y - hy)
        t = sim.stats.delivered_at.get(h)
        delay = None if t is None else t - sim.stats.sent_at[h]
        rows.append((round(d, 3),
                     int(delay is not None and delay <= WINDOW_S),
                     int(delay is not None),
                     int(h in sim.stats.receipt_at),
                     int(sim.rx[h][HELP] < L.SENSITIVITY_DBM[sim.node_sf[h]]),
                     sim.node_sf[h]))
    return res, rows


def worst_share_delivery(rows: list[tuple], share: float = WORST_SHARE) -> float:
    """Delivery within 10 min among the `share` of households farthest from their help point.
    rows: (cell, index, distance, d10, ...). Ties broken by (cell, index)."""
    k = max(1, math.ceil(share * len(rows)))
    far = sorted(rows, key=lambda r: (-r[2], r[0], r[1]))[:k]
    return sum(r[3] for r in far) / k


def simulate(mc: MultiConfig) -> tuple[dict, list[tuple]]:
    hh_rows, cells = [], []
    for c, cc in enumerate(cell_configs(mc)):
        res, rows = run_cell(cc)
        cells.append(res)
        hh_rows += [(c, i) + r for i, r in enumerate(rows)]
    n = len(hh_rows)
    d10 = sum(r[3] for r in hh_rows) / n
    out = {
        "strategy": mc.strategy, "area": mc.area, "n": mc.n, "households": mc.households,
        "h": mc.h, "seed": mc.seed, "power": mc.power,
        "delivery_10min": d10,
        "delivery_60min": sum(r[4] for r in hh_rows) / n,
        "receipt_ratio": sum(r[5] for r in hh_rows) / n,
        "worst_decile_delivery_10min": worst_share_delivery(hh_rows),
        "no_link_share": sum(r[6] for r in hh_rows) / n,
        "max_help_point_duty_use": max(c["help_point_max_duty_use"] for c in cells),
        "pending_at_end": sum(c["pending_at_end"] for c in cells),
        "cell_delivery_10min": [c["delivery_10min"] for c in cells],
        "cell_receipt_ratio": [c["receipt_ratio"] for c in cells],
        "cell_seeds": [cell_seed(mc.seed, mc.h, c) for c in range(mc.h)],
    }
    out["equity_gap"] = out["delivery_10min"] - out["worst_decile_delivery_10min"]
    return out, hh_rows
