"""Collective receipts and larger populations (protocol P-010).

Extends adaptive_sf.AdaptiveSimulation (P-009, frozen at 720749a) without editing it.
The help point gathers receipts per SF for 10 s and sends one signed collective
receipt naming up to 42 households. Standard library only.
This is a model. Its results are not range figures for real radios.
"""

from __future__ import annotations

import sys
from dataclasses import dataclass
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import adaptive_sf as A  # noqa: E402
import lora_sim as L  # noqa: E402
from lora_sim import HELP, Packet  # noqa: E402

BATCH_WAIT_S = 10.0
MAX_ENTRIES = 42
ENTRY_BYTES = 4
BASE_BYTES = 85
HOP_BYTES = 1
STRATEGIES = ("SF9", "ASF3", "SF9-C", "ASF3-C")
SIZES = (100, 300, 1000)
SIDES = {"D1": 1000.0, "D2": 3000.0}

# Register the larger populations as extra density keys. N = 100 keeps the P-002 keys,
# so those runs are identical to P-002/P-009.
for _d, _side in SIDES.items():
    for _n in SIZES:
        if _n != 100:
            L.DENSITY.setdefault(f"{_d}x{_n}", (_n, _side))


def receipt_size(entries: int) -> int:
    return BASE_BYTES + ENTRY_BYTES * entries + HOP_BYTES


def density_key(density: str, households: int) -> str:
    return density if households == 100 else f"{density}x{households}"


class AirTime(dict):
    def __init__(self, base, sim):
        super().__init__(base)
        self.sim = sim

    def __missing__(self, key):
        size, sf = key
        v = L.lora_airtime_s(size, sf)
        self[key] = v
        return v


@dataclass(frozen=True)
class CollectiveConfig:
    strategy: str
    density: str
    n: float
    households: int
    seed: int
    power: str = "P1"

    def adaptive(self) -> A.AdaptiveConfig:
        base = self.strategy.removesuffix("-C")
        return A.AdaptiveConfig(base, density_key(self.density, self.households), self.n, self.power, self.seed)


class CollectiveSimulation(A.AdaptiveSimulation):
    def __init__(self, cc: CollectiveConfig):
        self.cc = cc
        super().__init__(cc.adaptive())
        self.air = AirTime(self.air, self)
        self.collective = cc.strategy.endswith("-C")
        self.pending: dict[int, list[int]] = {}
        self.batch_no: dict[int, int] = {}
        self.batches: list[tuple[float, int, tuple]] = []   # (time sent, sf, households)
        self.c_counter = 0

    def sf_of(self, sender, packet):
        if packet.kind == "creceipt":
            return packet.msg[0]
        return super().sf_of(sender, packet)

    def deliver(self, r: int, t: float, packet: Packet) -> None:
        if packet.kind == "creceipt":
            if packet.uid in self.seen[r]:
                return
            self.seen[r].add(packet.uid)
            if r != HELP and r in packet.msg[1]:
                self.stats.receipt_at.setdefault(r, t)
            return
        if not (self.collective and r == HELP and packet.kind == "status"):
            return super().deliver(r, t, packet)
        if packet.uid in self.seen[r]:
            return
        self.seen[r].add(packet.uid)
        h = packet.msg
        self.stats.delivered_at.setdefault(h, t)
        last = self.last_receipt.get(h)
        if last is not None and t - last < L.RECEIPT_MIN_GAP_S:
            return
        sf = self.node_sf[h]
        lst = self.pending.setdefault(sf, [])
        if h in lst:
            return
        self.last_receipt[h] = t
        lst.append(h)
        if len(lst) == 1:
            self.batch_no[sf] = self.batch_no.get(sf, 0) + 1
            self.push(t + BATCH_WAIT_S, "flush", (sf, self.batch_no[sf]))
        if len(lst) >= MAX_ENTRIES:
            self._flush(t, sf)

    def _on_flush(self, t: float, data) -> None:
        sf, no = data
        if self.batch_no.get(sf) == no and self.pending.get(sf):
            self._flush(t, sf)

    def _flush(self, t: float, sf: int) -> None:
        hh = tuple(self.pending[sf])
        self.pending[sf] = []
        self.batch_no[sf] = self.batch_no.get(sf, 0) + 1     # cancels the timer of this batch
        self.c_counter += 1
        self.batches.append((t, sf, hh))
        self.send(HELP, t, Packet("creceipt", (sf, hh), ("c", self.c_counter), 0, receipt_size(len(hh))))

    def result(self) -> dict:
        res = super().result()
        res.update({"strategy": self.cc.strategy, "density": self.cc.density,
                    "households": self.cc.households,
                    "collective_receipts": len(self.batches),
                    "mean_entries": (sum(len(b[2]) for b in self.batches) / len(self.batches)
                                     if self.batches else 0.0)})
        return res


def simulate(cc: CollectiveConfig) -> dict:
    return CollectiveSimulation(cc).run()
