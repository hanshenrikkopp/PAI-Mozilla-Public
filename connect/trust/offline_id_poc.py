"""Offline identity proof of concept (sprint 01, WP2). Exploratory engineering measurement, not a hypothesis test.

What it shows, with synthetic data only:
- an issuer-signed credential with salted-hash selective disclosure (the idea behind
  IETF SD-JWT, RFC 9901, and ISO mdoc), in a compact binary encoding;
- hybrid issuer signatures: Ed25519 AND ML-DSA (FIPS 204); both must verify;
- holder binding: the holder signs the verifier's challenge;
- revocation by an issuer-signed, compressed bit list with an issue time; a verifier
  that only has an old list answers "cannot confirm", never "verified";
- delegation ("fuldmagt"): the holder issues a scoped, time-limited credential to an agent;
- measured sizes, sign/verify times on this machine, and LoRa frames/airtime
  (connect/capsule lora_airtime_s; 255-byte frames).

Not constant-time, not audited, not a protocol proposal. Uses the `cryptography`
package (OpenSSL-backed Ed25519 and ML-DSA). Standard library otherwise.

    python connect/trust/offline_id_poc.py OUTPUT_DIR
"""

from __future__ import annotations

import hashlib
import json
import os
import platform
import random
import statistics
import struct
import sys
import time
import zlib
from dataclasses import dataclass
from pathlib import Path

from cryptography.hazmat.primitives.asymmetric import ed25519, mldsa

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "capsule"))
from capsule import lora_airtime_s  # noqa: E402

LORA_MAX = 255
FRAME_HEADER = 6           # ASSUMPTION: message id, frame index, count
SCHEMES = ("ed25519", "mldsa44", "hybrid44", "mldsa65", "hybrid65")


# ---------------------------------------------------------------- keys and signatures

@dataclass
class Signer:
    scheme: str
    ed: object = None
    pq: object = None

    @classmethod
    def new(cls, scheme: str) -> "Signer":
        ed = ed25519.Ed25519PrivateKey.generate() if scheme in ("ed25519", "hybrid44", "hybrid65") else None
        pq = None
        if scheme in ("mldsa44", "hybrid44"):
            pq = mldsa.MLDSA44PrivateKey.generate()
        elif scheme in ("mldsa65", "hybrid65"):
            pq = mldsa.MLDSA65PrivateKey.generate()
        return cls(scheme, ed, pq)

    def public(self) -> bytes:
        out = b""
        if self.ed:
            out += self.ed.public_key().public_bytes_raw()
        if self.pq:
            out += self.pq.public_key().public_bytes_raw()
        return out

    def sign(self, msg: bytes) -> bytes:
        s = b""
        if self.ed:
            s += self.ed.sign(msg)
        if self.pq:
            s += self.pq.sign(msg)
        return s


PQ_PUB = {"mldsa44": (mldsa.MLDSA44PublicKey, 1312), "mldsa65": (mldsa.MLDSA65PublicKey, 1952)}


def verify(scheme: str, pub: bytes, msg: bytes, sig: bytes) -> bool:
    """Hybrid = AND composition: both signatures must verify."""
    try:
        if scheme in ("ed25519", "hybrid44", "hybrid65"):
            ed25519.Ed25519PublicKey.from_public_bytes(pub[:32]).verify(sig[:64], msg)
            pub, sig = pub[32:], sig[64:]
        if scheme != "ed25519":
            kind = "mldsa44" if scheme.endswith("44") else "mldsa65"
            cls, n = PQ_PUB[kind]
            cls.from_public_bytes(pub[:n]).verify(sig, msg)
        return True
    except Exception:  # noqa: BLE001 - any verification failure is a rejection
        return False


# ---------------------------------------------------------------- credential with selective disclosure

def _claim_digest(salt: bytes, name: str, value: str) -> bytes:
    return hashlib.sha256(salt + name.encode() + b"\x00" + value.encode()).digest()[:16]   # 128-bit truncation


def issue(issuer: Signer, issuer_id: bytes, holder_pub: bytes, claims: dict, valid_from: int, valid_until: int,
          status_index: int, rng: random.Random) -> tuple[bytes, dict]:
    salts = {k: rng.randbytes(16) for k in claims}
    digests = b"".join(_claim_digest(salts[k], k, v) for k, v in sorted(claims.items()))
    body = struct.pack(">B8sIII", 1, issuer_id, valid_from, valid_until, status_index) + bytes([len(holder_pub)]) + \
        holder_pub + bytes([len(claims)]) + digests
    return body + issuer.sign(body), salts


def present(cred: bytes, salts: dict, claims: dict, reveal: list[str], holder: Signer, challenge: bytes) -> bytes:
    disc = b"".join(bytes([len(k)]) + k.encode() + salts[k] + bytes([len(claims[k].encode())]) + claims[k].encode()
                    for k in reveal)
    pb = struct.pack(">H", len(cred)) + cred + bytes([len(reveal)]) + disc
    return pb + holder.sign(challenge + hashlib.sha256(pb).digest())


SIG_LEN = {"ed25519": 64, "mldsa44": 2420, "hybrid44": 64 + 2420, "mldsa65": 3309, "hybrid65": 64 + 3309}


def check_presentation(pres: bytes, scheme: str, issuer_keys: dict, holder_scheme: str, challenge: bytes,
                       now: int, status: "StatusView | None", max_status_age: int) -> tuple[str, dict]:
    """Returns ('verified' | 'rejected' | 'cannot confirm', disclosed claims)."""
    hs = SIG_LEN[holder_scheme]
    pb, hsig = pres[:-hs], pres[-hs:]
    (clen,) = struct.unpack(">H", pb[:2])
    cred = pb[2:2 + clen]
    sl = SIG_LEN[scheme]
    body, isig = cred[:-sl], cred[-sl:]
    _, issuer_id, vf, vu, sidx = struct.unpack(">B8sIII", body[:21])
    hl = body[21]
    holder_pub = body[22:22 + hl]
    n = body[22 + hl]
    digests = {body[23 + hl + 16 * i: 23 + hl + 16 * (i + 1)] for i in range(n)}
    if issuer_id not in issuer_keys:
        return "cannot confirm", {}
    if not verify(scheme, issuer_keys[issuer_id], body, isig):
        return "rejected", {}
    if not verify(holder_scheme, holder_pub, challenge + hashlib.sha256(pb).digest(), hsig):
        return "rejected", {}
    if not (vf <= now <= vu):
        return "rejected", {}
    out, p = {}, 2 + clen
    k = pb[p]
    p += 1
    for _ in range(k):
        ln = pb[p]
        name = pb[p + 1:p + 1 + ln].decode()
        p += 1 + ln
        salt = pb[p:p + 16]
        p += 16
        vl = pb[p]
        val = pb[p + 1:p + 1 + vl].decode()
        p += 1 + vl
        if _claim_digest(salt, name, val) not in digests:
            return "rejected", {}
        out[name] = val
    if status is None or now - status.issued_at > max_status_age:
        return "cannot confirm", out
    if status.revoked(sidx):
        return "rejected", {}
    return "verified", out


# ---------------------------------------------------------------- status list

@dataclass
class StatusView:
    issued_at: int
    bits: bytes

    def revoked(self, i: int) -> bool:
        return bool(self.bits[i // 8] >> (i % 8) & 1)


def make_status_list(issuer: Signer, size: int, revoked: set, issued_at: int) -> bytes:
    b = bytearray((size + 7) // 8)
    for i in revoked:
        b[i // 8] |= 1 << (i % 8)
    body = struct.pack(">II", issued_at, size) + zlib.compress(bytes(b), 9)
    return body + issuer.sign(body)


def read_status_list(blob: bytes, scheme: str, pub: bytes) -> StatusView | None:
    sl = SIG_LEN[scheme]
    body, sig = blob[:-sl], blob[-sl:]
    if not verify(scheme, pub, body, sig):
        return None
    issued_at, _ = struct.unpack(">II", body[:8])
    return StatusView(issued_at, zlib.decompress(body[8:]))


# ---------------------------------------------------------------- delegation (fuldmagt)

def delegate(principal: Signer, principal_cred_hash: bytes, agent_pub: bytes, scope: list[str], valid_until: int) -> bytes:
    sc = ",".join(scope).encode()
    body = struct.pack(">BI", 2, valid_until) + principal_cred_hash[:16] + bytes([len(agent_pub)]) + agent_pub + \
        bytes([len(sc)]) + sc
    return body + principal.sign(body)


def check_delegation(blob: bytes, principal_scheme: str, principal_pub: bytes, principal_cred_hash: bytes,
                     action: str, now: int) -> str:
    sl = SIG_LEN[principal_scheme]
    body, sig = blob[:-sl], blob[-sl:]
    if not verify(principal_scheme, principal_pub, body, sig):
        return "rejected"
    _, vu = struct.unpack(">BI", body[:5])
    if body[5:21] != principal_cred_hash[:16] or now > vu:
        return "rejected"
    al = body[21]
    sc = body[23 + al:23 + al + body[22 + al]].decode().split(",")
    return "verified" if action in sc else "rejected"


# ---------------------------------------------------------------- measurement

def frames(n_bytes: int) -> int:
    return -(-n_bytes // (LORA_MAX - FRAME_HEADER))


def airtime(n_bytes: int, sf: int) -> float:
    full, rest = divmod(n_bytes, LORA_MAX - FRAME_HEADER)
    t = full * lora_airtime_s(LORA_MAX, sf)
    if rest:
        t += lora_airtime_s(rest + FRAME_HEADER, sf)
    return t


def _median_ms(fn, reps):
    ts = []
    for _ in range(reps):
        t0 = time.perf_counter()
        fn()
        ts.append((time.perf_counter() - t0) * 1000)
    return round(statistics.median(ts), 3)


def measure(reps: int = 200, seed: int = 2101) -> dict:
    rng = random.Random(seed)
    claims = {"navn": "Eksempel Borger", "fødselsår": "1950", "kommune": "Eksempel Kommune",
              "rolle": "borger", "nødkontakt": "+45 00 00 00 00"}
    res = {"schemes": {}, "status_lists": {}}
    for sch in SCHEMES:
        iss, holder = Signer.new(sch), Signer.new("ed25519")
        cred, salts = issue(iss, b"ISSUER01", holder.public(), claims, 100, 10_000, 7, rng)
        ch = rng.randbytes(16)
        pres = present(cred, salts, claims, ["rolle", "kommune"], holder, ch)
        stl = make_status_list(iss, 10_000, set(rng.sample(range(10_000), 100)), 500)
        view = read_status_list(stl, sch, iss.public())
        keys = {b"ISSUER01": iss.public()}
        assert check_presentation(pres, sch, keys, "ed25519", ch, 600, view, 3600)[0] == "verified"
        body = cred[:-SIG_LEN[sch]]
        r = {"issuer_public_key_B": len(iss.public()), "signature_B": SIG_LEN[sch], "credential_B": len(cred),
             "presentation_2_of_5_claims_B": len(pres), "status_list_10k_1pct_B": len(stl),
             "sign_ms_median": _median_ms(lambda: iss.sign(body), reps),
             "verify_ms_median": _median_ms(lambda: verify(sch, iss.public(), body, cred[len(body):]), reps),
             "full_presentation_check_ms_median": _median_ms(
                 lambda: check_presentation(pres, sch, keys, "ed25519", ch, 600, view, 3600), reps)}
        for sf in (7, 9, 12):
            r[f"presentation_frames"] = frames(len(pres))
            r[f"presentation_airtime_SF{sf}_s"] = round(airtime(len(pres), sf), 3)
            r[f"presentations_per_hour_1pct_SF{sf}"] = int(36.0 // airtime(len(pres), sf))
        res["schemes"][sch] = r
    iss = Signer.new("hybrid44")
    for size in (10_000, 100_000, 1_000_000):
        for rate in (0.01, 0.05):
            blob = make_status_list(iss, size, set(rng.sample(range(size), int(rate * size))), 1)
            res["status_lists"][f"{size}_{rate}"] = {"bytes": len(blob), "frames": frames(len(blob)),
                                                     "airtime_SF9_s": round(airtime(len(blob), 9), 1),
                                                     "hours_at_1pct_SF9": round(airtime(len(blob), 9) / 36.0, 2)}
    return res


def gossip(n: int, contacts_per_day: float, seed: int, days: int = 30, start_informed: int = 1) -> list[float]:
    """Days until a revocation known to `start_informed` devices reaches 50/90/99 % of n devices,
    when each device meets random others at `contacts_per_day` and they exchange their newest status list
    (push-pull). Discrete steps of 1/24 day."""
    g = random.Random(seed)
    informed = set(range(start_informed))
    marks, out = (0.5, 0.9, 0.99), []
    step = 1 / 24
    t = 0.0
    while t < days and len(out) < 3:
        t += step
        new = set()
        for i in range(n):
            if g.random() < contacts_per_day * step:
                j = g.randrange(n)
                if (i in informed) != (j in informed):
                    new.add(i if j in informed else j)
        informed |= new
        while len(out) < 3 and len(informed) >= marks[len(out)] * n:
            out.append(round(t, 2))
    return out + [None] * (3 - len(out))


def main() -> int:
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    res = measure()
    res["gossip_days_to_50_90_99pct"] = {
        f"N1000_c{c}": [gossip(1000, c, s) for s in range(1, 11)] for c in (0.5, 2, 10)}
    res["environment"] = {"python": sys.version, "platform": platform.platform(), "cpu_count": os.cpu_count(),
                          "cryptography": __import__("cryptography").__version__}
    (out / "offline_id_poc.json").write_text(json.dumps(res, indent=1, ensure_ascii=False) + "\n")
    for k, v in res["schemes"].items():
        print(k, {x: v[x] for x in ("signature_B", "credential_B", "presentation_2_of_5_claims_B", "presentation_frames",
                                    "presentation_airtime_SF9_s", "presentations_per_hour_1pct_SF9", "verify_ms_median")})
    for k, v in res["status_lists"].items():
        print("status", k, v)
    for k, v in res["gossip_days_to_50_90_99pct"].items():
        print("gossip", k, v[:3])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
