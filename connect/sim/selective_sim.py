"""Selective business relays and separate layer channels (protocol P-005).

Extends relay_sim.RelaySimulation (P-004) without editing it.
Scenarios: A and D as in P-004; E selective relays on the shared channel;
F selective relays with the business layer's own traffic on a separate channel; F90 as F with T_w = 90 s.
This is a model. Its results are not coverage figures.
"""

from __future__ import annotations

import sys
from dataclasses import dataclass
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lora_sim as L  # noqa: E402
import relay_sim as R  # noqa: E402
from lora_sim import Packet  # noqa: E402

SCENARIOS = ("A", "D", "E", "F", "F90")
WAIT_S = {"E": 30.0, "F": 30.0, "F90": 90.0}


@dataclass(frozen=True)
class SelectiveConfig:
    scenario: str
    density: str
    n: float
    power: str
    sf: int
    seed: int
    k: int = 0
    gain_db: float = 0.0

    def relay_config(self) -> R.RelayConfig:
        # A and D are run exactly as in P-004; E/F/F90 build on the D topology
        sc = self.scenario if self.scenario in ("A", "D") else "D"
        return R.RelayConfig(sc, self.density, self.n, self.power, self.sf, self.seed,
                             k=self.k, gain_db=self.gain_db)


class SelectiveSimulation(R.RelaySimulation):
    def __init__(self, sc: SelectiveConfig):
        self.sc = sc
        super().__init__(sc.relay_config())
        self.selective = sc.scenario in WAIT_S
        self.wait_s = WAIT_S.get(sc.scenario)
        self.receipt_heard: list[set] = [set() for _ in range(self.n_nodes)]   # households
        self.status_forwarded: list[set] = [set() for _ in range(self.n_nodes)]  # households
        self.suppressed = 0

    def _run_with_business(self, citizens: bool = True) -> dict:
        if self.sc.scenario in ("F", "F90"):
            # business own traffic lives on a separate channel: no business messages here
            saved, R.BIZ_MESSAGES = R.BIZ_MESSAGES, 0
            try:
                return super()._run_with_business(citizens)
            finally:
                R.BIZ_MESSAGES = saved
        return super()._run_with_business(citizens)

    def deliver(self, r: int, t: float, packet: Packet) -> None:
        if not self.selective or not self.is_biz(r) or packet.kind == "biz":
            return super().deliver(r, t, packet)
        if packet.kind == "receipt":
            self.receipt_heard[r].add(packet.msg)
            if (packet.msg in self.status_forwarded[r] and packet.uid not in self.forwarded[r]
                    and packet.hop < L.MAX_HOP):
                self.forwarded[r].add(packet.uid)
                delay = self.rng.uniform(0, 2 * self.airtime[packet.size])
                self.send(r, t + delay, Packet(packet.kind, packet.msg, packet.uid, packet.hop + 1, packet.size))
            return
        # status: wait, then forward only if no receipt for this household was overheard
        if packet.uid in self.forwarded[r] or packet.hop >= L.MAX_HOP:
            return
        self.forwarded[r].add(packet.uid)
        self.push(t + self.wait_s, "relay_check", (r, packet))

    def _on_relay_check(self, t: float, data) -> None:
        r, packet = data
        if packet.msg in self.receipt_heard[r]:
            self.suppressed += 1
            return
        self.status_forwarded[r].add(packet.msg)
        delay = self.rng.uniform(0, 2 * self.airtime[packet.size])
        self.send(r, t + delay, Packet(packet.kind, packet.msg, packet.uid, packet.hop + 1, packet.size))

    def result(self) -> dict:
        r = super().result()
        r["scenario"] = self.sc.scenario
        r["suppressed_forwards"] = self.suppressed
        if self.sc.scenario in ("F", "F90"):
            r["biz_delivery"] = None  # taken from P-004 scenario B (separate channel)
        return r


def simulate(sc: SelectiveConfig) -> dict:
    return SelectiveSimulation(sc).run()
