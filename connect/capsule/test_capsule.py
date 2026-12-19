"""Tests for the PAI capsule v1 (step S1). Standard library only.

Run from the repository root:  python -m unittest discover -s connect/capsule -v
If the `cryptography` package is installed, the primitives are also compared
with that independent implementation; otherwise those tests are skipped.
"""

import json
import os
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import capsule as cap  # noqa: E402
import primitives as pr  # noqa: E402
from capsule import Flag, Identity, Kind, Receiver, Verdict  # noqa: E402

THIRD = HERE / "vectors" / "third_party"
T0 = 29_400_000


def _blocks(path):
    block = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            if block:
                yield block
                block = {}
            continue
        key, _, value = line.partition("=")
        block[key.strip()] = value.strip()
    if block:
        yield block


class PublishedVectors(unittest.TestCase):
    def test_ed25519_sign_input_vectors(self):
        lines = (THIRD / "ed25519_sign_first32.input").read_text().splitlines()
        self.assertEqual(len(lines), 32)
        for line in lines:
            sk, pk, msg, sm, _ = line.split(":")
            sk, pk, msg = bytes.fromhex(sk)[:32], bytes.fromhex(pk), bytes.fromhex(msg)
            sig = bytes.fromhex(sm)[:64]
            self.assertEqual(pr.ed25519_public_key(sk), pk)
            self.assertEqual(pr.ed25519_sign(sk, msg), sig)
            self.assertTrue(pr.ed25519_verify(pk, msg, sig))

    def test_x25519_rfc7748(self):
        n = 0
        for b in _blocks(THIRD / "x25519_rfc7748.txt"):
            out = pr.x25519(bytes.fromhex(b["INPUT_SCALAR"]), bytes.fromhex(b["INPUT_U"]))
            self.assertEqual(out.hex(), b["OUTPUT_U"])
            n += 1
        self.assertEqual(n, 3)

    def test_chacha20poly1305_vectors(self):
        n = 0
        for b in _blocks(THIRD / "chacha20poly1305_openssl.txt"):
            key, nonce = bytes.fromhex(b["Key"]), bytes.fromhex(b["IV"])
            aad, pt = bytes.fromhex(b["AAD"]), bytes.fromhex(b["Plaintext"])
            ct, tag = bytes.fromhex(b["Ciphertext"]), bytes.fromhex(b["Tag"])
            got = pr.aead_decrypt(key, nonce, ct, tag, aad)
            if b.get("Result") == "CIPHERFINAL_ERROR":
                self.assertIsNone(got)
            else:
                self.assertEqual(got, pt)
                self.assertEqual(pr.aead_encrypt(key, nonce, pt, aad), (ct, tag))
            n += 1
        self.assertEqual(n, 5)


class CrossCheck(unittest.TestCase):
    """Compare with pyca/cryptography (OpenSSL) when it is installed."""

    def setUp(self):
        try:
            import cryptography  # noqa: F401
        except ImportError:
            self.skipTest("cryptography not installed")

    def test_random_inputs_match(self):
        from cryptography.hazmat.primitives import hashes
        from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
        from cryptography.hazmat.primitives.asymmetric.x25519 import X25519PrivateKey, X25519PublicKey
        from cryptography.hazmat.primitives.ciphers.aead import ChaCha20Poly1305
        from cryptography.hazmat.primitives.kdf.hkdf import HKDF
        for i in range(25):
            a, b, msg, aad = os.urandom(32), os.urandom(32), os.urandom(i * 11), os.urandom(i)
            self.assertEqual(pr.ed25519_sign(a, msg), Ed25519PrivateKey.from_private_bytes(a).sign(msg))
            pub_b = X25519PrivateKey.from_private_bytes(b).public_key().public_bytes_raw()
            self.assertEqual(pr.x25519_public_key(b), pub_b)
            self.assertEqual(pr.x25519(a, pub_b), X25519PrivateKey.from_private_bytes(a).exchange(
                X25519PublicKey.from_public_bytes(pub_b)))
            nonce = os.urandom(12)
            ct, tag = pr.aead_encrypt(a, nonce, msg, aad)
            self.assertEqual(ct + tag, ChaCha20Poly1305(a).encrypt(nonce, msg, aad))
            self.assertEqual(pr.hkdf_sha256(a, b, b"info", 44),
                             HKDF(hashes.SHA256(), 44, b, b"info").derive(a))


class CapsuleTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.alice = Identity.from_seed(b"alice")
        cls.helper = Identity.from_seed(b"helper")
        cls.mallory = Identity.from_seed(b"mallory")

    def receiver(self, identity=None):
        r = Receiver(identity or self.helper)
        r.trust("Alice", self.alice.sign_public)
        return r

    def status(self, preset=0x01, msg_id=7, t=T0, encrypt_to=None, **kw):
        return cap.encode(self.alice, kind=Kind.STATUS, preset=preset, message_id=msg_id,
                          time_minutes=t, area=5, recipient_box_public=encrypt_to, **kw)

    # Size --------------------------------------------------------------
    def test_sizes_fit_one_lora_packet(self):
        self.assertEqual(len(self.status()), 85)
        self.assertEqual(len(self.status(0x03, encrypt_to=self.helper.box_public)), 133)
        receipt = cap.encode(self.alice, kind=Kind.RECEIPT, preset=0, message_id=1,
                             time_minutes=T0, related_id=7)
        self.assertEqual(len(receipt), 89)
        for kind in Kind:
            for enc in (False, True):
                self.assertLessEqual(cap.expected_size(kind, enc), cap.LORA_MAX_PAYLOAD)

    def test_airtime_matches_concept_table(self):
        # Values for 85 bytes published in docs/connect/CONCEPT.md section 4.
        for sf, seconds in ((7, 0.15), (9, 0.49), (11, 1.89), (12, 3.45)):
            self.assertAlmostEqual(cap.lora_airtime_s(85, sf), seconds, delta=0.005)

    # Round trips -------------------------------------------------------
    def test_every_status_preset_round_trips(self):
        r = self.receiver()
        for i, preset in enumerate(cap.STATUS_PRESETS):
            encrypt = self.helper.box_public if preset in cap.SENSITIVE_STATUS else None
            res = r.receive(self.status(preset, msg_id=100 + i, encrypt_to=encrypt), T0)
            self.assertEqual(res.verdict, Verdict.ACCEPTED, preset)
            self.assertEqual(res.capsule.preset, preset)
            self.assertEqual(res.sender_name, "Alice")
            self.assertEqual(res.text, cap.STATUS_PRESETS[preset])

    def test_reply_and_receipt_carry_related_id(self):
        r = self.receiver()
        reply = cap.encode(self.alice, kind=Kind.REPLY, preset=0x01, message_id=2, time_minutes=T0,
                           related_id=0xDEADBEEF, recipient_box_public=self.helper.box_public)
        res = r.receive(reply, T0)
        self.assertEqual(res.verdict, Verdict.ACCEPTED)
        self.assertEqual((res.capsule.related_id, res.text), (0xDEADBEEF, "Hjælp er på vej"))
        receipt = cap.encode(self.alice, kind=Kind.RECEIPT, preset=0, message_id=3, time_minutes=T0,
                             related_id=42)
        self.assertEqual(r.receive(receipt, T0).text, "Modtaget")

    def test_related_id_rules(self):
        with self.assertRaises(ValueError):
            cap.encode(self.alice, kind=Kind.RECEIPT, preset=0, message_id=1, time_minutes=T0)
        with self.assertRaises(ValueError):
            cap.encode(self.alice, kind=Kind.STATUS, preset=1, message_id=1, time_minutes=T0,
                       related_id=1)

    # Health information ------------------------------------------------
    def test_health_preset_cannot_be_encoded_in_clear(self):
        with self.assertRaises(ValueError):
            self.status(0x03)

    def test_health_preset_in_clear_is_rejected_by_receiver(self):
        # A buggy or hostile sender bypasses encode(); the receiver still refuses.
        unsigned = bytes([0x10, 0]) + (9).to_bytes(4, "big") + T0.to_bytes(4, "big") \
            + self.alice.key_id + (5).to_bytes(2, "big") + bytes([0x03])
        data = unsigned + pr.ed25519_sign(self.alice.sign_secret, cap.SIGNATURE_CONTEXT + unsigned)
        self.assertEqual(self.receiver().receive(data, T0).verdict, Verdict.POLICY_VIOLATION)

    def test_encrypted_capsule_hides_preset_from_others(self):
        data = self.status(0x03, encrypt_to=self.helper.box_public)
        other = Receiver(self.mallory)
        other.trust("Alice", self.alice.sign_public)
        self.assertEqual(other.receive(data, T0).verdict, Verdict.NOT_FOR_ME)
        self.assertEqual(self.receiver().receive(data, T0).verdict, Verdict.ACCEPTED)

    def test_two_encryptions_differ(self):
        a = self.status(0x03, encrypt_to=self.helper.box_public)
        b = self.status(0x03, encrypt_to=self.helper.box_public)
        self.assertNotEqual(a, b)  # fresh ephemeral key each time

    # Tampering ---------------------------------------------------------
    def test_any_single_bit_flip_is_rejected(self):
        for data in (self.status(), self.status(0x03, encrypt_to=self.helper.box_public)):
            for i in range(len(data)):
                for bit in (0, 7):
                    bad = bytearray(data)
                    bad[i] ^= 1 << bit
                    res = self.receiver().receive(bytes(bad), T0)
                    self.assertNotEqual(res.verdict, Verdict.ACCEPTED, f"byte {i} bit {bit}")

    def test_truncated_or_extended_is_malformed(self):
        data = self.status()
        r = self.receiver()
        for bad in (data[:-1], data + b"\x00", b"", data[:20], bytes(300)):
            self.assertEqual(r.receive(bad, T0).verdict, Verdict.MALFORMED)

    def test_unknown_version_kind_or_flags_is_malformed(self):
        data = bytearray(self.status())
        for offset, value in ((0, 0x20), (0, 0x14), (1, 0x80)):
            bad = bytearray(data)
            bad[offset] = value
            self.assertEqual(self.receiver().receive(bytes(bad), T0).verdict, Verdict.MALFORMED)

    def test_forged_sender_key_id(self):
        # Mallory signs but writes Alice's key id: the signature check fails.
        forged = cap.encode(self.mallory, kind=Kind.STATUS, preset=4, message_id=1, time_minutes=T0)
        forged = forged[:10] + self.alice.key_id + forged[18:]
        self.assertEqual(self.receiver().receive(forged, T0).verdict, Verdict.BAD_SIGNATURE)

    def test_unknown_sender_is_not_verifiable(self):
        data = cap.encode(self.mallory, kind=Kind.STATUS, preset=1, message_id=1, time_minutes=T0)
        self.assertEqual(self.receiver().receive(data, T0).verdict, Verdict.UNKNOWN_SENDER)

    # Freshness and replay ---------------------------------------------
    def test_replay_is_rejected(self):
        r = self.receiver()
        data = self.status()
        self.assertEqual(r.receive(data, T0).verdict, Verdict.ACCEPTED)
        self.assertEqual(r.receive(data, T0 + 1).verdict, Verdict.REPLAY)

    def test_new_message_id_is_not_replay(self):
        r = self.receiver()
        self.assertEqual(r.receive(self.status(msg_id=1), T0).verdict, Verdict.ACCEPTED)
        self.assertEqual(r.receive(self.status(msg_id=2), T0).verdict, Verdict.ACCEPTED)

    def test_expired_and_future(self):
        r = self.receiver()
        self.assertEqual(r.receive(self.status(t=T0 - 24 * 60 - 1), T0).verdict, Verdict.EXPIRED)
        self.assertEqual(r.receive(self.status(msg_id=8, t=T0 - 24 * 60), T0).verdict,
                         Verdict.ACCEPTED)
        self.assertEqual(r.receive(self.status(msg_id=9, t=T0 + 6), T0).verdict, Verdict.FROM_FUTURE)

    def test_replay_after_window_is_expired_not_accepted(self):
        r = self.receiver()
        data = self.status()
        r.receive(data, T0)
        self.assertEqual(r.receive(data, T0 + 24 * 60 + 1).verdict, Verdict.EXPIRED)
        self.assertEqual(r.seen, {})  # memory was pruned

    def test_forged_capsule_does_not_block_genuine_one(self):
        # Bad signature must not enter the replay memory.
        r = self.receiver()
        good = self.status(msg_id=77)
        bad = bytearray(good)
        bad[-1] ^= 1
        self.assertEqual(r.receive(bytes(bad), T0).verdict, Verdict.BAD_SIGNATURE)
        self.assertEqual(r.receive(good, T0).verdict, Verdict.ACCEPTED)

    def test_relay_can_parse_without_keys(self):
        p = cap.parse(self.status(0x03, encrypt_to=self.helper.box_public))
        self.assertEqual((p.kind, p.area, p.sender_key_id), (Kind.STATUS, 5, self.alice.key_id))
        self.assertTrue(p.flags & Flag.ENCRYPTED)


class PublishedCapsuleVectors(unittest.TestCase):
    def test_vectors_regenerate_identically(self):
        on_disk = json.loads(cap.VECTOR_PATH.read_text(encoding="utf-8"))
        self.assertEqual(on_disk, cap.build_vectors())

    def test_vectors_verify_and_decrypt(self):
        meta, *cases = json.loads(cap.VECTOR_PATH.read_text(encoding="utf-8"))
        recipient = Identity.from_seed(meta["recipient_seed"].encode())
        r = Receiver(recipient)
        r.trust("Alice", bytes.fromhex(meta["sender_sign_public_hex"]))
        self.assertEqual(len(cases), 6)
        for case in cases:
            data = bytes.fromhex(case["capsule_hex"])
            self.assertEqual(len(data), case["size"])
            res = r.receive(data, meta["receive_time_minutes"])
            self.assertEqual(res.verdict, Verdict.ACCEPTED, case["name"])
            self.assertEqual(res.capsule.preset, case["expected_preset"])


if __name__ == "__main__":
    unittest.main()
