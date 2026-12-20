"""Several help points in one simulation, on shared or reused channels (protocol P-020).

Extends collective_sim.CollectiveSimulation (P-010, frozen at 911eea7) by
subclassing; no frozen file is edited. Nodes 0 .. H-1 are help points at the
centres of a sqrt(H) x sqrt(H) grid; households are nodes H .. H+N-1 and
associate with the working help point they receive strongest. Transmissions
interfere only on the same channel and the same SF. A failed help point neither
sends nor receives. Standard library only. Deterministic for a given seed.

With H = 1, one channel, no failures and uniform demand this is exactly the
P-010 simulation (check R1 in P-020).

This is a model. Its results are not range figures for real radios.
"""

from __future__ import annotations

import heapq
import math
import random
import sys
from dataclasses import dataclass
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import adaptive_sf as A  # noqa: E402
import collective_sim as C  # noqa: E402
import lora_sim as L  # noqa: E402
from lora_sim import Packet, Tx  # noqa: E402

AREAS = {"D1": 1000.0, "D2": 3000.0}
WINDOW_S = 600.0
WORST_SHARE = 0.10


@dataclass(frozen=True)
class SharedConfig:
    area: str
    n: float
    households: int
    h: int
    channels: str        # "1ch", "2ch" or "Hch"
    fail: float          # share of help points out of service
    demand: str          # "uniform" or "hotspot"
    seed: int
    strategy: str = "ASF3-C"
    power: str = "P1"


def _density_name(area: str, h: int, count: int) -> str:
    """Density name whose collective_sim.density_key(name, count) is registered as (count, side)."""
    name = f"{area}S{h}"
    key = C.density_key(name, count)
    L.DENSITY.setdefault(key, (count, AREAS[area]))
    if L.DENSITY[key] != (count, AREAS[area]):
        raise ValueError(f"density key collision: {key}")
    return name


class SharedSimulation(C.CollectiveSimulation):
    def __init__(self, sc: SharedConfig):
        self.sc = sc
        H, N, S = sc.h, sc.households, AREAS[sc.area]
        if math.isqrt(H) ** 2 != H:
            raise ValueError("h must be a square number")
        if H == 1 and N in C.SIZES and sc.area in C.SIDES:
            dens = sc.area                                  # same key as P-010: R1 reproduces P-010
        else:
            dens = _density_name(sc.area, H, N + H - 1)
        super().__init__(C.CollectiveConfig(sc.strategy, dens, sc.n, N + H - 1, sc.seed, sc.power))
        self.H = H
        k = math.isqrt(H)
        cell = S / k
        changed = False
        if H > 1:
            for i in range(H):
                r, c = divmod(i, k)
                self.pos[i] = ((c + 0.5) * cell, (r + 0.5) * cell)
            changed = True
        if sc.demand == "hotspot":
            g = random.Random(sc.seed * 7919 + 17)
            cx, cy = g.uniform(S / 4, 3 * S / 4), g.uniform(S / 4, 3 * S / 4)
            rad = S / 6
            for j in range(H, H + N):
                if (j - H) % 2 == 1:
                    a, d = g.uniform(0, 2 * math.pi), rad * math.sqrt(g.random())
                    self.pos[j] = (min(S, max(0.0, cx + d * math.cos(a))), min(S, max(0.0, cy + d * math.sin(a))))
            changed = True
        elif sc.demand != "uniform":
            raise ValueError(sc.demand)
        if changed:
            self.rx = self._rx_matrix()                     # continues the simulation's own RNG stream
        # failures
        n_fail = min(H - 1, round(sc.fail * H))
        g = random.Random(sc.seed * 104729 + 3)
        self.failed = set(g.sample(range(H), n_fail)) if n_fail else set()
        self.working = [i for i in range(H) if i not in self.failed]
        # association and SF
        self.assoc = [None] * self.n_nodes
        for h in range(H, self.n_nodes):
            self.assoc[h] = max(self.working, key=lambda i: (self.rx[h][i], -i))
        m = A.ADAPTIVE[self.ac.strategy] if self.ac.strategy in A.ADAPTIVE else None
        for h in range(H, self.n_nodes):
            p = self.rx[h][self.assoc[h]]
            self.node_sf[h] = A.choose_sf(p, m) if m is not None else A.FIXED[self.ac.strategy]
        for i in range(H):
            self.node_sf[i] = 12
        # channels
        if sc.channels == "1ch":
            hp_ch = [0] * H
        elif sc.channels == "2ch":
            hp_ch = [(i // k + i % k) % 2 for i in range(H)]
        elif sc.channels == "Hch":
            hp_ch = list(range(H))
        else:
            raise ValueError(sc.channels)
        self.chan = hp_ch + [hp_ch[self.assoc[h]] for h in range(H, self.n_nodes)]
        self.pending = {}
        self.batch_no = {}

    # ------------------------------------------------------------ run: only households send
    def run(self) -> dict:
        for h in range(self.H, self.n_nodes):
            t = self.rng.uniform(0, L.SEND_WINDOW_S)
            self.stats.sent_at[h] = t
            self.send(h, t, Packet("status", h, ("s", h, 0), 0, L.STATUS_BYTES))
            self.push(t + L.RETRY_WAITS_S[0] + self.rng.uniform(0, L.RETRY_JITTER_S), "retry", (h, 1))
        while self.events:
            t, seq, kind, data = heapq.heappop(self.events)
            if t > L.SIM_END_S:
                heapq.heappush(self.events, (t, seq, kind, data))
                break
            getattr(self, "_on_" + kind)(t, data)
        for _, _, kind, data in self.events:
            if kind == "tx_start":
                self.stats.pending_at_end += 1
        return {}

    def sf_of(self, sender, packet):
        if packet.kind == "creceipt":
            return packet.msg[0][1]
        if sender < self.H:
            return self.node_sf[packet.msg]
        return self.node_sf[sender]

    def _on_tx_end(self, t: float, tx: Tx) -> None:
        sf = self.tx_sf[id(tx)]
        ch = self.chan[tx.sender]
        self.recent = [u for u in self.recent if u.end > t - 20.0]
        live = {id(u) for u in self.recent} | {id(tx)}
        overlapping = [u for u in self.recent if u is not tx and u.start < tx.end and u.end > tx.start]
        sens = L.SENSITIVITY_DBM[sf]
        for r in range(self.n_nodes):
            if r == tx.sender or r in self.failed or self.chan[r] != ch:
                continue
            if r >= self.H and self.node_sf[r] != sf:
                continue
            p = self.rx[tx.sender][r]
            if p < sens:
                continue
            if any(u.sender == r for u in overlapping):
                self.stats.half_duplex_losses += 1
                continue
            same = [u for u in overlapping if self.tx_sf[id(u)] == sf and self.chan[u.sender] == ch]
            if any(p - self.rx[u.sender][r] < L.CAPTURE_DB for u in same):
                self.stats.collision_losses += 1
                continue
            self.deliver(r, t, tx.packet)
        for k in [k for k in self.tx_sf if k not in live]:
            del self.tx_sf[k]

    def deliver(self, r: int, t: float, packet: Packet) -> None:
        if packet.uid in self.seen[r]:
            return
        if packet.kind == "creceipt":
            self.seen[r].add(packet.uid)
            if r >= self.H and r in packet.msg[1]:
                self.stats.receipt_at.setdefault(r, t)
            return
        if r >= self.H:
            self.seen[r].add(packet.uid)                     # households ignore others' status packets
            return
        if packet.kind != "status":
            return
        self.seen[r].add(packet.uid)
        h = packet.msg
        if self.assoc[h] != r:                               # heard by a help point it did not choose
            return
        self.stats.delivered_at.setdefault(h, t)
        last = self.last_receipt.get(h)
        if last is not None and t - last < L.RECEIPT_MIN_GAP_S:
            return
        key = (r, self.node_sf[h])
        lst = self.pending.setdefault(key, [])
        if h in lst:
            return
        self.last_receipt[h] = t
        lst.append(h)
        if len(lst) == 1:
            self.batch_no[key] = self.batch_no.get(key, 0) + 1
            self.push(t + C.BATCH_WAIT_S, "flush", (key, self.batch_no[key]))
        if len(lst) >= C.MAX_ENTRIES:
            self._flush(t, key)

    def _on_flush(self, t: float, data) -> None:
        key, no = data
        if self.batch_no.get(key) == no and self.pending.get(key):
            self._flush(t, key)

    def _flush(self, t: float, key) -> None:
        hp, sf = key
        hh = tuple(self.pending[key])
        self.pending[key] = []
        self.batch_no[key] = self.batch_no.get(key, 0) + 1
        self.c_counter += 1
        self.batches.append((t, sf, hh))
        self.send(hp, t, Packet("creceipt", (key, hh), ("c", self.c_counter), 0, C.receipt_size(len(hh))))

    # ------------------------------------------------------------ outcomes
    def outcomes(self) -> tuple[dict, list[tuple]]:
        rows = []
        for h in range(self.H, self.n_nodes):
            hp = self.assoc[h]
            d = math.dist(self.pos[h], self.pos[hp])
            t = self.stats.delivered_at.get(h)
            delay = None if t is None else t - self.stats.sent_at[h]
            rows.append((round(d, 3), int(delay is not None and delay <= WINDOW_S), int(delay is not None),
                         int(h in self.stats.receipt_at), int(self.rx[h][hp] < L.SENSITIVITY_DBM[self.node_sf[h]]),
                         self.node_sf[h], hp))
        n = len(rows)
        k = max(1, math.ceil(WORST_SHARE * n))
        far = sorted(range(n), key=lambda i: (-rows[i][0], i))[:k]
        hp_duty = 0.0
        for i in self.working:
            hist = self.history[i]
            for s, _ in hist:
                hp_duty = max(hp_duty, sum(d for s2, d in hist if s - L.DUTY_WINDOW_S < s2 <= s) / L.DUTY_WINDOW_S)
        sc = self.sc
        out = {"area": sc.area, "n": sc.n, "households": sc.households, "h": sc.h, "channels": sc.channels,
               "fail": sc.fail, "demand": sc.demand, "seed": sc.seed, "strategy": sc.strategy,
               "failed_help_points": sorted(self.failed),
               "delivery_10min": sum(r[1] for r in rows) / n, "delivery_60min": sum(r[2] for r in rows) / n,
               "receipt_ratio": sum(r[3] for r in rows) / n,
               "worst_decile_delivery_10min": sum(rows[i][1] for i in far) / k,
               "no_link_share": sum(r[4] for r in rows) / n, "max_help_point_duty_use": round(hp_duty, 5),
               "collision_losses": self.stats.collision_losses, "transmissions": self.stats.transmissions,
               "pending_at_end": self.stats.pending_at_end,
               "households_per_working_hp": [sum(1 for r in rows if r[6] == i) for i in self.working]}
        out["equity_gap"] = out["delivery_10min"] - out["worst_decile_delivery_10min"]
        return out, rows


def simulate(sc: SharedConfig) -> dict:
    s = SharedSimulation(sc)
    s.run()
    return s.outcomes()[0]


def false_help_point_share(area: str, n: float, households: int, h: int, seed: int, sigma_db: float = 6.0) -> float:
    """Share of households whose strongest help point is one false help point at a random place (P-020 §3.3)."""
    S = AREAS[area]
    g = random.Random(seed * 15485863 + 11)
    k = math.isqrt(h)
    hps = [((c + 0.5) * S / k, (r + 0.5) * S / k) for r in range(k) for c in range(k)]
    rogue = (g.uniform(0, S), g.uniform(0, S))
    eirp = L.POWER["P1"][0] + L.ERP_TO_EIRP_DB

    def rx(a, b):
        return eirp - (L.PL0_DB + 10 * n * math.log10(max(math.dist(a, b), 1.0))) - g.gauss(0, sigma_db)
    hit = 0
    for _ in range(households):
        p = (g.uniform(0, S), g.uniform(0, S))
        best_real = max(rx(p, q) for q in hps)
        hit += rx(p, rogue) > best_real
    return hit / households
