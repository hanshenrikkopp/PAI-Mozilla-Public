"""Tests for P-017 (multi_help). Run: python -m unittest connect/sim/test_multi_help.py"""
import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import multi_help as M  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
P010 = ROOT / "evidence/sim/P-010/2026-12-19_run1/runs.jsonl"


class TestMultiHelp(unittest.TestCase):
    def test_counts(self):
        self.assertEqual(M.cell_counts(1000, 9), [112] + [111] * 8)
        self.assertEqual(M.cell_counts(300, 9), [34, 34, 34] + [33] * 6)
        self.assertEqual(sum(M.cell_counts(1000, 4)), 1000)

    def test_seeds(self):
        self.assertEqual(M.cell_seed(7, 1, 0), 7)
        self.assertEqual(M.cell_seed(7, 4, 3), 7003)

    def test_worst_share(self):
        rows = [(0, i, float(i), int(i < 8)) for i in range(10)]
        self.assertEqual(M.worst_share_delivery(rows, 0.2), 0.0)
        self.assertEqual(M.worst_share_delivery(rows, 0.3), 1 / 3)

    def test_h1_reproduces_p010(self):
        """R1 on two seeds; the full check over 240 runs is done by run_p017.py."""
        idx = {}
        for line in P010.read_text().splitlines():
            r = json.loads(line)
            idx[(r["density"], r["n"], r["households"], r["strategy"], r["seed"])] = r
        for seed in (1, 2):
            out, _ = M.simulate(M.MultiConfig("ASF3-C", "D1", 3.5, 1000, 1, seed))
            ref = idx[("D1", 3.5, 1000, "ASF3-C", seed)]
            for k in ("delivery_10min", "delivery_60min", "receipt_ratio"):
                self.assertEqual(out[k], ref[k], (seed, k))

    def test_deterministic_small(self):
        a, ra = M.simulate(M.MultiConfig("SF9-C", "D3", 3.5, 300, 9, 3))
        b, rb = M.simulate(M.MultiConfig("SF9-C", "D3", 3.5, 300, 9, 3))
        self.assertEqual(a, b)
        self.assertEqual(ra, rb)
        self.assertEqual(len(ra), 300)


if __name__ == "__main__":
    unittest.main()
