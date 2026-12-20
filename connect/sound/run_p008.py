"""Run the P-008 grid and write the evidence folder.

    python -m pip install -r connect/sound/requirements-p008.txt
    python connect/sound/run_p008.py OUTPUT_DIR

The codec round trip is deterministic, so it is done once per message, protocol
and codec. Verdicts are cached by (message, bytes); each is made by a fresh receiver.
"""

from __future__ import annotations

import argparse
import json
import platform
import subprocess
import sys
import time
from collections import defaultdict
from importlib.metadata import version
from multiprocessing import Pool
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import sound_experiment as S  # noqa: E402

W = S.world()
MSGS = S.messages(W)


def _cell(args):
    m, proto, codec = args
    data = MSGS[m]
    clean = S.transmit(data, proto)
    power = S.signal_power(clean)
    coded = S.codec_round_trip(clean, codec)
    n = len(S.parts(data))
    cache, rows = {}, []
    for snr in S.SNRS:
        for seed in S.SEEDS:
            audio = S.channel(coded, power, snr, S.rng_for(seed, m, proto, codec, snr))
            got = S.receive(audio, n)
            ok_bytes = got == data
            if got is None:
                ok_check = False
            else:
                if got not in cache:
                    cache[got] = S.verify(m, got, W)
                ok_check = cache[got]
            rows.append({"message": m, "protocol": proto, "codec": codec,
                         "snr_db": snr, "seed": seed, "decoded": got is not None,
                         "bytes_equal": ok_bytes, "check_passed": ok_check,
                         "verified_read": got is not None and ok_bytes and ok_check,
                         "false_verification": ok_check and not ok_bytes,
                         "airtime_s": round((len(clean) / S.RATE) - S.PRE_ROLL_S, 3),
                         "audio_sha256": S.audio_hash(audio)})
    return rows


def summary(rows) -> str:
    r = defaultdict(list)
    air = {}
    for x in rows:
        r[(x["message"], x["protocol"], x["codec"], x["snr_db"])].append(x["verified_read"])
        air[(x["message"], x["protocol"])] = x["airtime_s"]
    pct = {k: 100.0 * sum(v) / len(v) for k, v in r.items()}
    L = ["# P-008 summary", "",
         f"Decode attempts: {len(rows)}. Verified reads: {sum(x['verified_read'] for x in rows)}. "
         f"Decoded bytes not equal to the original: {sum(x['decoded'] and not x['bytes_equal'] for x in rows)}. "
         f"False verifications: {sum(x['false_verification'] for x in rows)}.", "",
         "## Airtime (s), without the 0.5 s pre-roll", "", "| Message | " + " | ".join(S.PROTOCOLS) + " |",
         "|---|" + "---|" * len(S.PROTOCOLS)]
    for m in S.MESSAGES:
        L.append(f"| {m} | " + " | ".join(f"{air[(m, p)]:.1f}" for p in S.PROTOCOLS) + " |")
    L += ["", "## Verified-read rate (%) at noise none / 20 / 10 / 5 dB", "",
          "| Message | Protocol | " + " | ".join(S.CODECS) + " |", "|---|---|" + "---|" * len(S.CODECS)]
    carries = {}
    for m in S.MESSAGES:
        for p in S.PROTOCOLS:
            cells = []
            for c in S.CODECS:
                v = [pct[(m, p, c, s)] for s in S.SNRS]
                carries[(m, p, c)] = v[0] >= 95.0 and v[1] >= 95.0
                cells.append("/".join(f"{x:.0f}" for x in v))
            L.append(f"| {m} | {p} | " + " | ".join(cells) + " |")
    L += ["", "## Rule 2: fastest protocol that carries the message", "",
          "| Message | " + " | ".join(S.CODECS) + " |", "|---|" + "---|" * len(S.CODECS)]
    order = ["Fastest", "Fast", "Normal"]
    for m in S.MESSAGES:
        cells = []
        for c in S.CODECS:
            best = next((p for p in order if carries[(m, p, c)]), "none")
            cells.append(best)
        L.append(f"| {m} | " + " | ".join(cells) + " |")
    dab = ["MP2-128", "MP2-96", "MP2-64", "AAC-64", "AAC-48"]
    L += ["", "## Rule 3: suitable for DAB-like coding (all MP2 rates, AAC-64 and AAC-48)", ""]
    for m in S.MESSAGES:
        ok = [p for p in S.PROTOCOLS if all(carries[(m, p, c)] for c in dab)]
        L.append(f"- {m}: " + (", ".join(ok) if ok else "no protocol") + ".")
    fv = [x for x in rows if x["false_verification"]]
    L += ["", "## Rule 4: safety", "", f"False verifications: {len(fv)}."
          + ("" if not fv else " Runs: " + json.dumps(fv[:20]))]
    return "\n".join(L) + "\n"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--workers", type=int, default=4)
    args = ap.parse_args()
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    started = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    t0 = time.perf_counter()
    cells = [(m, p, c) for m in S.MESSAGES for p in S.PROTOCOLS for c in S.CODECS]
    with Pool(args.workers) as pool:
        rows = [r for chunk in pool.map(_cell, cells) for r in chunk]
    with open(out / "runs.jsonl", "w", encoding="utf-8", newline="\n") as f:
        for r in rows:
            f.write(json.dumps(r, sort_keys=True) + "\n")
    (out / "summary.md").write_text(summary(rows), encoding="utf-8", newline="\n")
    commit = subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
    dirty = subprocess.run(["git", "status", "--porcelain", "connect"], capture_output=True, text=True).stdout
    ff = subprocess.run(["ffmpeg", "-version"], capture_output=True, text=True).stdout.splitlines()[0]
    env = {"protocol": "P-008 v1.0 with amendment 1", "commit": commit, "connect_dir_clean": dirty == "",
           "python": sys.version, "platform": platform.platform(), "ffmpeg": ff,
           "libraries": {p: version(p) for p in ("ggwave", "numpy", "segno", "zxing-cpp", "Pillow")},
           "workers": args.workers, "started_utc": started,
           "wall_time_s": round(time.perf_counter() - t0, 1), "attempts": len(rows)}
    (out / "environment.json").write_text(json.dumps(env, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(env, indent=2))


if __name__ == "__main__":
    main()
