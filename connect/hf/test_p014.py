"""Checks of the P-014 pair-hour logic on synthetic data (no network)."""
import random, unittest
from p014_analyse import haversine_km, dclass, pair_hours, cluster_ci

class T(unittest.TestCase):
    def test_distance(self):
        # Copenhagen to Aarhus is about 157 km
        d = haversine_km((55.676, 12.568), (56.157, 10.211))
        self.assertTrue(150 < d < 165, d)

    def test_classes(self):
        self.assertIsNone(dclass(29.9))
        self.assertEqual(dclass(30), "d1")
        self.assertEqual(dclass(150), "d2")
        self.assertEqual(dclass(499), "d3")
        self.assertIsNone(dclass(500))

    def test_pair_hours(self):
        tx = {0: {1: (55.0, 10.0), 2: (55.0, 10.1)}}
        rx = {0: {3: (56.0, 10.0), 1: (55.0, 10.0)}}
        spots = {(0, 1, 3): [-12]}
        got = sorted((t, r, c, ok) for _, t, r, c, ok, _ in pair_hours(tx, rx, spots))
        # (1,1) is the same station; (2,1) is ~6 km (<30) so excluded
        self.assertEqual(got, [(1, 3, "d1", True), (2, 3, "d1", False)])

    def test_ci_brackets(self):
        lo, hi = cluster_ci([(5, 10)] * 20, random.Random(1))
        self.assertEqual((lo, hi), (0.5, 0.5))

if __name__ == "__main__":
    unittest.main()
