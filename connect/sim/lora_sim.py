"""Discrete-event simulation of crisis capsules over one LoRa channel (protocol P-002).

Implements docs/protocols/P-002_simulated_radio_channel.md, version 1.0 with
amendment 1. Standard library only. Deterministic for a given seed.

This is a model. Its results are not range figures for real radios.
"""

from __future__ import annotations

import heapq
import math
import random
import sys
from dataclasses import dataclass, field
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "capsule"))
from capsule import lora_airtime_s  # noqa: E402

# ---------------------------------------------------------------- parameters
FREQ_HZ = 869.5e6
C = 299_792_458.0
PL0_DB = 20 * math.log10(4 * math.pi / (C / FREQ_HZ))  # free-space loss at 1 m, 31.2 dB
ERP_TO_EIRP_DB = 2.15
# SX1276 datasheet Rev. 7, RFS_L125_HF band 1 (P-002 amendment 1)
SENSITIVITY_DBM = {7: -123.0, 8: -126.0, 9: -129.0, 10: -132.0, 11: -133.0, 12: -136.0}
CAPTURE_DB = 6.0
POWER = {"P1": (14.0, 0.01), "P2": (27.0, 0.10)}  # (dBm ERP, duty cycle)
DENSITY = {"D1": (100, 1000.0), "D2": (100, 3000.0)}  # (households, side of square in m)
STRATEGIES = ("A", "A+R", "F", "F+R")

STATUS_BYTES = 85 + 1   # capsule v1 + 1-byte hop counter
RECEIPT_BYTES = 89 + 1
SEND_WINDOW_S = 600.0
SIM_END_S = 3600.0
DUTY_WINDOW_S = 3600.0
MAX_HOP = 3
RETRY_WAITS_S = (60.0, 120.0)
RETRY_JITTER_S = 10.0
RECEIPT_MIN_GAP_S = 60.0
HELP = 0  # node index of the help point


@dataclass(frozen=True)
class Config:
    strategy: str
    density: str
    n: float
    power: str
    sf: int
    seed: int
    sigma_db: float = 6.0
    capture: bool = True


@dataclass(frozen=True)
class Packet:
    kind: str        # "status" or "receipt"
    msg: int         # household index the message is about (its status capsule)
    uid: tuple       # unique per original transmission (retries and new receipts get new uids)
    hop: int
    size: int


@dataclass
class Tx:
    sender: int
    start: float
    end: float
    packet: Packet


@dataclass
class Stats:
    delivered_at: dict = field(default_factory=dict)   # household -> first time at help point
    receipt_at: dict = field(default_factory=dict)     # household -> first receipt time
    sent_at: dict = field(default_factory=dict)        # household -> first send time
    transmissions: int = 0
    airtime_s: float = 0.0
    delayed_by_duty: int = 0
    collision_losses: int = 0
    half_duplex_losses: int = 0
    pending_at_end: int = 0
    pending_duty_delayed: int = 0


class Simulation:
    def __init__(self, cfg: Config):
        self.cfg = cfg
        self.rng = random.Random(cfg.seed)
        households, side = DENSITY[cfg.density]
        self.n_nodes = households + 1
        erp, self.duty = POWER[cfg.power]
        self.eirp = erp + ERP_TO_EIRP_DB
        self.sens = SENSITIVITY_DBM[cfg.sf]
        self.pos = [(side / 2, side / 2)] + [
            (self.rng.uniform(0, side), self.rng.uniform(0, side)) for _ in range(households)]
        self.rx = self._rx_matrix()
        self.airtime = {s: lora_airtime_s(s, cfg.sf) for s in (STATUS_BYTES, RECEIPT_BYTES)}
        self.events: list = []
        self.seq = 0
        self.history: list[list[tuple[float, float]]] = [[] for _ in range(self.n_nodes)]
        self.busy_until = [0.0] * self.n_nodes
        self.recent: list[Tx] = []
        self.log: list[tuple] = []  # (start, sender, kind, uid) of every transmission
        self.seen: list[set] = [set() for _ in range(self.n_nodes)]
        self.last_receipt: dict[int, float] = {}
        self.receipt_counter = 0
        self.stats = Stats()

    # ------------------------------------------------------------ radio
    def path_loss(self, d: float) -> float:
        return PL0_DB + 10 * self.cfg.n * math.log10(max(d, 1.0))

    def _rx_matrix(self) -> list[list[float]]:
        m = [[-math.inf] * self.n_nodes for _ in range(self.n_nodes)]
        for i in range(self.n_nodes):
            for j in range(i + 1, self.n_nodes):
                d = math.dist(self.pos[i], self.pos[j])
                shadow = self.rng.gauss(0.0, self.cfg.sigma_db) if self.cfg.sigma_db > 0 else 0.0
                p = self.eirp - self.path_loss(d) - shadow
                m[i][j] = m[j][i] = p
        return m

    # ------------------------------------------------------------ events
    def push(self, t: float, kind: str, data) -> None:
        self.seq += 1
        heapq.heappush(self.events, (t, self.seq, kind, data))

    def send(self, node: int, t: float, packet: Packet) -> None:
        self.push(t, "tx_start", (node, packet))

    def next_allowed(self, node: int, t: float, dur: float) -> float:
        """Earliest time >= t when a transmission of length dur keeps the duty cycle
        (airtime of transmissions starting in the last hour, plus this one, within budget)
        and the node is not already transmitting."""
        budget = self.duty * DUTY_WINDOW_S
        t = max(t, self.busy_until[node])
        hist = self.history[node]
        while True:
            used = sum(d for s, d in hist if s > t - DUTY_WINDOW_S)
            if used + dur <= budget + 1e-9:
                return t
            # wait until the oldest transmission in the window leaves it
            oldest = min(s for s, d in hist if s > t - DUTY_WINDOW_S)
            t = oldest + DUTY_WINDOW_S + 1e-6

    def run(self) -> dict:
        households = range(1, self.n_nodes)
        for h in households:
            t = self.rng.uniform(0, SEND_WINDOW_S)
            self.stats.sent_at[h] = t
            self.send(h, t, Packet("status", h, ("s", h, 0), 0, STATUS_BYTES))
            if self.cfg.strategy.endswith("+R"):
                self.push(t + RETRY_WAITS_S[0] + self.rng.uniform(0, RETRY_JITTER_S), "retry", (h, 1))
        while self.events:
            t, _, kind, data = heapq.heappop(self.events)
            if t > SIM_END_S:
                heapq.heappush(self.events, (t, _, kind, data))
                break
            getattr(self, "_on_" + kind)(t, data)
        # Transmissions still waiting when the simulation ends (for example held by the duty cycle)
        for _, _, kind, data in self.events:
            if kind == "tx_start":
                self.stats.pending_at_end += 1
                self.stats.pending_duty_delayed += bool(data[2:] and data[2])
        return self.result()

    def _on_tx_start(self, t: float, data) -> None:
        node, packet, *flag = data
        duty_delayed = bool(flag and flag[0])
        dur = self.airtime[packet.size]
        not_busy = max(t, self.busy_until[node])
        allowed = self.next_allowed(node, t, dur)
        if allowed > t + 1e-9:
            self.push(allowed, "tx_start", (node, packet, duty_delayed or allowed > not_busy + 1e-9))
            return
        tx = Tx(node, t, t + dur, packet)
        self.history[node].append((t, dur))
        self.busy_until[node] = t + dur
        self.recent.append(tx)
        self.log.append((t, node, packet.kind, packet.uid))
        self.stats.transmissions += 1
        self.stats.airtime_s += dur
        self.stats.delayed_by_duty += duty_delayed
        self.push(t + dur, "tx_end", tx)

    def _on_tx_end(self, t: float, tx: Tx) -> None:
        self.recent = [u for u in self.recent if u.end > t - 20.0]  # longer than any airtime
        overlapping = [u for u in self.recent if u is not tx and u.start < tx.end and u.end > tx.start]
        for r in range(self.n_nodes):
            if r == tx.sender:
                continue
            p = self.rx[tx.sender][r]
            if p < self.sens:
                continue
            outcome = self.receives(r, p, overlapping)
            if outcome == "ok":
                self.deliver(r, t, tx.packet)
            elif outcome == "half_duplex":
                self.stats.half_duplex_losses += 1
            else:
                self.stats.collision_losses += 1

    def receives(self, r: int, p: float, overlapping: list[Tx]) -> str:
        """'ok', 'half_duplex' (r was transmitting) or 'collision'."""
        if any(u.sender == r for u in overlapping):
            return "half_duplex"
        for u in overlapping:
            q = self.rx[u.sender][r]
            if self.cfg.capture:
                if p - q < CAPTURE_DB:
                    return "collision"
            elif q >= self.sens:
                # Without capture (sensitivity run (b)), any overlapping packet that is itself
                # above the sensitivity destroys the packet. Implementation choice, see README.
                return "collision"
        return "ok"

    def _on_retry(self, t: float, data) -> None:
        h, attempt = data
        if h in self.stats.receipt_at:
            return
        self.send(h, t, Packet("status", h, ("s", h, attempt), 0, STATUS_BYTES))
        if attempt < len(RETRY_WAITS_S):
            self.push(t + RETRY_WAITS_S[attempt] + self.rng.uniform(0, RETRY_JITTER_S),
                      "retry", (h, attempt + 1))

    # ------------------------------------------------------------ protocol logic
    def deliver(self, r: int, t: float, packet: Packet) -> None:
        if packet.uid in self.seen[r]:
            return
        self.seen[r].add(packet.uid)
        flooding = self.cfg.strategy.startswith("F")
        if r == HELP:
            if packet.kind == "status":
                self.stats.delivered_at.setdefault(packet.msg, t)
                last = self.last_receipt.get(packet.msg)
                if last is None or t - last >= RECEIPT_MIN_GAP_S:
                    self.last_receipt[packet.msg] = t
                    self.receipt_counter += 1
                    self.send(HELP, t, Packet("receipt", packet.msg, ("r", self.receipt_counter),
                                              0, RECEIPT_BYTES))
            return
        if packet.kind == "receipt" and packet.msg == r:
            self.stats.receipt_at.setdefault(r, t)
        if flooding and packet.hop < MAX_HOP and not (packet.kind == "status" and packet.msg == r):
            delay = self.rng.uniform(0, 2 * self.airtime[packet.size])
            self.send(r, t + delay, Packet(packet.kind, packet.msg, packet.uid, packet.hop + 1,
                                           packet.size))

    # ------------------------------------------------------------ outcomes
    def connectivity(self) -> tuple[int, int]:
        """(households without a direct link to the help point, households with no path at all)."""
        linked = [[j for j in range(self.n_nodes) if j != i and self.rx[i][j] >= self.sens]
                  for i in range(self.n_nodes)]
        no_direct = sum(1 for h in range(1, self.n_nodes) if HELP not in linked[h])
        reach, stack = {HELP}, [HELP]
        while stack:
            for j in linked[stack.pop()]:
                if j not in reach:
                    reach.add(j)
                    stack.append(j)
        return no_direct, self.n_nodes - len(reach)

    def max_duty_use(self) -> float:
        worst = 0.0
        for hist in self.history:
            for s, _ in hist:
                used = sum(d for s2, d in hist if s - DUTY_WINDOW_S < s2 <= s)
                worst = max(worst, used / DUTY_WINDOW_S)
        return worst

    def result(self) -> dict:
        households = self.n_nodes - 1
        delays = sorted(self.stats.delivered_at[h] - self.stats.sent_at[h]
                        for h in self.stats.delivered_at)
        within10 = sum(1 for d in delays if d <= 600.0)
        no_direct, unreachable = self.connectivity()

        def pct(q):
            if not delays:
                return None
            return round(delays[min(len(delays) - 1, math.ceil(q * len(delays)) - 1)], 3)

        c = self.cfg
        return {
            "strategy": c.strategy, "density": c.density, "n": c.n, "power": c.power, "sf": c.sf,
            "seed": c.seed, "sigma_db": c.sigma_db, "capture": c.capture,
            "delivery_10min": within10 / households,
            "delivery_60min": len(delays) / households,
            "receipt_ratio": len(self.stats.receipt_at) / households,
            "delay_median_s": pct(0.5), "delay_p95_s": pct(0.95),
            "transmissions": self.stats.transmissions,
            "airtime_total_s": round(self.stats.airtime_s, 3),
            "max_duty_use": round(self.max_duty_use(), 5),
            "share_delayed_by_duty": ((self.stats.delayed_by_duty + self.stats.pending_duty_delayed)
                                      / (self.stats.transmissions + self.stats.pending_at_end)
                                      if self.stats.transmissions else 0.0),
            "pending_at_end": self.stats.pending_at_end,
            "collision_losses": self.stats.collision_losses,
            "half_duplex_losses": self.stats.half_duplex_losses,
            "no_direct_link": no_direct, "unreachable": unreachable,
        }


def simulate(cfg: Config) -> dict:
    return Simulation(cfg).run()
