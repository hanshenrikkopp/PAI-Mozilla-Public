"""Protocol P-008: the signed capsule as data over sound through broadcast audio coding.

The protocol is docs/protocols/P-008_capsule_over_sound.md. Messages and the
receiver check are reused unchanged from P-007 (connect/qr/qr_experiment.py).
"""

from __future__ import annotations

import hashlib
import subprocess
import sys
import tempfile
from pathlib import Path

import ggwave
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "qr"))
import qr_experiment as Q  # noqa: E402

ggwave.disableLog()

RATE = 48_000
VOLUME = 20
MAX_PAYLOAD = 140
GAP_S = 0.5
PRE_ROLL_S = 0.5           # amendment 1
MAX_LEAD_S = 0.5

MESSAGES = Q.MESSAGES
PROTOCOLS = {"Normal": 0, "Fast": 1, "Fastest": 2}
CODECS = {
    "PCM": None,
    "MP2-128": ("mp2", "128k", "mp2"),
    "MP2-96": ("mp2", "96k", "mp2"),
    "MP2-64": ("mp2", "64k", "mp2"),
    "AAC-64": ("aac", "64k", "adts"),
    "AAC-48": ("aac", "48k", "adts"),
    "AAC-32": ("aac", "32k", "adts"),
    "OPUS-24": ("libopus", "24k", "ogg"),
    "OPUS-12": ("libopus", "12k", "ogg"),
}
SNRS = (None, 20, 10, 5)     # None = no noise
SEEDS = range(1, 11)

world = Q.world
messages = Q.messages
verify = Q.verify


def parts(data: bytes) -> list[bytes]:
    """M3 (205 B) is split in two; everything else is sent whole."""
    if len(data) <= MAX_PAYLOAD:
        return [data]
    half = (len(data) + 1) // 2
    return [data[:half], data[half:]]


def modulate(payload: bytes, protocol: str) -> np.ndarray:
    if len(payload) > MAX_PAYLOAD:
        raise ValueError(f"ggwave carries at most {MAX_PAYLOAD} bytes and silently cuts longer input")
    raw = ggwave.encode(payload, protocolId=PROTOCOLS[protocol], volume=VOLUME)
    return np.frombuffer(raw, dtype=np.float32).copy()


def transmit(data: bytes, protocol: str) -> np.ndarray:
    gap = np.zeros(int(GAP_S * RATE), dtype=np.float32)
    out = [np.zeros(int(PRE_ROLL_S * RATE), dtype=np.float32)]
    for i, p in enumerate(parts(data)):
        if i:
            out.append(gap)
        out.append(modulate(p, protocol))
    return np.concatenate(out)


def codec_round_trip(audio: np.ndarray, codec: str) -> np.ndarray:
    spec = CODECS[codec]
    if spec is None:
        return audio.copy()
    enc, rate, fmt = spec
    with tempfile.TemporaryDirectory() as td:
        f = Path(td) / f"a.{fmt}"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(RATE), "-ac", "1",
                        "-i", "pipe:", "-c:a", enc, "-b:a", rate, "-fflags", "+bitexact",
                        "-flags:a", "+bitexact", "-f", fmt, str(f)],
                       input=audio.astype("<f4").tobytes(), check=True)
        out = subprocess.run(["ffmpeg", "-v", "error", "-i", str(f), "-f", "f32le", "-ar", str(RATE),
                              "-ac", "1", "pipe:"], capture_output=True, check=True).stdout
    return np.frombuffer(out, dtype="<f4").astype(np.float32)


def signal_power(clean: np.ndarray) -> float:
    active = clean[np.abs(clean) > 1e-4]
    return float(np.mean(active.astype(np.float64) ** 2))


def rng_for(seed: int, msg: str, protocol: str, codec: str, snr) -> np.random.Generator:
    key = f"P-008|{seed}|{msg}|{protocol}|{codec}|{snr}".encode()
    return np.random.default_rng(int.from_bytes(hashlib.sha256(key).digest()[:8], "big"))


def channel(coded: np.ndarray, power: float, snr, rng) -> np.ndarray:
    lead = np.zeros(int(rng.uniform(0, MAX_LEAD_S) * RATE), dtype=np.float32)
    tail = np.zeros(RATE, dtype=np.float32)
    x = np.concatenate([lead, coded, tail]).astype(np.float64)
    if snr is not None:
        x = x + rng.normal(0.0, np.sqrt(power / 10 ** (snr / 10)), x.shape)
    return x.astype(np.float32)


def demodulate(audio: np.ndarray) -> list[bytes]:
    inst = ggwave.init()
    try:
        got = []
        raw = audio.astype("<f4").tobytes()
        step = 1024 * 4
        for i in range(0, len(raw), step):
            r = ggwave.decode(inst, raw[i:i + step])
            if r is not None:
                got.append(bytes(r))
        return got
    finally:
        ggwave.free(inst)


def receive(audio: np.ndarray, n_parts: int) -> bytes | None:
    got = demodulate(audio)
    if len(got) != n_parts:
        return None
    return b"".join(got)


def audio_hash(a: np.ndarray) -> str:
    return hashlib.sha256(a.astype("<f4").tobytes()).hexdigest()
