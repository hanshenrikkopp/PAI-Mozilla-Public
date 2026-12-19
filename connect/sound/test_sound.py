"""Checks of P-008 section 5, run before the grid.

    python -m pip install -r connect/sound/requirements-p008.txt
    python -m unittest discover -s connect/sound -v
"""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import sound_experiment as S  # noqa: E402


class Checks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.w = S.world()
        cls.msgs = S.messages(cls.w)

    def test_clean_round_trip(self):
        # Amendment 1: M3 with Normal is a known modem failure and must be reproduced.
        for m, data in self.msgs.items():
            for proto in S.PROTOCOLS:
                got = S.receive(S.channel(S.transmit(data, proto), 1.0, None,
                                          S.rng_for(1, m, proto, "PCM", None)), len(S.parts(data)))
                if (m, proto) == ("M3", "Normal"):
                    self.assertIsNone(got)
                    continue
                self.assertEqual(got, data, (m, proto))
                self.assertTrue(S.verify(m, got, self.w))

    def test_guard_and_truncation(self):
        with self.assertRaises(ValueError):
            S.modulate(bytes(141), "Fast")
        self.assertEqual(len(S.parts(self.msgs["M3"])), 2)
        self.assertFalse(S.verify("M3", self.msgs["M3"][:140], self.w))

    def test_same_seed_same_audio(self):
        a = S.transmit(self.msgs["M1"], "Fastest")
        p = S.signal_power(a)
        x = S.channel(a, p, 10, S.rng_for(3, "M1", "Fastest", "PCM", 10))
        y = S.channel(a, p, 10, S.rng_for(3, "M1", "Fastest", "PCM", 10))
        self.assertEqual(S.audio_hash(x), S.audio_hash(y))

    def test_tamper_is_read_but_rejected(self):
        for m, data in self.msgs.items():
            t = bytearray(data)
            t[len(t) // 2] ^= 0x01
            t = bytes(t)
            got = S.receive(S.channel(S.transmit(t, "Fastest"), 1.0, None,
                                      S.rng_for(1, m, "x", "PCM", None)), len(S.parts(t)))
            self.assertEqual(got, t, m)
            self.assertFalse(S.verify(m, got, self.w), m)

    def test_codec_keeps_length(self):
        a = S.transmit(self.msgs["M4"], "Fastest")
        for codec in S.CODECS:
            b = S.codec_round_trip(a, codec)
            self.assertLessEqual(abs(len(b) - len(a)), int(0.1 * S.RATE), codec)


if __name__ == "__main__":
    unittest.main()
