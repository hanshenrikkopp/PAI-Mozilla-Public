"""PAI Connect compact capsule, format version 1 (step S1, draft for review).

A capsule is one short, signed crisis message small enough for a single LoRa
packet (at most 255 bytes). The layout is specified in README.md in this
folder. This module encodes and decodes capsules and implements the checks a
receiving device makes: format, sender, signature, freshness, replay and the
rule that health information is never sent in clear text.

Run `python connect/capsule/capsule.py` to print the sizes and LoRa airtimes,
or `python connect/capsule/capsule.py --write-vectors` to regenerate the
deterministic test vectors in vectors/capsule_v1.json.
"""

from __future__ import annotations

import enum
import hashlib
import json
import math
import os
import struct
import sys
from dataclasses import dataclass, field
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import primitives as pr  # noqa: E402

VERSION = 1
SIGNATURE_CONTEXT = b"PAI-capsule-v1"
KDF_INFO = b"PAI-capsule-v1 key+nonce"
SIGNATURE_SIZE = 64
HEADER_SIZE = 20
RELATED_SIZE = 4
CLEAR_BODY_SIZE = 1
ENCRYPTED_BODY_SIZE = 32 + 1 + 16  # ephemeral X25519 key, preset, AEAD tag
LORA_MAX_PAYLOAD = 255


class Kind(enum.IntEnum):
    STATUS = 0      # "I am OK", "Help wanted", ...
    REPLY = 1       # answer to a status message
    RECEIPT = 2     # "received", carries the related message id
    AUTHORITY = 3   # message from an authority or health personnel (trust chain: step S3)


class Flag(enum.IntFlag):
    ENCRYPTED = 0x01
    PRIORITY = 0x02
    ACK_REQUESTED = 0x04


KNOWN_FLAGS = Flag.ENCRYPTED | Flag.PRIORITY | Flag.ACK_REQUESTED

# Preset codes. The four status codes are the project lead's examples; all
# others, and the final wording, are open for decision.
STATUS_PRESETS = {
    0x01: "Er OK",
    0x02: "Hjælp ønskes",
    0x03: "Mangler medicin",
    0x04: "Akut hjælp ønskes",
}
REPLY_PRESETS = {
    0x01: "Hjælp er på vej",
    0x02: "Kan ikke hjælpe lige nu",
}
# Presets that reveal health information: never allowed in clear text.
SENSITIVE_STATUS = {0x03}


class Verdict(enum.Enum):
    ACCEPTED = "accepted"
    MALFORMED = "malformed"
    UNKNOWN_SENDER = "not verifiable: unknown sender key"
    BAD_SIGNATURE = "rejected: signature does not verify"
    EXPIRED = "rejected: too old"
    FROM_FUTURE = "rejected: time is in the future"
    REPLAY = "rejected: already received"
    NOT_FOR_ME = "encrypted for someone else"
    POLICY_VIOLATION = "rejected: health information in clear text"


# --------------------------------------------------------------------------
# Keys
# --------------------------------------------------------------------------

@dataclass(frozen=True)
class Identity:
    """A person's or a device's key pair: Ed25519 to sign, X25519 to receive."""
    sign_secret: bytes
    box_secret: bytes

    @classmethod
    def from_seed(cls, seed: bytes) -> "Identity":
        """Deterministic identity for tests and vectors only."""
        return cls(hashlib.sha256(b"sign|" + seed).digest(),
                   hashlib.sha256(b"box|" + seed).digest())

    @classmethod
    def generate(cls) -> "Identity":
        return cls(os.urandom(32), os.urandom(32))

    @property
    def sign_public(self) -> bytes:
        return pr.ed25519_public_key(self.sign_secret)

    @property
    def box_public(self) -> bytes:
        return pr.x25519_public_key(self.box_secret)

    @property
    def key_id(self) -> bytes:
        return key_id(self.sign_public)


def key_id(sign_public: bytes) -> bytes:
    return hashlib.sha256(sign_public).digest()[:8]


# --------------------------------------------------------------------------
# Encoding
# --------------------------------------------------------------------------

@dataclass(frozen=True)
class Capsule:
    kind: Kind
    flags: Flag
    message_id: int
    time_minutes: int
    sender_key_id: bytes
    area: int
    preset: int
    related_id: int | None = None


def _has_related(kind: Kind) -> bool:
    return kind in (Kind.REPLY, Kind.RECEIPT)


def _header(c: Capsule) -> bytes:
    out = bytes([(VERSION << 4) | int(c.kind), int(c.flags)])
    out += struct.pack(">II", c.message_id, c.time_minutes)
    out += c.sender_key_id
    out += struct.pack(">H", c.area)
    if _has_related(c.kind):
        out += struct.pack(">I", c.related_id)
    return out


def _derive(shared: bytes, ephemeral_public: bytes, recipient_public: bytes) -> tuple[bytes, bytes]:
    okm = pr.hkdf_sha256(shared, ephemeral_public + recipient_public, KDF_INFO, 44)
    return okm[:32], okm[32:]


def encode(sender: Identity, *, kind: Kind, preset: int, message_id: int, time_minutes: int,
           area: int = 0, flags: Flag = Flag(0), related_id: int | None = None,
           recipient_box_public: bytes | None = None,
           ephemeral_secret: bytes | None = None) -> bytes:
    """Build a signed capsule. Give recipient_box_public to encrypt the preset."""
    if _has_related(kind) != (related_id is not None):
        raise ValueError("related_id is required for replies and receipts and not allowed otherwise")
    encrypt = recipient_box_public is not None
    if kind == Kind.STATUS and preset in SENSITIVE_STATUS and not encrypt:
        raise ValueError("health information must be encrypted to a chosen recipient")
    flags = (flags | Flag.ENCRYPTED) if encrypt else (flags & ~Flag.ENCRYPTED)
    capsule = Capsule(kind, flags, message_id, time_minutes, sender.key_id, area, preset, related_id)
    header = _header(capsule)
    if encrypt:
        eph_secret = ephemeral_secret if ephemeral_secret is not None else os.urandom(32)
        eph_public = pr.x25519_public_key(eph_secret)
        shared = pr.x25519(eph_secret, recipient_box_public)
        if shared == bytes(32):
            raise ValueError("invalid recipient key")
        key, nonce = _derive(shared, eph_public, recipient_box_public)
        ciphertext, tag = pr.aead_encrypt(key, nonce, bytes([preset]), header + eph_public)
        body = eph_public + ciphertext + tag
    else:
        body = bytes([preset])
    unsigned = header + body
    return unsigned + pr.ed25519_sign(sender.sign_secret, SIGNATURE_CONTEXT + unsigned)


def expected_size(kind: Kind, encrypted: bool) -> int:
    return (HEADER_SIZE + (RELATED_SIZE if _has_related(kind) else 0)
            + (ENCRYPTED_BODY_SIZE if encrypted else CLEAR_BODY_SIZE) + SIGNATURE_SIZE)


# --------------------------------------------------------------------------
# Decoding and receiver checks
# --------------------------------------------------------------------------

@dataclass
class Parsed:
    kind: Kind
    flags: Flag
    message_id: int
    time_minutes: int
    sender_key_id: bytes
    area: int
    related_id: int | None
    header: bytes
    body: bytes
    signed_part: bytes
    signature: bytes


def parse(data: bytes) -> Parsed | None:
    """Check the layout only (what a relay may do). No keys needed."""
    if len(data) < HEADER_SIZE + CLEAR_BODY_SIZE + SIGNATURE_SIZE or len(data) > LORA_MAX_PAYLOAD:
        return None
    if data[0] >> 4 != VERSION:
        return None
    try:
        kind = Kind(data[0] & 0x0F)
    except ValueError:
        return None
    flags = Flag(data[1])
    if data[1] & ~int(KNOWN_FLAGS):
        return None
    header_len = HEADER_SIZE + (RELATED_SIZE if _has_related(kind) else 0)
    if len(data) != expected_size(kind, bool(flags & Flag.ENCRYPTED)):
        return None
    message_id, time_minutes = struct.unpack(">II", data[2:10])
    area = struct.unpack(">H", data[18:20])[0]
    related = struct.unpack(">I", data[20:24])[0] if _has_related(kind) else None
    return Parsed(kind, flags, message_id, time_minutes, data[10:18], area, related,
                  data[:header_len], data[header_len:-SIGNATURE_SIZE], data[:-SIGNATURE_SIZE],
                  data[-SIGNATURE_SIZE:])


@dataclass
class Result:
    verdict: Verdict
    capsule: Capsule | None = None
    sender_name: str | None = None

    @property
    def text(self) -> str | None:
        if self.capsule is None:
            return None
        table = REPLY_PRESETS if self.capsule.kind == Kind.REPLY else STATUS_PRESETS
        if self.capsule.kind == Kind.RECEIPT:
            return "Modtaget"
        return table.get(self.capsule.preset, f"ukendt kode {self.capsule.preset}")


@dataclass
class Receiver:
    """One device's view: its own keys, its trusted contacts and what it has seen."""
    identity: Identity
    contacts: dict[bytes, tuple[bytes, str]] = field(default_factory=dict)
    max_age_minutes: int = 24 * 60
    max_future_minutes: int = 5
    seen: dict[tuple[bytes, int], int] = field(default_factory=dict)

    def trust(self, name: str, sign_public: bytes) -> None:
        self.contacts[key_id(sign_public)] = (sign_public, name)

    def receive(self, data: bytes, now_minutes: int) -> Result:
        p = parse(data)
        if p is None:
            return Result(Verdict.MALFORMED)
        contact = self.contacts.get(p.sender_key_id)
        if contact is None:
            return Result(Verdict.UNKNOWN_SENDER)
        sign_public, name = contact
        if not pr.ed25519_verify(sign_public, SIGNATURE_CONTEXT + p.signed_part, p.signature):
            return Result(Verdict.BAD_SIGNATURE)
        self._forget_old(now_minutes)
        if p.time_minutes > now_minutes + self.max_future_minutes:
            return Result(Verdict.FROM_FUTURE)
        if now_minutes - p.time_minutes > self.max_age_minutes:
            return Result(Verdict.EXPIRED)
        if (p.sender_key_id, p.message_id) in self.seen:
            return Result(Verdict.REPLAY)
        if p.flags & Flag.ENCRYPTED:
            preset = self._decrypt(p)
            if preset is None:
                return Result(Verdict.NOT_FOR_ME)
        else:
            preset = p.body[0]
            if p.kind == Kind.STATUS and preset in SENSITIVE_STATUS:
                return Result(Verdict.POLICY_VIOLATION)
        self.seen[(p.sender_key_id, p.message_id)] = p.time_minutes
        capsule = Capsule(p.kind, p.flags, p.message_id, p.time_minutes, p.sender_key_id,
                          p.area, preset, p.related_id)
        return Result(Verdict.ACCEPTED, capsule, name)

    def _decrypt(self, p: Parsed) -> int | None:
        eph_public, ciphertext, tag = p.body[:32], p.body[32:33], p.body[33:]
        shared = pr.x25519(self.identity.box_secret, eph_public)
        if shared == bytes(32):
            return None
        key, nonce = _derive(shared, eph_public, self.identity.box_public)
        plain = pr.aead_decrypt(key, nonce, ciphertext, tag, p.header + eph_public)
        return None if plain is None else plain[0]

    def _forget_old(self, now_minutes: int) -> None:
        # Entries older than the age limit cannot be replayed anyway: they fail as EXPIRED.
        limit = now_minutes - self.max_age_minutes
        for k in [k for k, t in self.seen.items() if t < limit]:
            del self.seen[k]


# --------------------------------------------------------------------------
# LoRa airtime (Semtech AN1200.13), a calculation used to compare sizes
# --------------------------------------------------------------------------

def lora_airtime_s(payload: int, sf: int, bw_hz: int = 125_000, cr: int = 1,
                   preamble: int = 8, explicit_header: bool = True, crc: bool = True) -> float:
    t_sym = (2 ** sf) / bw_hz
    de = 1 if t_sym > 0.016 else 0
    ih = 0 if explicit_header else 1
    num = 8 * payload - 4 * sf + 28 + 16 * int(crc) - 20 * ih
    n_payload = 8 + max(math.ceil(num / (4 * (sf - 2 * de))) * (cr + 4), 0)
    return (preamble + 4.25) * t_sym + n_payload * t_sym


# --------------------------------------------------------------------------
# Deterministic test vectors
# --------------------------------------------------------------------------

VECTOR_PATH = Path(__file__).resolve().parent / "vectors" / "capsule_v1.json"
VECTOR_TIME = 29_400_000  # minutes since 1970-01-01 (= 2025-11-24 16:00 UTC), arbitrary


def build_vectors() -> list[dict]:
    alice = Identity.from_seed(b"PAI test vector: Alice")
    helper = Identity.from_seed(b"PAI test vector: Helper")
    cases = [
        ("status, clear, Er OK", dict(kind=Kind.STATUS, preset=0x01)),
        ("status, clear, Hjaelp oensket, priority", dict(kind=Kind.STATUS, preset=0x02, flags=Flag.PRIORITY)),
        ("status, encrypted, Mangler medicin", dict(kind=Kind.STATUS, preset=0x03, encrypt=True)),
        ("status, clear, Akut hjaelp, ack requested", dict(kind=Kind.STATUS, preset=0x04,
                                                           flags=Flag.PRIORITY | Flag.ACK_REQUESTED)),
        ("receipt, clear", dict(kind=Kind.RECEIPT, preset=0x00, related_id=0x0A0B0C0D)),
        ("reply, encrypted, Hjaelp er paa vej", dict(kind=Kind.REPLY, preset=0x01,
                                                    related_id=0x0A0B0C0D, encrypt=True)),
    ]
    vectors = []
    for i, (name, spec) in enumerate(cases):
        spec = dict(spec)
        encrypt = spec.pop("encrypt", False)
        eph = hashlib.sha256(b"PAI test vector: ephemeral %d" % i).digest()
        data = encode(alice, message_id=0x1000 + i, time_minutes=VECTOR_TIME + i, area=0x0042,
                      recipient_box_public=helper.box_public if encrypt else None,
                      ephemeral_secret=eph if encrypt else None, **spec)
        vectors.append({"name": name, "size": len(data), "capsule_hex": data.hex(),
                        "ephemeral_secret_hex": eph.hex() if encrypt else None,
                        "expected_preset": spec["preset"]})
    return [{
        "format": "PAI capsule v1",
        "warning": "Test keys derived from public seeds. Never use them for real messages.",
        "sender_seed": "PAI test vector: Alice",
        "sender_sign_public_hex": alice.sign_public.hex(),
        "sender_key_id_hex": alice.key_id.hex(),
        "recipient_seed": "PAI test vector: Helper",
        "recipient_box_public_hex": helper.box_public.hex(),
        "receive_time_minutes": VECTOR_TIME + 10,
    }] + vectors


def _report() -> None:
    print("PAI capsule v1: sizes and LoRa airtime (BW 125 kHz, CR 4/5, preamble 8; calculated)")
    print(f"{'capsule':34} {'bytes':>5}  " + "  ".join(f"SF{sf:<2}" for sf in (7, 9, 11, 12)))
    for label, kind, enc in [("status, clear", Kind.STATUS, False),
                             ("status, encrypted", Kind.STATUS, True),
                             ("reply or receipt, clear", Kind.RECEIPT, False),
                             ("reply or receipt, encrypted", Kind.REPLY, True)]:
        n = expected_size(kind, enc)
        times = "  ".join(f"{lora_airtime_s(n, sf):4.2f}" for sf in (7, 9, 11, 12))
        print(f"{label:34} {n:5}  {times}")


if __name__ == "__main__":
    if "--write-vectors" in sys.argv:
        VECTOR_PATH.parent.mkdir(exist_ok=True)
        VECTOR_PATH.write_text(json.dumps(build_vectors(), indent=2) + "\n", encoding="utf-8")
        print(f"wrote {VECTOR_PATH}")
    else:
        _report()
