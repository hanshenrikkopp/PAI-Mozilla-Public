"""Adaptive spreading factor per household (protocol P-009).

Extends lora_sim.Simulation (P-002, frozen at 1017055) without editing it.
Each household uses the lowest SF whose sensitivity plus a margin its link to the
help point meets. The help point receives all SFs (gateway-style) and answers on
the household's SF. Only same-SF transmissions interfere. Standard library only.
This is a model. Its results are not range figures for real radios.
"""

from __future__ import annotations

import sys
from dataclasses import dataclass
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lora_sim as L  # noqa: E402
from lora_sim import HELP, Packet, Tx  # noqa: E402

SFS = (7, 8, 9, 10, 11, 12)
FIXED = {"SF7": 7, "SF9": 9, "SF12": 12}
ADAPTIVE = {"ASF3": 3.0, "ASF6": 6.0}
STRATEGIES = tuple(FIXED) + tuple(ADAPTIVE)


@dataclass(frozen=True)
class AdaptiveConfig:
    strategy: str
    density: str
    n: float
    power: str
    seed: int

    def base(self) -> L.Config:
        sf = FIXED.get(self.strategy, 12)
        return L.Config("A+R", self.density, self.n, self.power, sf, self.seed)


def choose_sf(p_dbm: float, margin_db: float) -> int:
    for sf in SFS:
        if p_dbm >= L.SENSITIVITY_DBM[sf] + margin_db:
            return sf
    return 12


class AdaptiveSimulation(L.Simulation):
    def __init__(self, ac: AdaptiveConfig):
        self.ac = ac
        super().__init__(ac.base())
        if ac.strategy in FIXED:
            self.node_sf = [FIXED[ac.strategy]] * self.n_nodes
        else:
            m = ADAPTIVE[ac.strategy]
            self.node_sf = [12] + [choose_sf(self.rx[h][HELP], m) for h in range(1, self.n_nodes)]
        self.air = {(s, sf): L.lora_airtime_s(s, sf)
                    for s in (L.STATUS_BYTES, L.RECEIPT_BYTES) for sf in SFS}
        self.tx_sf: dict[int, int] = {}

    def sf_of(self, sender: int, packet: Packet) -> int:
        return self.node_sf[packet.msg] if sender == HELP else self.node_sf[sender]

    def _on_tx_start(self, t: float, data) -> None:
        node, packet, *flag = data
        duty_delayed = bool(flag and flag[0])
        sf = self.sf_of(node, packet)
        dur = self.air[(packet.size, sf)]
        not_busy = max(t, self.busy_until[node])
        allowed = self.next_allowed(node, t, dur)
        if allowed > t + 1e-9:
            self.push(allowed, "tx_start", (node, packet, duty_delayed or allowed > not_busy + 1e-9))
            return
        tx = Tx(node, t, t + dur, packet)
        self.tx_sf[id(tx)] = sf
        self.history[node].append((t, dur))
        self.busy_until[node] = t + dur
        self.recent.append(tx)
        self.log.append((t, node, packet.kind, packet.uid, sf))
        self.stats.transmissions += 1
        self.stats.airtime_s += dur
        self.stats.delayed_by_duty += duty_delayed
        self.push(t + dur, "tx_end", tx)

    def _on_tx_end(self, t: float, tx: Tx) -> None:
        sf = self.tx_sf[id(tx)]
        self.recent = [u for u in self.recent if u.end > t - 20.0]
        live = {id(u) for u in self.recent} | {id(tx)}
        overlapping = [u for u in self.recent if u is not tx and u.start < tx.end and u.end > tx.start]
        sens = L.SENSITIVITY_DBM[sf]
        for r in range(self.n_nodes):
            if r == tx.sender:
                continue
            if r != HELP and self.node_sf[r] != sf:
                continue
            p = self.rx[tx.sender][r]
            if p < sens:
                continue
            if any(u.sender == r for u in overlapping):      # transmitting on any SF
                self.stats.half_duplex_losses += 1
                continue
            same = [u for u in overlapping if self.tx_sf[id(u)] == sf]
            if any(p - self.rx[u.sender][r] < L.CAPTURE_DB for u in same):
                self.stats.collision_losses += 1
                continue
            self.deliver(r, t, tx.packet)
        for k in [k for k in self.tx_sf if k not in live]:
            del self.tx_sf[k]

    def connectivity(self) -> tuple[int, int]:
        no_link = sum(1 for h in range(1, self.n_nodes)
                      if self.rx[h][HELP] < L.SENSITIVITY_DBM[self.node_sf[h]])
        return no_link, no_link

    def result(self) -> dict:
        res = super().result()
        res.pop("strategy")
        res.pop("sf")
        res.pop("unreachable")
        hp_used = 0.0
        for s, _ in self.history[HELP]:
            used = sum(d for s2, d in self.history[HELP] if s - L.DUTY_WINDOW_S < s2 <= s)
            hp_used = max(hp_used, used / L.DUTY_WINDOW_S)
        counts = {str(sf): self.node_sf[1:].count(sf) for sf in SFS}
        res.update({"strategy": self.ac.strategy, "sf_counts": counts,
                    "help_point_max_duty_use": round(hp_used, 5),
                    "no_link_at_own_sf": res.pop("no_direct_link")})
        return res


def simulate(ac: AdaptiveConfig) -> dict:
    return AdaptiveSimulation(ac).run()
