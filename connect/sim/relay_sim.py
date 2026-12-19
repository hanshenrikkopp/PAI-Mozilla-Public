"""Business relay stations on top of the P-002 channel model (protocol P-004).

Extends lora_sim.Simulation without editing it. Scenarios (hypothesis R4):
A citizens only, B businesses only, C both but isolated, D businesses forward citizen capsules.
This is a model. Its results are not coverage figures.
"""

from __future__ import annotations

import math
import random
import sys
from dataclasses import dataclass
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lora_sim as L  # noqa: E402
from lora_sim import Packet  # noqa: E402

BIZ_MESSAGES = 3
BIZ_BYTES = 86
SCENARIOS = ("A", "B", "C", "D")


@dataclass(frozen=True)
class RelayConfig:
    scenario: str
    density: str
    n: float
    power: str
    sf: int
    seed: int
    k: int = 0
    gain_db: float = 0.0
    sigma_db: float = 6.0
    capture: bool = True

    def base(self) -> L.Config:
        return L.Config("A+R", self.density, self.n, self.power, self.sf, self.seed,
                        sigma_db=self.sigma_db, capture=self.capture)


class RelaySimulation(L.Simulation):
    def __init__(self, rc: RelayConfig):
        if rc.scenario == "A" and rc.k != 0:
            raise ValueError("scenario A has no business nodes")
        if rc.scenario != "A" and rc.k < 2:
            raise ValueError("scenarios B-D need at least two business nodes")
        self.rc = rc
        super().__init__(rc.base())
        self.biz_sent: dict = {}
        self.biz_delivered: set = set()
        self.forwarded: list[set] = [set() for _ in range(self.n_nodes)]
        self.biz_delayed = 0
        self.biz_pending = 0
        self.airtime[BIZ_BYTES] = L.lora_airtime_s(BIZ_BYTES, rc.sf)

    # ---------------------------------------------------------- topology
    def _rx_matrix(self):
        base = super()._rx_matrix()                  # households: same draws as P-002
        households_end = self.n_nodes
        _, side = L.DENSITY[self.rc.density]
        for _ in range(self.rc.k):
            self.pos.append((self.rng.uniform(0, side), self.rng.uniform(0, side)))
        self.n_nodes = len(self.pos)
        self.biz = list(range(households_end, self.n_nodes))
        m = [row + [-math.inf] * self.rc.k for row in base] + \
            [[-math.inf] * self.n_nodes for _ in range(self.rc.k)]
        for j in self.biz:
            for i in range(j):
                d = math.dist(self.pos[i], self.pos[j])
                shadow = self.rng.gauss(0.0, self.cfg.sigma_db) if self.cfg.sigma_db > 0 else 0.0
                p = self.eirp - self.path_loss(d) - shadow + self.gain(i) + self.gain(j)
                m[i][j] = m[j][i] = p
        return m

    def gain(self, node: int) -> float:
        return self.rc.gain_db if node in getattr(self, "biz", ()) else 0.0

    def is_biz(self, node: int) -> bool:
        return node >= self.n_nodes - self.rc.k

    def hq(self, node: int) -> int:
        i = self.biz.index(node)
        return self.biz[(i + 1) % len(self.biz)]

    # ---------------------------------------------------------- run
    def run(self) -> dict:
        if self.rc.scenario != "B":
            return self._run_with_business()
        # B: households are present (same placement) but silent
        return self._run_with_business(citizens=False)

    def _run_with_business(self, citizens: bool = True) -> dict:
        if citizens:
            for h in range(1, self.n_nodes - self.rc.k):
                t = self.rng.uniform(0, L.SEND_WINDOW_S)
                self.stats.sent_at[h] = t
                self.send(h, t, Packet("status", h, ("s", h, 0), 0, L.STATUS_BYTES))
                self.push(t + L.RETRY_WAITS_S[0] + self.rng.uniform(0, L.RETRY_JITTER_S), "retry", (h, 1))
        for b in self.biz:
            for j in range(BIZ_MESSAGES):
                t = self.rng.uniform(0, L.SEND_WINDOW_S)
                msg = (b, self.hq(b), j)
                self.biz_sent[msg] = t
                self.send(b, t, Packet("biz", msg, ("b", b, j), 0, BIZ_BYTES))
        while self.events:
            t, seq, kind, data = L.heapq.heappop(self.events)
            if t > L.SIM_END_S:
                L.heapq.heappush(self.events, (t, seq, kind, data))
                break
            getattr(self, "_on_" + kind)(t, data)
        for _, _, kind, data in self.events:
            if kind == "tx_start":
                delayed = bool(data[2:] and data[2])
                self.stats.pending_at_end += 1
                self.stats.pending_duty_delayed += delayed
                if self.is_biz(data[0]):
                    self.biz_pending += 1
                    self.biz_delayed += delayed
        return self.result()

    def _on_tx_start(self, t, data):
        before = len(self.log)
        super()._on_tx_start(t, data)
        if len(self.log) > before and self.is_biz(data[0]) and bool(data[2:] and data[2]):
            self.biz_delayed += 1

    # ---------------------------------------------------------- protocol
    def deliver(self, r: int, t: float, packet: Packet) -> None:
        if packet.kind == "biz":
            if self.is_biz(r) and packet.msg[1] == r:
                self.biz_delivered.add(packet.msg)
            return
        if not self.is_biz(r):
            super().deliver(r, t, packet)
            return
        # business node hearing a citizen capsule or receipt
        if self.rc.scenario != "D" or packet.uid in self.forwarded[r] or packet.hop >= L.MAX_HOP:
            return
        self.forwarded[r].add(packet.uid)
        delay = self.rng.uniform(0, 2 * self.airtime[packet.size])
        self.send(r, t + delay, Packet(packet.kind, packet.msg, packet.uid, packet.hop + 1, packet.size))

    # ---------------------------------------------------------- outcomes
    def connectivity(self):
        """As in P-002, counted over households only; business nodes may be on paths."""
        linked = [[j for j in range(self.n_nodes) if j != i and self.rx[i][j] >= self.sens]
                  for i in range(self.n_nodes)]
        homes = range(1, self.n_nodes - self.rc.k)
        no_direct = sum(1 for h in homes if L.HELP not in linked[h])
        reach, stack = {L.HELP}, [L.HELP]
        while stack:
            for j in linked[stack.pop()]:
                if j not in reach and (self.rc.scenario == "D" or not self.is_biz(j)):
                    reach.add(j)
                    stack.append(j)
        return no_direct, sum(1 for h in homes if h not in reach)

    def result(self) -> dict:
        r = super().result()
        households = self.n_nodes - 1 - self.rc.k
        delays = [self.stats.delivered_at[h] - self.stats.sent_at[h] for h in self.stats.delivered_at]
        r["delivery_10min"] = sum(1 for d in delays if d <= 600.0) / households
        r["delivery_60min"] = len(delays) / households
        r["receipt_ratio"] = len(self.stats.receipt_at) / households
        citizens = self.rc.scenario != "B"
        if not citizens:
            for key in ("delivery_10min", "delivery_60min", "receipt_ratio", "delay_median_s",
                        "delay_p95_s"):
                r[key] = None
        biz_hist = [self.history[b] for b in self.biz]
        worst = 0.0
        for hist in biz_hist:
            for s, _ in hist:
                worst = max(worst, sum(d for s2, d in hist if s - L.DUTY_WINDOW_S < s2 <= s) / L.DUTY_WINDOW_S)
        biz_tx = [e for e in self.log if self.is_biz(e[1])]
        r.update({
            "scenario": self.rc.scenario, "k": self.rc.k, "gain_db": self.rc.gain_db,
            "biz_delivery": (len(self.biz_delivered) / len(self.biz_sent)) if self.biz_sent else None,
            "biz_max_duty_use": round(worst, 5),
            "biz_transmissions": len(biz_tx),
            "biz_share_delayed_by_duty": ((self.biz_delayed / (len(biz_tx) + self.biz_pending))
                                          if biz_tx or self.biz_pending else 0.0),
            "biz_forwarded_citizen": sum(1 for e in biz_tx if e[2] != "biz"),
        })
        r.pop("strategy", None)
        return r


def simulate(rc: RelayConfig) -> dict:
    return RelaySimulation(rc).run()
