"""Checks that P-003 section 5 requires before the corpus is run.

Run from the repository root:  python -m unittest discover -s connect/trust -v
"""

import json
import os
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "capsule"))

import run_p003 as R  # noqa: E402
import trust as T  # noqa: E402


class PreRegisteredChecks(unittest.TestCase):
    def test_1_capsule_tests_pass_unchanged(self):
        import test_capsule  # imported directly; nested discover() fails on some Python versions
        suite = unittest.defaultTestLoader.loadTestsFromModule(test_capsule)
        result = unittest.TextTestRunner(stream=open(os.devnull, "w"),
                                         verbosity=0).run(suite)
        self.assertTrue(result.wasSuccessful())
        self.assertGreaterEqual(result.testsRun, 26)

    def test_2_certificate_signature(self):
        w = R.World()
        raw = w.certs[0]
        c = T.parse_certificate(raw)
        self.assertEqual(len(raw), T.CERT_SIZE)
        self.assertTrue(T.pr.ed25519_verify(w.anchor.sign_public, T.CERT_CONTEXT + c.signed_part, c.signature))
        for i in range(len(raw)):
            for bit in (0, 7):
                bad = bytearray(raw)
                bad[i] ^= 1 << bit
                p = T.parse_certificate(bytes(bad))
                if p is None:
                    continue
                self.assertFalse(T.pr.ed25519_verify(w.anchor.sign_public, T.CERT_CONTEXT + p.signed_part,
                                                     p.signature), (i, bit))

    def test_3_corpus_is_deterministic(self):
        a = json.dumps(R.corpus_json(R.build_corpus()[1]), sort_keys=True)
        b = json.dumps(R.corpus_json(R.build_corpus()[1]), sort_keys=True)
        self.assertEqual(a, b)


class Unit(unittest.TestCase):
    def test_sizes(self):
        w = R.World()
        rev = T.make_revocation(w.anchor, 1, R.T0)
        self.assertEqual(len(rev), T.REVOCATION_SIZE)
        self.assertLessEqual(T.CERT_SIZE, 120)

    def test_forged_revocation_is_ignored(self):
        w = R.World()
        d = w.device()
        self.assertFalse(d.add_revocation(T.make_revocation(w.rogue_anchor, 1, R.T0)))
        self.assertEqual(d.revoked, {})

    def test_genuine_message_verifies_once(self):
        w = R.World()
        d = w.device()
        key = w.roles[(R.AREAS[0], T.Role.DOCTOR)]
        m = T.authority_message(key, 0x10, 1, R.T0, R.AREAS[0])
        self.assertEqual(d.receive(m, R.T0)[0], T.Result.VERIFIED)
        self.assertEqual(d.receive(m, R.T0)[0], T.Result.REJECTED)

    def test_national_certificate_covers_every_area(self):
        w = R.World()
        key, cert, _ = w.fresh_cert("national", T.Role.CRISIS_STAFF, T.NATIONAL_AREA)
        d = w.device([cert])
        for i, area in enumerate(R.AREAS):
            m = T.authority_message(key, 0x01, 100 + i, R.T0, area)
            self.assertEqual(d.receive(m, R.T0)[0], T.Result.VERIFIED)


if __name__ == "__main__":
    unittest.main()
