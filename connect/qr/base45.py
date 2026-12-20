"""Base45 (RFC 9285), standard library only.

Base45 maps bytes onto the 45 characters of the QR alphanumeric mode, so a QR
code can carry binary data in that mode. Two bytes become three characters, and
a trailing single byte becomes two.
"""

from __future__ import annotations

ALPHABET = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ $%*+-./:"
_INDEX = {c: i for i, c in enumerate(ALPHABET)}


def encode(data: bytes) -> str:
    out = []
    for i in range(0, len(data) - 1, 2):
        n = data[i] * 256 + data[i + 1]
        c, n = n % 45, n // 45
        d, e = n % 45, n // 45
        out += [ALPHABET[c], ALPHABET[d], ALPHABET[e]]
    if len(data) % 2:
        c, d = data[-1] % 45, data[-1] // 45
        out += [ALPHABET[c], ALPHABET[d]]
    return "".join(out)


def decode(text: str) -> bytes:
    if len(text) % 3 == 1:
        raise ValueError("invalid Base45 length")
    try:
        vals = [_INDEX[c] for c in text]
    except KeyError as exc:
        raise ValueError(f"invalid Base45 character {exc.args[0]!r}") from None
    out = bytearray()
    for i in range(0, len(vals) - 2, 3):
        n = vals[i] + vals[i + 1] * 45 + vals[i + 2] * 45 * 45
        if n > 0xFFFF:
            raise ValueError("Base45 triple out of range")
        out += bytes([n >> 8, n & 0xFF])
    if len(vals) % 3 == 2:
        n = vals[-2] + vals[-1] * 45
        if n > 0xFF:
            raise ValueError("Base45 pair out of range")
        out.append(n)
    return bytes(out)
