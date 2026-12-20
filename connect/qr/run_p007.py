"""Run the P-007 grid and write the evidence folder.

    python -m pip install -r connect/qr/requirements-p007.txt
    python connect/qr/run_p007.py OUTPUT_DIR

Identical decoded bytes always give the same receiver verdict, so verdicts are
cached by (message, bytes). Each verdict is still made by a fresh receiver.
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
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import qr_experiment as X  # noqa: E402


def run_grid():
    w = X.world()
    msgs = X.messages(w)
    cache: dict[tuple[str, bytes], bool] = {}
    symbols, rows = [], []
    for m in X.MESSAGES:
        data = msgs[m]
        for enc in X.ENCODINGS:
            for lvl in X.LEVELS:
                qr = X.make_qr(data, enc, lvl)
                n = qr.symbol_size(scale=1, border=0)[0]
                symbols.append({"message": m, "bytes": len(data), "encoding": enc, "level": lvl,
                                "version": qr.version, "modules": n,
                                "print_side_mm": round((n + 2 * X.QUIET_MODULES) * X.PRINT_MM_PER_MODULE, 1)})
                clean = X.render(qr)
                for fam in X.FAMILIES:
                    for d in range(4):
                        for seed in X.SEEDS:
                            img = X.damage(clean, fam, d, X.rng_for(seed, m, enc, lvl, fam, d), n)
                            got = X.decode(img, enc)
                            ok_bytes = got == data
                            if got is None:
                                ok_check = False
                            else:
                                key = (m, got)
                                if key not in cache:
                                    cache[key] = X.verify(m, got, w)
                                ok_check = cache[key]
                            rows.append({"message": m, "encoding": enc, "level": lvl, "family": fam,
                                         "damage": d, "seed": seed, "decoded": got is not None,
                                         "bytes_equal": ok_bytes, "check_passed": ok_check,
                                         "verified_read": got is not None and ok_bytes and ok_check,
                                         "false_verification": ok_check and not ok_bytes,
                                         "image_sha256": X.image_hash(img)})
    return symbols, rows


def summary(symbols, rows) -> str:
    sym = {(s["message"], s["encoding"], s["level"]): s for s in symbols}
    rate = defaultdict(list)
    for r in rows:
        rate[(r["message"], r["encoding"], r["level"], r["family"], r["damage"])].append(r["verified_read"])
    pct = {k: 100.0 * sum(v) / len(v) for k, v in rate.items()}
    L = ["# P-007 summary", "",
         f"Decode attempts: {len(rows)}. Verified reads: {sum(r['verified_read'] for r in rows)}. "
         f"Decoded bytes not equal to the original: {sum(r['decoded'] and not r['bytes_equal'] for r in rows)}. "
         f"False verifications: {sum(r['false_verification'] for r in rows)}.", "",
         "## Symbol sizes", "",
         "| Message | Bytes | Encoding | Level | Version | Modules | Printed side at 0.5 mm/module |",
         "|---|---|---|---|---|---|---|"]
    for s in symbols:
        L.append(f"| {s['message']} | {s['bytes']} | {s['encoding']} | {s['level']} | {s['version']} | "
                 f"{s['modules']} | {s['print_side_mm']} mm |")
    L += ["", "## Rule 1: the more compact encoding at level M", ""]
    for m in X.MESSAGES:
        b, a = sym[(m, "B", "M")]["version"], sym[(m, "A", "M")]["version"]
        L.append(f"- {m}: binary version {b}, Base45 version {a}: "
                 + ("tie" if a == b else ("binary" if b < a else "Base45")) + ".")
    L += ["", "## Verified-read rate (%) by damage level 0/1/2/3", "",
          "| Message | Enc | Level | Blur | Noise | Occlusion | Low resolution | Robust (rule 2) |",
          "|---|---|---|---|---|---|---|---|"]
    robust = {}
    for m in X.MESSAGES:
        for enc in X.ENCODINGS:
            for lvl in X.LEVELS:
                cells = []
                ok = True
                for fam in X.FAMILIES:
                    v = [pct[(m, enc, lvl, fam, d)] for d in range(4)]
                    ok &= v[1] >= 95.0 and v[2] >= 95.0
                    cells.append("/".join(f"{x:.0f}" for x in v))
                robust[(m, enc, lvl)] = ok
                L.append(f"| {m} | {enc} | {lvl} | " + " | ".join(cells) + f" | {'yes' if ok else 'no'} |")
    L += ["", "## Rule 3: recommended setting", ""]
    order = {lvl: i for i, lvl in enumerate(X.LEVELS)}
    for m in X.MESSAGES:
        cands = [(sym[(m, e, l)]["version"], -order[l], 0 if e == "B" else 1, e, l)
                 for e in X.ENCODINGS for l in X.LEVELS if robust[(m, e, l)]]
        if not cands:
            L.append(f"- {m}: no robust setting.")
        else:
            v, _, _, e, l = min(cands)
            L.append(f"- {m}: encoding {e}, level {l}, version {v} "
                     f"({sym[(m, e, l)]['print_side_mm']} mm printed at 0.5 mm per module).")
    fv = [r for r in rows if r["false_verification"]]
    L += ["", "## Rule 4: safety", "",
          f"False verifications: {len(fv)}." + ("" if not fv else " Runs: " + json.dumps(fv[:20]))]
    return "\n".join(L) + "\n"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    args = ap.parse_args()
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    started = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    t0 = time.perf_counter()
    symbols, rows = run_grid()
    with open(out / "runs.jsonl", "w", encoding="utf-8", newline="\n") as f:
        for r in rows:
            f.write(json.dumps(r, sort_keys=True) + "\n")
    with open(out / "symbols.json", "w", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(symbols, indent=1) + "\n")
    (out / "summary.md").write_text(summary(symbols, rows), encoding="utf-8", newline="\n")
    commit = subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
    dirty = subprocess.run(["git", "status", "--porcelain", "connect"], capture_output=True, text=True).stdout
    env = {"protocol": "P-007 v1.0", "commit": commit, "connect_dir_clean": dirty == "",
           "python": sys.version, "platform": platform.platform(),
           "libraries": {p: version(p) for p in ("segno", "zxing-cpp", "numpy", "Pillow")},
           "started_utc": started, "wall_time_s": round(time.perf_counter() - t0, 1),
           "attempts": len(rows)}
    (out / "environment.json").write_text(json.dumps(env, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(env, indent=2))


if __name__ == "__main__":
    main()
