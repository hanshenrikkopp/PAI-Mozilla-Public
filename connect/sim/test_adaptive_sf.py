"""Checks that P-009 section 5 requires before the grid is run.

Run from the repository root:  python -m unittest discover -s connect/sim -v
"""

import json
import math
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import adaptive_sf as A  # noqa: E402
import lora_sim as L  # noqa: E402
from adaptive_sf import AdaptiveConfig, AdaptiveSimulation  # noqa: E402
from lora_sim import HELP, Packet, Tx  # noqa: E402

P002 = HERE.parents[1] / "evidence" / "sim" / "P-002" / "2026-12-19_run1" / "runs.jsonl"
COMPARE = ("delivery_10min", "delivery_60min", "receipt_ratio", "delay_median_s", "delay_p95_s",
           "transmissions", "airtime_total_s", "max_duty_use", "share_delayed_by_duty",
           "pending_at_end", "collision_losses", "half_duplex_losses")


def close(a, b):
    if isinstance(b, float) and a is not None:
        return math.isclose(a, b, rel_tol=1e-9, abs_tol=1e-9)
    return a == b


def bare(strategy="ASF3", seed=1):
    """A simulation with two households placed by hand, for the link checks."""
    s = AdaptiveSimulation(AdaptiveConfig(strategy, "D1", 2.7, "P1", seed))
    return s


class PreRegisteredChecks(unittest.TestCase):
    def test_1_fixed_reproduce_p002(self):
        rows = [json.loads(l) for l in P002.read_text(encoding="utf-8").splitlines()]
        rows = [r for r in rows if r.get("part") == "primary" and r["strategy"] == "A+R"]
        sample = rows[::max(1, len(rows) // 12)][:12]
        self.assertEqual(len(sample), 12)
        for rec in sample:
            got = A.simulate(AdaptiveConfig(f"SF{rec['sf']}", rec["density"], rec["n"], rec["power"],
                                            rec["seed"]))
            for k in COMPARE:
                self.assertTrue(close(got[k], rec[k]), (rec["sf"], k, got[k], rec[k]))
            self.assertEqual(got["no_link_at_own_sf"], rec["no_direct_link"])

    def test_2_sf_choice_is_lowest_meeting_rule(self):
        for strat, m in A.ADAPTIVE.items():
            s = AdaptiveSimulation(AdaptiveConfig(strat, "D2", 3.5, "P1", 3))
            for h in range(1, s.n_nodes):
                p, sf = s.rx[h][HELP], s.node_sf[h]
                ok = [x for x in A.SFS if p >= L.SENSITIVITY_DBM[x] + m]
                self.assertEqual(sf, ok[0] if ok else 12)

    def _two_senders(self, sf_a, sf_b):
        s = bare()
        s.node_sf = [12, sf_a, sf_b] + s.node_sf[3:]
        s.rx[1][HELP] = s.rx[HELP][1] = -100.0
        s.rx[2][HELP] = s.rx[HELP][2] = -100.0
        got = []
        s.deliver = lambda r, t, p: got.append((r, p.msg))
        pa = Packet("status", 1, ("s", 1, 0), 0, L.STATUS_BYTES)
        pb = Packet("status", 2, ("s", 2, 0), 0, L.STATUS_BYTES)
        s._on_tx_start(0.0, (1, pa))
        s._on_tx_start(0.0, (2, pb))
        for tx in list(s.recent):
            s._on_tx_end(tx.end, tx)
        return [g for g in got if g[0] == HELP]

    def test_3_orthogonal_sfs(self):
        self.assertEqual(sorted(self._two_senders(7, 9)), [(HELP, 1), (HELP, 2)])
        self.assertEqual(self._two_senders(7, 7), [])

    def test_4_household_hears_only_own_sf(self):
        s = bare()
        s.node_sf = [12, 7, 9] + s.node_sf[3:]
        s.rx[1][2] = s.rx[2][1] = -90.0
        got = []
        s.deliver = lambda r, t, p: got.append(r)
        s._on_tx_start(0.0, (1, Packet("status", 1, ("s", 1, 0), 0, L.STATUS_BYTES)))
        tx = s.recent[-1]
        s._on_tx_end(tx.end, tx)
        self.assertNotIn(2, got)

    def test_5_airtime_at_sender_sf(self):
        s = AdaptiveSimulation(AdaptiveConfig("ASF3", "D2", 3.5, "P2", 2))
        s.run()
        self.assertGreater(len(set(s.node_sf[1:])), 1)
        for t, node, kind, uid, sf in s.log:
            expected = s.node_sf[node] if node != HELP else None
            if expected is not None:
                self.assertEqual(sf, expected)
        for node, hist in enumerate(s.history):
            for _, d in hist:
                self.assertIn(round(d, 9), {round(v, 9) for v in s.air.values()})
        # receipts go out at the SF of the household they are for
        receipts = [sf for t, node, kind, uid, sf in s.log if node == HELP]
        self.assertTrue(receipts)
        self.assertTrue(set(receipts) <= set(s.node_sf[1:]))
        for h in range(1, s.n_nodes):
            rp = Packet("receipt", h, ("r", 0), 0, L.RECEIPT_BYTES)
            self.assertEqual(s.sf_of(HELP, rp), s.node_sf[h])

    def test_6_duty_cycle_and_determinism(self):
        for strat in A.STRATEGIES:
            c = AdaptiveConfig(strat, "D2", 4.0, "P1", 5)
            s = AdaptiveSimulation(c)
            r1 = s.run()
            self.assertLessEqual(s.max_duty_use(), s.duty + 1e-9)
            self.assertEqual(r1, A.simulate(c))


if __name__ == "__main__":
    unittest.main()
