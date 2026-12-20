"""Tests for P-020 (shared_sim, endurance). Standard library only."""

import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import endurance as E  # noqa: E402
import shared_sim as S  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]


class TestShared(unittest.TestCase):
    def test_r1_reproduces_p010(self):
        ref = {}
        for line in (ROOT / "evidence/sim/P-010/2026-12-19_run1/runs.jsonl").read_text().splitlines():
            r = json.loads(line)
            ref[(r["density"], r["n"], r["households"], r["strategy"], r["seed"])] = r
        o = S.simulate(S.SharedConfig("D1", 3.5, 1000, 1, "1ch", 0.0, "uniform", 1))
        r = ref[("D1", 3.5, 1000, "ASF3-C", 1)]
        for f in ("delivery_10min", "delivery_60min", "receipt_ratio"):
            self.assertEqual(o[f], r[f])

    def test_failed_help_points_get_no_households(self):
        s = S.SharedSimulation(S.SharedConfig("D1", 3.5, 200, 4, "1ch", 0.5, "uniform", 3))
        self.assertEqual(len(s.failed), 2)
        self.assertTrue(all(s.assoc[h] not in s.failed for h in range(4, s.n_nodes)))

    def test_channels(self):
        s = S.SharedSimulation(S.SharedConfig("D1", 3.5, 100, 4, "2ch", 0.0, "uniform", 1))
        self.assertEqual(s.chan[:4], [0, 1, 1, 0])

    def test_hotspot_concentrates(self):
        s = S.SharedSimulation(S.SharedConfig("D2", 4.0, 400, 9, "Hch", 0.0, "hotspot", 1))
        counts = [sum(1 for h in range(9, s.n_nodes) if s.assoc[h] == i) for i in range(9)]
        self.assertGreater(max(counts), 400 / 9 * 2)

    def test_deterministic(self):
        c = S.SharedConfig("D1", 3.5, 200, 4, "1ch", 0.25, "hotspot", 2)
        self.assertEqual(S.simulate(c), S.simulate(c))


class TestEndurance(unittest.TestCase):
    def test_monotone(self):
        a = E.availability()
        for v in list(a["help_points"].values()) + list(a["devices"].values()):
            self.assertGreaterEqual(v[24], v[72])
            self.assertGreaterEqual(v[72], v[168])

    def test_fail_level(self):
        self.assertEqual(E.nearest_fail_level(1.0), 0.0)
        self.assertEqual(E.nearest_fail_level(0.8), 0.25)
        self.assertEqual(E.nearest_fail_level(0.6), 0.5)


if __name__ == "__main__":
    unittest.main()
