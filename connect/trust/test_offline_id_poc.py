"""Tests for the offline identity proof of concept (sprint 01, WP2)."""

import random
import sys
import unittest
from pathlib import Path

try:
    from cryptography.hazmat.primitives.asymmetric import ed25519, mldsa  # noqa: F401
except Exception:  # missing, too old or broken; only this PoC needs pyca/cryptography
    raise unittest.SkipTest("needs cryptography with ML-DSA support: pip install -r connect/trust/requirements-poc.txt")

sys.path.insert(0, str(Path(__file__).resolve().parent))
import offline_id_poc as P  # noqa: E402

CLAIMS = {"navn": "Eksempel Borger", "rolle": "borger", "kommune": "Eksempel Kommune"}


def setup(scheme="hybrid44"):
    rng = random.Random(1)
    iss, holder = P.Signer.new(scheme), P.Signer.new("ed25519")
    cred, salts = P.issue(iss, b"ISSUER01", holder.public(), CLAIMS, 100, 1000, 5, rng)
    ch = b"c" * 16
    pres = P.present(cred, salts, CLAIMS, ["rolle"], holder, ch)
    return iss, holder, cred, salts, ch, pres


class TestPoc(unittest.TestCase):
    def test_verified_and_selective(self):
        iss, _, _, _, ch, pres = setup()
        view = P.read_status_list(P.make_status_list(iss, 100, {9}, 200), "hybrid44", iss.public())
        r, d = P.check_presentation(pres, "hybrid44", {b"ISSUER01": iss.public()}, "ed25519", ch, 300, view, 3600)
        self.assertEqual((r, d), ("verified", {"rolle": "borger"}))

    def test_revoked(self):
        iss, _, _, _, ch, pres = setup()
        view = P.read_status_list(P.make_status_list(iss, 100, {5}, 200), "hybrid44", iss.public())
        self.assertEqual(P.check_presentation(pres, "hybrid44", {b"ISSUER01": iss.public()}, "ed25519", ch, 300, view, 3600)[0], "rejected")

    def test_stale_status_cannot_confirm(self):
        iss, _, _, _, ch, pres = setup()
        view = P.read_status_list(P.make_status_list(iss, 100, set(), 200), "hybrid44", iss.public())
        self.assertEqual(P.check_presentation(pres, "hybrid44", {b"ISSUER01": iss.public()}, "ed25519", ch, 900, view, 600)[0], "cannot confirm")

    def test_tampered_disclosure_rejected(self):
        iss, _, _, _, ch, pres = setup()
        bad = pres.replace(b"borger", b"myndig")
        view = P.read_status_list(P.make_status_list(iss, 100, set(), 200), "hybrid44", iss.public())
        self.assertEqual(P.check_presentation(bad, "hybrid44", {b"ISSUER01": iss.public()}, "ed25519", ch, 300, view, 3600)[0], "rejected")

    def test_hybrid_needs_both(self):
        iss = P.Signer.new("hybrid44")
        sig = bytearray(iss.sign(b"m"))
        sig[100] ^= 1                                   # break only the ML-DSA part
        self.assertFalse(P.verify("hybrid44", iss.public(), b"m", bytes(sig)))

    def test_wrong_challenge_rejected(self):
        iss, _, _, _, ch, pres = setup()
        view = P.read_status_list(P.make_status_list(iss, 100, set(), 200), "hybrid44", iss.public())
        self.assertEqual(P.check_presentation(pres, "hybrid44", {b"ISSUER01": iss.public()}, "ed25519", b"x" * 16, 300, view, 3600)[0], "rejected")

    def test_delegation_scope_and_expiry(self):
        principal, agent = P.Signer.new("ed25519"), P.Signer.new("ed25519")
        d = P.delegate(principal, b"h" * 32, agent.public(), ["hente medicin"], 500)
        self.assertEqual(P.check_delegation(d, "ed25519", principal.public(), b"h" * 32, "hente medicin", 400), "verified")
        self.assertEqual(P.check_delegation(d, "ed25519", principal.public(), b"h" * 32, "betale", 400), "rejected")
        self.assertEqual(P.check_delegation(d, "ed25519", principal.public(), b"h" * 32, "hente medicin", 600), "rejected")


if __name__ == "__main__":
    unittest.main()
