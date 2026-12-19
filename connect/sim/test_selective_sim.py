"""Checks that P-005 section 5 requires before the grid is run.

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
import selective_sim as S  # noqa: E402
from selective_sim import SelectiveConfig, SelectiveSimulation  # noqa: E402

P004 = HERE.parents[1] / "evidence" / "sim" / "P-004" / "2026-12-19_run1" / "runs.jsonl"


def close(a, b):
    if isinstance(b, float) and a is not None:
        return math.isclose(a, b, rel_tol=1e-9, abs_tol=1e-9)
    return a == b


class PreRegisteredChecks(unittest.TestCase):
    def test_1_a_and_d_reproduce_p004(self):
        rows = [json.loads(l) for l in P004.read_text(encoding="utf-8").splitlines()]
        for sc in ("A", "D"):
            sample = [r for r in rows if r["scenario"] == sc][::30][:12]
            self.assertEqual(len(sample), 12)
            for rec in sample:
                got = S.simulate(SelectiveConfig(sc, rec["density"], rec["n"], rec["power"], rec["sf"],
                                                 rec["seed"], k=rec["k"], gain_db=rec["gain_db"]))
                for key, value in rec.items():
                    if key == "run_time_s":
                        continue
                    self.assertTrue(close(got[key], value), (sc, key, got[key], value))

    def _traced(self, sc):
        sim = SelectiveSimulation(sc)
        heard, decisions = {}, []
        deliver, check = sim.deliver, sim._on_relay_check

        def d(r, t, p):
            if sim.is_biz(r) and p.kind == "receipt":
                heard.setdefault((r, p.msg), t)
            deliver(r, t, p)

        def c(t, data):
            r, p = data
            before = len(sim.status_forwarded[r]), p.msg in sim.status_forwarded[r]
            check(t, data)
            decisions.append((r, p.msg, t, p.msg in sim.status_forwarded[r] and not before[1]))
        sim.deliver, sim._on_relay_check = d, c
        sim.run()
        return sim, heard, decisions

    def test_2_no_forward_after_overheard_receipt(self):
        for sc in (SelectiveConfig("E", "D1", 3.5, "P2", 9, 1, k=6, gain_db=10),
                   SelectiveConfig("F", "D2", 4.0, "P1", 7, 2, k=6, gain_db=10)):
            sim, heard, decisions = self._traced(sc)
            self.assertTrue(decisions)
            for r, h, t, forwarded in decisions:
                if forwarded:
                    self.assertFalse((r, h) in heard and heard[(r, h)] <= t, (r, h))

    def test_3_receipts_only_for_forwarded_status(self):
        receipt_msgs = {}
        sim = SelectiveSimulation(SelectiveConfig("F", "D2", 4.0, "P1", 7, 2, k=6, gain_db=10))
        send = sim.send

        def spy(node, t, p):
            if sim.is_biz(node) and p.kind == "receipt":
                receipt_msgs.setdefault(node, set()).add(p.msg)
            send(node, t, p)
        sim.send = spy
        sim.run()
        self.assertTrue(receipt_msgs)
        for node, msgs in receipt_msgs.items():
            self.assertTrue(msgs <= sim.status_forwarded[node], node)

    def test_4_f_has_no_business_traffic_on_citizen_channel(self):
        sim = SelectiveSimulation(SelectiveConfig("F", "D1", 3.5, "P1", 9, 3, k=6, gain_db=10))
        r = sim.run()
        self.assertFalse(any(e[2] == "biz" for e in sim.log))
        self.assertIsNone(r["biz_delivery"])
        self.assertEqual(S.R.BIZ_MESSAGES, 3)  # restored after the run

    def test_5_duty_cycle_and_determinism(self):
        sc = SelectiveConfig("E", "D1", 2.7, "P1", 12, 4, k=6, gain_db=10)
        sim = SelectiveSimulation(sc)
        sim.run()
        budget = L.POWER[sc.power][1] * L.DUTY_WINDOW_S
        for hist in sim.history:
            for s, _ in hist:
                self.assertLessEqual(sum(d for s2, d in hist if s - L.DUTY_WINDOW_S < s2 <= s), budget + 1e-6)
        a = json.dumps(S.simulate(sc), sort_keys=True)
        self.assertEqual(a, json.dumps(S.simulate(sc), sort_keys=True))


if __name__ == "__main__":
    unittest.main()
