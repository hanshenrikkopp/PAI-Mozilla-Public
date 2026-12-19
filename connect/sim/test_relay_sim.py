"""Checks that P-004 section 5 requires before the grid is run.

Run from the repository root:  python -m unittest discover -s connect/sim -v
"""

import json
import math
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import lora_sim as L  # noqa: E402
import relay_sim as R  # noqa: E402
from relay_sim import RelayConfig, RelaySimulation  # noqa: E402

P002 = HERE.parents[1] / "evidence" / "sim" / "P-002" / "2026-12-19_run1" / "runs.jsonl"


class PreRegisteredChecks(unittest.TestCase):
    def test_1_scenario_a_reproduces_p002(self):
        rows = [json.loads(l) for l in P002.read_text(encoding="utf-8").splitlines()]
        sample = [r for r in rows if r["part"] == "primary" and r["strategy"] == "A+R"][::30]
        self.assertEqual(len(sample), 12)
        for rec in sample:
            got = R.simulate(RelayConfig("A", rec["density"], rec["n"], rec["power"], rec["sf"], rec["seed"]))
            for key, value in rec.items():
                if key in ("part", "strategy", "run_time_s"):
                    continue
                if isinstance(value, float):
                    self.assertTrue(math.isclose(got[key], value, rel_tol=1e-9, abs_tol=1e-9), key)
                else:
                    self.assertEqual(got[key], value, key)

    def test_2_c_never_forwards_citizen_traffic(self):
        for seed in (1, 2):
            sim = RelaySimulation(RelayConfig("C", "D1", 3.5, "P2", 9, seed, k=6, gain_db=10))
            r = sim.run()
            self.assertEqual(r["biz_forwarded_citizen"], 0)
            self.assertTrue(all(e[2] == "biz" for e in sim.log if sim.is_biz(e[1])))

    def test_3_d_forwards_each_capsule_once_up_to_hop_3(self):
        sim = RelaySimulation(RelayConfig("D", "D2", 3.5, "P2", 7, 3, k=6, gain_db=10))
        sim.run()
        seen = {}
        for _, sender, kind, uid in sim.log:
            if sim.is_biz(sender) and kind != "biz":
                seen[(sender, uid)] = seen.get((sender, uid), 0) + 1
        self.assertTrue(seen)
        self.assertTrue(all(v == 1 for v in seen.values()))
        # hop limit: every forwarded copy carries hop <= MAX_HOP
        hops = []
        sim2 = RelaySimulation(RelayConfig("D", "D2", 3.5, "P2", 7, 3, k=6, gain_db=10))
        send = sim2.send

        def record(node, t, packet):
            if sim2.is_biz(node) and packet.kind != "biz":
                hops.append(packet.hop)
            send(node, t, packet)
        sim2.send = record
        sim2.run()
        self.assertTrue(hops)
        self.assertLessEqual(max(hops), L.MAX_HOP)

    def test_4_gain_applied_once_per_business_endpoint(self):
        a = RelaySimulation(RelayConfig("D", "D1", 3.5, "P1", 9, 5, k=3, gain_db=0))
        b = RelaySimulation(RelayConfig("D", "D1", 3.5, "P1", 9, 5, k=3, gain_db=10))
        n = a.n_nodes
        biz = set(a.biz)
        for i in range(n):
            for j in range(n):
                if i == j:
                    continue
                expected = 10.0 * ((i in biz) + (j in biz))
                self.assertAlmostEqual(b.rx[i][j] - a.rx[i][j], expected, places=9)

    def test_5_duty_cycle_never_exceeded(self):
        for rc in (RelayConfig("D", "D1", 2.7, "P1", 12, 4, k=6, gain_db=10),
                   RelayConfig("C", "D2", 3.5, "P1", 9, 6, k=3, gain_db=0)):
            sim = RelaySimulation(rc)
            sim.run()
            budget = L.POWER[rc.power][1] * L.DUTY_WINDOW_S
            for hist in sim.history:
                for s, _ in hist:
                    self.assertLessEqual(sum(d for s2, d in hist if s - L.DUTY_WINDOW_S < s2 <= s), budget + 1e-6)

    def test_6_same_seed_same_result(self):
        rc = RelayConfig("D", "D2", 4.0, "P1", 9, 7, k=6, gain_db=10)
        self.assertEqual(json.dumps(R.simulate(rc), sort_keys=True), json.dumps(R.simulate(rc), sort_keys=True))


class Sanity(unittest.TestCase):
    def test_households_placed_identically_across_scenarios(self):
        a = RelaySimulation(RelayConfig("A", "D1", 3.5, "P1", 9, 1))
        d = RelaySimulation(RelayConfig("D", "D1", 3.5, "P1", 9, 1, k=6, gain_db=10))
        self.assertEqual(a.pos, d.pos[:a.n_nodes])
        self.assertEqual([row[:a.n_nodes] for row in d.rx[:a.n_nodes]], a.rx)

    def test_b_has_no_citizen_traffic(self):
        r = R.simulate(RelayConfig("B", "D1", 3.5, "P1", 9, 1, k=3))
        self.assertIsNone(r["delivery_10min"])
        self.assertEqual(r["transmissions"], r["biz_transmissions"])


if __name__ == "__main__":
    unittest.main()
