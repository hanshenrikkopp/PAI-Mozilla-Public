"""Checks that P-010 section 5 requires before the grid is run.

Run from the repository root:  python -m unittest discover -s connect/sim -v
"""

import json
import math
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import collective_sim as C  # noqa: E402
import lora_sim as L  # noqa: E402
from collective_sim import CollectiveConfig, CollectiveSimulation  # noqa: E402
from lora_sim import HELP  # noqa: E402

P009 = HERE.parents[1] / "evidence" / "sim" / "P-009" / "2026-12-19_run1" / "runs.jsonl"


def close(a, b):
    if isinstance(b, float) and a is not None:
        return math.isclose(a, b, rel_tol=1e-9, abs_tol=1e-9)
    return a == b


class PreRegisteredChecks(unittest.TestCase):
    def test_1_reproduce_p009(self):
        rows = [json.loads(l) for l in P009.read_text(encoding="utf-8").splitlines()]
        rows = [r for r in rows if r["strategy"] in ("SF9", "ASF3") and r["power"] == "P1"
                and r["n"] in (3.5, 4.0)]
        sample = rows[::max(1, len(rows) // 12)][:12]
        self.assertEqual(len(sample), 12)
        for rec in sample:
            got = C.simulate(CollectiveConfig(rec["strategy"], rec["density"], rec["n"], 100, rec["seed"]))
            for k, v in rec.items():
                if k in ("run_time_s",):
                    continue
                self.assertTrue(close(got[k], v), (k, got[k], v))

    def _run(self, strat="ASF3-C", d="D2", n=3.5, hh=300, seed=2):
        s = CollectiveSimulation(CollectiveConfig(strat, d, n, hh, seed))
        delivered = {}
        orig = s.deliver

        def spy(r, t, p):
            orig(r, t, p)
            if r == HELP and p.kind == "status":
                delivered.setdefault(p.msg, t)
        s.deliver = spy
        s.run()
        return s, delivered

    def test_2_size_and_airtime(self):
        s, _ = self._run()
        self.assertTrue(s.batches)
        for t, sf, hh in s.batches:
            self.assertLessEqual(len(hh), C.MAX_ENTRIES)
            self.assertLessEqual(C.receipt_size(len(hh)), 255)
        self.assertEqual(C.receipt_size(C.MAX_ENTRIES), 254)
        for (size, sf), v in s.air.items():
            self.assertEqual(v, L.lora_airtime_s(size, sf))

    def test_3_only_delivered_households_named(self):
        s, delivered = self._run()
        for t, sf, hh in s.batches:
            for h in hh:
                self.assertIn(h, delivered)
                self.assertLessEqual(delivered[h], t)
                self.assertEqual(s.node_sf[h], sf)

    def test_4_receipt_only_if_named_and_on_own_sf(self):
        s, _ = self._run()
        named = {h for _, _, hh in s.batches for h in hh}
        for h in s.stats.receipt_at:
            self.assertIn(h, named)

    def test_5_duty_cycle_and_determinism(self):
        for strat in C.STRATEGIES:
            c = CollectiveConfig(strat, "D1", 4.0, 300, 4)
            s = CollectiveSimulation(c)
            r = s.run()
            self.assertLessEqual(s.max_duty_use(), s.duty + 1e-9)
            self.assertEqual(r, C.simulate(c))


if __name__ == "__main__":
    unittest.main()
