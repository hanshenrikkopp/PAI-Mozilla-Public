"""The six checks that P-002 section 7 requires before the grid is run.

Run from the repository root:  python -m unittest discover -s connect/sim -v
"""

import heapq
import json
import math
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lora_sim as L  # noqa: E402
from lora_sim import Config, Packet, Simulation  # noqa: E402


def two_nodes(distance, n=3.5, sf=9, power="P1"):
    sim = Simulation(Config("A", "D1", n, power, sf, seed=1, sigma_db=0.0))
    sim.n_nodes = 2
    sim.pos = [(0.0, 0.0), (distance, 0.0)]
    sim.rx = sim._rx_matrix()
    sim.history = [[], []]
    sim.busy_until = [0.0, 0.0]
    sim.seen = [set(), set()]
    return sim


def status(h, attempt=0):
    return Packet("status", h, ("s", h, attempt), 0, L.STATUS_BYTES)


class PreRegisteredChecks(unittest.TestCase):
    def test_1_link_iff_received_power_above_sensitivity(self):
        sf, n = 9, 3.5
        eirp = L.POWER["P1"][0] + L.ERP_TO_EIRP_DB
        # distance where received power equals the sensitivity exactly
        d_edge = 10 ** ((eirp - L.SENSITIVITY_DBM[sf] - L.PL0_DB) / (10 * n))
        for d, expected in ((d_edge * 0.99, True), (d_edge * 1.01, False)):
            sim = two_nodes(d, n, sf)
            p = sim.rx[1][0]
            self.assertAlmostEqual(p, eirp - L.PL0_DB - 10 * n * math.log10(d), places=9)
            sim.send(1, 0.0, status(1))
            sim.stats.sent_at[1] = 0.0
            while sim.events:
                t, _, kind, data = heapq.heappop(sim.events)
                getattr(sim, "_on_" + kind)(t, data)
            self.assertEqual(1 in sim.stats.delivered_at, expected, d)

    def test_2_airtime_matches_capsule_formula(self):
        sim = two_nodes(100)
        from capsule import lora_airtime_s
        for size in (L.STATUS_BYTES, L.RECEIPT_BYTES):
            self.assertEqual(sim.airtime[size], lora_airtime_s(size, 9))
        sim.send(1, 0.0, status(1))
        t, _, kind, data = heapq.heappop(sim.events)
        sim._on_tx_start(t, data)
        self.assertAlmostEqual(sim.recent[0].end - sim.recent[0].start, lora_airtime_s(86, 9))

    def test_3_duty_cycle_never_exceeded(self):
        for cfg in (Config("F+R", "D1", 2.7, "P1", 12, seed=3),
                    Config("A+R", "D1", 3.5, "P1", 12, seed=4),
                    Config("F", "D2", 3.5, "P2", 9, seed=5)):
            sim = Simulation(cfg)
            sim.run()
            budget = L.POWER[cfg.power][1] * L.DUTY_WINDOW_S
            for hist in sim.history:
                for s, _ in hist:
                    used = sum(d for s2, d in hist if s - L.DUTY_WINDOW_S < s2 <= s)
                    self.assertLessEqual(used, budget + 1e-6)
            self.assertLessEqual(sim.max_duty_use(), L.POWER[cfg.power][1] + 1e-9)

    def _collide(self, p_wanted, p_other, capture=True):
        sim = Simulation(Config("A", "D1", 3.5, "P1", 9, seed=1, sigma_db=0.0, capture=capture))
        sim.n_nodes = 3
        sim.rx = [[-math.inf] * 3 for _ in range(3)]
        sim.rx[1][0] = sim.rx[0][1] = p_wanted
        sim.rx[2][0] = sim.rx[0][2] = p_other
        sim.rx[1][2] = sim.rx[2][1] = -200.0
        a = L.Tx(1, 0.0, 1.0, status(1))
        b = L.Tx(2, 0.5, 1.5, status(2))
        return sim.receives(0, p_wanted, [b]), sim.receives(0, p_other, [a])

    def test_4_capture(self):
        self.assertEqual(self._collide(-100.0, -100.0), ("collision", "collision"))
        self.assertEqual(self._collide(-100.0, -106.0), ("ok", "collision"))
        self.assertEqual(self._collide(-100.0, -105.9), ("collision", "collision"))
        # sensitivity run (b): no capture, any overlapping packet above sensitivity destroys
        self.assertEqual(self._collide(-100.0, -106.0, capture=False), ("collision", "collision"))

    def test_5_half_duplex(self):
        sim = two_nodes(50)
        own = L.Tx(0, 0.2, 0.8, status(9))
        self.assertEqual(sim.receives(0, -60.0, [own]), "half_duplex")

    def test_6_same_seed_same_result(self):
        for cfg in (Config("F+R", "D1", 3.5, "P2", 9, seed=7), Config("A+R", "D2", 4.0, "P1", 12, seed=8)):
            a = json.dumps(L.simulate(cfg), sort_keys=True).encode()
            b = json.dumps(L.simulate(cfg), sort_keys=True).encode()
            self.assertEqual(a, b)


class Sanity(unittest.TestCase):
    def test_path_loss_constant(self):
        self.assertAlmostEqual(L.PL0_DB, 31.23, places=2)

    def test_retries_stop_after_receipt(self):
        sim = Simulation(Config("A+R", "D1", 2.7, "P2", 7, seed=1, sigma_db=0.0))
        r = sim.run()
        self.assertEqual(r["receipt_ratio"], 1.0)
        for start, sender, kind, uid in sim.log:
            if kind == "status" and uid[2] > 0:  # a retry
                self.assertLess(start, sim.stats.receipt_at[sender] + 1e-9)
        self.assertEqual(r["transmissions"], len(sim.log))

if __name__ == "__main__":
    unittest.main()
