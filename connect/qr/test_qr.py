"""Checks of P-007 section 5, run before the grid.

    python -m pip install -r connect/qr/requirements-p007.txt
    python -m unittest discover -s connect/qr -v
"""

from __future__ import annotations

import random
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import base45  # noqa: E402
import qr_experiment as X  # noqa: E402


class Base45(unittest.TestCase):
    def test_rfc9285_examples(self):
        # RFC 9285 section 4.3 (encoding) and 4.4 (decoding).
        self.assertEqual(base45.encode(b"AB"), "BB8")
        self.assertEqual(base45.encode(b"Hello!!"), "%69 VD92EX0")
        self.assertEqual(base45.encode(b"base-45"), "UJCLQE7W581")
        self.assertEqual(base45.decode("QED8WEX0"), b"ietf!")

    def test_round_trip(self):
        rng = random.Random(7)
        for _ in range(1000):
            data = bytes(rng.randrange(256) for _ in range(rng.randrange(0, 300)))
            self.assertEqual(base45.decode(base45.encode(data)), data)

    def test_rejects_invalid(self):
        for bad in ("A", "GGW", "a00", ":::"):
            with self.assertRaises(ValueError):
                base45.decode(bad)


class Experiment(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.w = X.world()
        cls.msgs = X.messages(cls.w)

    def test_sizes(self):
        self.assertEqual({k: len(v) for k, v in self.msgs.items()},
                         {"M1": 85, "M2": 133, "M3": 205, "M4": 81})

    def test_clean_messages_verify(self):
        for m, data in self.msgs.items():
            self.assertTrue(X.verify(m, data, self.w), m)

    def test_level0_all_combinations_read(self):
        for m, data in self.msgs.items():
            for enc in X.ENCODINGS:
                for lvl in X.LEVELS:
                    qr = X.make_qr(data, enc, lvl)
                    self.assertEqual(qr.error.upper(), lvl)
                    got = X.decode(X.render(qr), enc)
                    self.assertEqual(got, data, (m, enc, lvl))
                    self.assertTrue(X.verify(m, got, self.w))

    def test_same_seed_same_image(self):
        qr = X.make_qr(self.msgs["M3"], "B", "M")
        img = X.render(qr)
        n = qr.symbol_size(scale=1, border=0)[0]
        for fam in X.FAMILIES:
            for d in (1, 2, 3):
                a = X.damage(img, fam, d, X.rng_for(5, "M3", "B", "M", fam, d), n)
                b = X.damage(img, fam, d, X.rng_for(5, "M3", "B", "M", fam, d), n)
                self.assertEqual(X.image_hash(a), X.image_hash(b))

    def test_tamper_is_read_but_rejected(self):
        for m, data in self.msgs.items():
            t = bytearray(data)
            t[len(t) // 2] ^= 0x01
            t = bytes(t)
            for enc in X.ENCODINGS:
                got = X.decode(X.render(X.make_qr(t, enc, "M")), enc)
                self.assertEqual(got, t, (m, enc))
                self.assertFalse(X.verify(m, got, self.w), (m, enc))


if __name__ == "__main__":
    unittest.main()
