"""Verification of messages from authorities and health personnel (step S3, protocol P-003).

Trust anchors are stored before a crisis. An anchor signs role certificates; a role key signs
authority capsules (capsule v1, kind 3). The catalogue and role policy are placeholders, not a
proposal for what Danish authorities should say. Standard library only.
"""

from __future__ import annotations

import enum
import struct
import sys
from dataclasses import dataclass, field
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "capsule"))
import capsule as cap  # noqa: E402
import primitives as pr  # noqa: E402

CERT_VERSION = 1
CERT_CONTEXT = b"PAI-cert-v1"
REVOKE_CONTEXT = b"PAI-revoke-v1"
CERT_SIZE = 120
REVOCATION_SIZE = 81
NATIONAL_AREA = 0xFFFF


class Role(enum.IntEnum):
    CRISIS_STAFF = 1      # municipal crisis staff
    EMERGENCY = 2         # emergency services
    DOCTOR = 3
    NURSE = 4


# Placeholder catalogue and policy (P-003 §2.1).
CATALOGUE = {
    0x01: "Bliv indendørs og luk vinduer",
    0x02: "Evakuér området",
    0x03: "Drikkevand skal koges",
    0x04: "Hjælpepunkt er åbent",
    0x10: "Lægehjælp er på vej",
    0x11: "Kom til hjælpepunktet for behandling",
}
POLICY = {
    Role.CRISIS_STAFF: {0x01, 0x02, 0x03, 0x04},
    Role.EMERGENCY: {0x01, 0x02, 0x04, 0x10},
    Role.DOCTOR: {0x04, 0x10, 0x11},
    Role.NURSE: {0x10, 0x11},
}


class Result(enum.Enum):
    VERIFIED = "verified"
    NOT_VERIFIABLE = "not verifiable"
    REJECTED = "rejected"


# ------------------------------------------------------------------ certificates

@dataclass(frozen=True)
class Certificate:
    issuer_key_id: bytes
    subject_public: bytes
    role: int
    area: int
    valid_from: int
    valid_to: int
    serial: int
    signed_part: bytes
    signature: bytes

    @property
    def subject_key_id(self) -> bytes:
        return cap.key_id(self.subject_public)


def make_certificate(issuer: cap.Identity, subject_public: bytes, role: int, area: int,
                     valid_from: int, valid_to: int, serial: int) -> bytes:
    body = (bytes([CERT_VERSION]) + issuer.key_id + subject_public + bytes([role])
            + struct.pack(">HIII", area, valid_from, valid_to, serial))
    return body + pr.ed25519_sign(issuer.sign_secret, CERT_CONTEXT + body)


def parse_certificate(data: bytes) -> Certificate | None:
    if len(data) != CERT_SIZE or data[0] != CERT_VERSION:
        return None
    area, vf, vt, serial = struct.unpack(">HIII", data[42:56])
    return Certificate(data[1:9], data[9:41], data[41], area, vf, vt, serial, data[:56], data[56:])


def make_revocation(issuer: cap.Identity, serial: int, time_minutes: int) -> bytes:
    body = bytes([CERT_VERSION]) + issuer.key_id + struct.pack(">II", serial, time_minutes)
    return body + pr.ed25519_sign(issuer.sign_secret, REVOKE_CONTEXT + body)


# ------------------------------------------------------------------ device

@dataclass
class Device:
    anchors: dict[bytes, bytes] = field(default_factory=dict)          # key id -> public key
    certificates: list[bytes] = field(default_factory=list)            # as received
    revoked: dict[tuple[bytes, int], int] = field(default_factory=dict)
    seen: set = field(default_factory=set)
    max_age_minutes: int = 24 * 60
    max_future_minutes: int = 5

    def add_anchor(self, public: bytes) -> None:
        self.anchors[cap.key_id(public)] = public

    def add_revocation(self, data: bytes) -> bool:
        if len(data) != REVOCATION_SIZE or data[0] != CERT_VERSION:
            return False
        issuer = self.anchors.get(data[1:9])
        if issuer is None or not pr.ed25519_verify(issuer, REVOKE_CONTEXT + data[:17], data[17:]):
            return False
        serial, t = struct.unpack(">II", data[9:17])
        self.revoked[(data[1:9], serial)] = t
        return True

    def _certs_for(self, key_id: bytes) -> list[Certificate]:
        out = []
        for raw in self.certificates:
            c = parse_certificate(raw)
            if c is not None and c.subject_key_id == key_id:
                out.append(c)
        return out

    def _certified_role_keys(self) -> set[bytes]:
        return {c.subject_key_id for c in map(parse_certificate, self.certificates) if c}

    def _check_chain(self, c: Certificate) -> tuple[Result, str] | None:
        """None if the certificate is valid as issued; otherwise (result, reason)."""
        anchor = self.anchors.get(c.issuer_key_id)
        if anchor is None:
            if c.issuer_key_id in self._certified_role_keys():
                return Result.REJECTED, "certificate signed by a role key (chain depth 1)"
            return Result.NOT_VERIFIABLE, "certificate from an unknown issuer"
        if not pr.ed25519_verify(anchor, CERT_CONTEXT + c.signed_part, c.signature):
            return Result.REJECTED, "certificate signature does not verify"
        return None

    def receive(self, data: bytes, now: int) -> tuple[Result, str]:
        p = cap.parse(data)
        if p is None:
            return Result.REJECTED, "malformed"
        if p.kind != cap.Kind.AUTHORITY or p.flags & cap.Flag.ENCRYPTED:
            return Result.REJECTED, "not a clear authority message"
        certs = self._certs_for(p.sender_key_id)
        if not certs:
            return Result.NOT_VERIFIABLE, "no certificate for this key"
        code = p.body[0]
        best: tuple[Result, str] | None = None
        for c in certs:
            outcome = self._check(c, p, code, now)
            if outcome is None:
                if (p.sender_key_id, p.message_id) in self.seen:
                    return Result.REJECTED, "replay"
                self.seen.add((p.sender_key_id, p.message_id))
                return Result.VERIFIED, CATALOGUE.get(code, f"code {code}")
            # prefer a rejection with a known issuer over "not verifiable"
            if best is None or (best[0] == Result.NOT_VERIFIABLE and outcome[0] == Result.REJECTED):
                best = outcome
        return best

    def _check(self, c: Certificate, p: cap.Parsed, code: int, now: int):
        chain = self._check_chain(c)
        if chain is not None:
            return chain
        if not pr.ed25519_verify(c.subject_public, cap.SIGNATURE_CONTEXT + p.signed_part, p.signature):
            return Result.REJECTED, "message signature does not verify"
        if not c.valid_from <= p.time_minutes <= c.valid_to:
            return Result.REJECTED, "certificate not valid at the message's time"
        revoked_at = self.revoked.get((c.issuer_key_id, c.serial))
        if revoked_at is not None and revoked_at <= p.time_minutes:
            return Result.REJECTED, "certificate revoked"
        if p.time_minutes > now + self.max_future_minutes:
            return Result.REJECTED, "time in the future"
        if now - p.time_minutes > self.max_age_minutes:
            return Result.REJECTED, "too old"
        try:
            role = Role(c.role)
        except ValueError:
            return Result.REJECTED, "unknown role"
        if code not in POLICY[role]:
            return Result.REJECTED, "code not permitted for this role"
        if c.area != NATIONAL_AREA and c.area != p.area:
            return Result.REJECTED, "outside the certificate's area"
        return None


def authority_message(role_key: cap.Identity, code: int, message_id: int, time_minutes: int,
                      area: int) -> bytes:
    return cap.encode(role_key, kind=cap.Kind.AUTHORITY, preset=code, message_id=message_id,
                      time_minutes=time_minutes, area=area)
