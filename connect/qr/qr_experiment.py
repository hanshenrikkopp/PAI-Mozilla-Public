"""Protocol P-007: the signed capsule as a QR code (test T1, software part).

The protocol is docs/protocols/P-007_capsule_as_qr.md. This module builds the
four messages, encodes them as QR codes, damages the images and decodes them
again. Third-party libraries are pinned in requirements-p007.txt.
"""

from __future__ import annotations

import hashlib
import sys
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import segno
import zxingcpp
from PIL import Image

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "trust"))
import base45  # noqa: E402
import trust as T  # noqa: E402

cap = T.cap

PX_PER_MODULE = 4
QUIET_MODULES = 4
PRINT_MM_PER_MODULE = 0.5
T0 = 29_400_000          # message time in minutes, as in P-003
AREA = 0x0101

MESSAGES = ("M1", "M2", "M3", "M4")
ENCODINGS = ("B", "A")
LEVELS = ("L", "M", "Q", "H")
FAMILIES = ("blur", "noise", "occlusion", "lowres")
DAMAGE = {
    "blur": (0.0, 0.3, 0.5, 0.7),        # sigma in modules
    "noise": (0, 40, 80, 120),           # sigma in grey levels
    "occlusion": (0.0, 0.04, 0.08, 0.16),  # share of the symbol's area
    "lowres": (4.0, 2.0, 1.5, 1.2),      # pixels per module after downscaling
}
SEEDS = range(1, 31)


def ident(label: str) -> cap.Identity:
    return cap.Identity.from_seed(b"P-007 " + label.encode())


# ------------------------------------------------------------------ messages

@dataclass(frozen=True)
class World:
    sender: cap.Identity
    recipient: cap.Identity
    anchor: cap.Identity
    role_key: cap.Identity
    certificate: bytes


def world() -> World:
    anchor, role_key = ident("anchor"), ident("role crisis staff")
    cert = T.make_certificate(anchor, role_key.sign_public, T.Role.CRISIS_STAFF, AREA,
                              T0 - 30 * 1440, T0 + 30 * 1440, 1)
    return World(ident("household"), ident("help point"), anchor, role_key, cert)


def messages(w: World) -> dict[str, bytes]:
    m1 = cap.encode(w.sender, kind=cap.Kind.STATUS, preset=0x01, message_id=1, time_minutes=T0,
                    area=AREA)
    m2 = cap.encode(w.sender, kind=cap.Kind.STATUS, preset=0x03, message_id=2, time_minutes=T0,
                    area=AREA, recipient_box_public=w.recipient.box_public,
                    ephemeral_secret=hashlib.sha256(b"P-007 ephemeral").digest())
    m3 = T.authority_message(w.role_key, 0x04, 3, T0, AREA) + w.certificate
    m4 = T.make_revocation(w.anchor, 99, T0)
    return {"M1": m1, "M2": m2, "M3": m3, "M4": m4}


def verify(msg: str, data: bytes, w: World) -> bool:
    """The receiver check of P-007 section 2.6, step 3, with a fresh receiver."""
    if msg in ("M1", "M2"):
        r = cap.Receiver(w.recipient)
        r.trust("household", w.sender.sign_public)
        return r.receive(data, T0).verdict == cap.Verdict.ACCEPTED
    if msg == "M3":
        if len(data) <= T.CERT_SIZE:
            return False
        d = T.Device()
        d.add_anchor(w.anchor.sign_public)
        d.certificates = [data[-T.CERT_SIZE:]]
        return d.receive(data[:-T.CERT_SIZE], T0)[0] == T.Result.VERIFIED
    if msg == "M4":
        d = T.Device()
        d.add_anchor(w.anchor.sign_public)
        return d.add_revocation(data)
    raise ValueError(msg)


# ------------------------------------------------------------------ QR

def make_qr(data: bytes, encoding: str, level: str) -> segno.QRCode:
    if encoding == "B":
        return segno.make_qr(data, error=level, boost_error=False, mode="byte")
    return segno.make_qr(base45.encode(data), error=level, boost_error=False, mode="alphanumeric")


def render(qr: segno.QRCode) -> np.ndarray:
    rows = [[0 if dark else 255 for dark in row] for row in qr.matrix_iter(scale=1, border=QUIET_MODULES)]
    m = np.array(rows, dtype=np.uint8)
    return np.kron(m, np.ones((PX_PER_MODULE, PX_PER_MODULE), dtype=np.uint8))


def decode(img: np.ndarray, encoding: str) -> bytes | None:
    """None if the decoder finds no symbol or more than one, or the text is not Base45."""
    found = zxingcpp.read_barcodes(img, formats=zxingcpp.BarcodeFormat.QRCode)
    if len(found) != 1:
        return None
    if encoding == "B":
        return bytes(found[0].bytes)
    try:
        return base45.decode(found[0].text)
    except ValueError:
        return None


# ------------------------------------------------------------------ damage

def rng_for(seed: int, msg: str, encoding: str, level: str, family: str, dlevel: int):
    key = f"P-007|{seed}|{msg}|{encoding}|{level}|{family}|{dlevel}".encode()
    return np.random.default_rng(int.from_bytes(hashlib.sha256(key).digest()[:8], "big"))


def _gauss_blur(img: np.ndarray, sigma_px: float) -> np.ndarray:
    r = max(1, int(np.ceil(3 * sigma_px)))
    x = np.arange(-r, r + 1)
    k = np.exp(-(x ** 2) / (2 * sigma_px ** 2))
    k /= k.sum()
    f = np.pad(img.astype(np.float64), r, mode="constant", constant_values=255)
    f = np.apply_along_axis(lambda v: np.convolve(v, k, mode="valid"), 1, f)
    f = np.apply_along_axis(lambda v: np.convolve(v, k, mode="valid"), 0, f)
    return np.clip(np.rint(f), 0, 255).astype(np.uint8)


def damage(img: np.ndarray, family: str, dlevel: int, rng, modules: int) -> np.ndarray:
    v = DAMAGE[family][dlevel]
    if dlevel == 0:
        return img.copy()
    if family == "blur":
        return _gauss_blur(img, v * PX_PER_MODULE)
    if family == "noise":
        out = img.astype(np.float64) + rng.normal(0.0, v, img.shape)
        return np.clip(np.rint(out), 0, 255).astype(np.uint8)
    if family == "occlusion":
        out = img.copy()
        sym = modules * PX_PER_MODULE
        side = max(1, int(round(np.sqrt(v) * sym)))
        q = QUIET_MODULES * PX_PER_MODULE
        y = q + int(rng.integers(0, sym - side + 1))
        x = q + int(rng.integers(0, sym - side + 1))
        out[y:y + side, x:x + side] = 0 if rng.integers(0, 2) == 0 else 255
        return out
    if family == "lowres":
        total = img.shape[0] // PX_PER_MODULE
        size = max(1, int(round(total * v)))
        return np.asarray(Image.fromarray(img).resize((size, size), Image.Resampling.BOX))
    raise ValueError(family)


def image_hash(img: np.ndarray) -> str:
    return hashlib.sha256(img.tobytes() + repr(img.shape).encode()).hexdigest()
