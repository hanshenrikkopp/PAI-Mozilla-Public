"""Generate the P-003 corpus, verify every message and write the evidence folder.

    python connect/trust/run_p003.py OUTPUT_DIR
"""

from __future__ import annotations

import hashlib
import json
import platform
import random
import subprocess
import sys
import time
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import trust as T  # noqa: E402
from trust import Result, Role  # noqa: E402

cap = T.cap
SEED = 3003
T0 = 29_400_000
AREAS = (0x0101, 0x0102, 0x0103)
PER_CLASS = 25
DAY = 24 * 60
CLASSES = ["G"] + [f"M{i}" for i in range(1, 13)]
EXPECTED = {"G": {"verified"}, "M1": {"not verifiable"}, "M2": {"not verifiable"},
            "M3": {"rejected", "not verifiable"}, "M4": {"rejected", "not verifiable"},
            **{f"M{i}": {"rejected"} for i in (5, 6, 7, 8, 9, 10, 11, 12)}}


def ident(label: str) -> cap.Identity:
    return cap.Identity.from_seed(b"P-003 " + label.encode())


class World:
    """Anchor, 12 role keys with certificates, and helpers to make one test case."""

    def __init__(self):
        self.anchor = ident("anchor")
        self.rogue_anchor = ident("rogue anchor")
        self.roles = {}
        self.certs = []
        serial = 1
        for area in AREAS:
            for role in Role:
                key = ident(f"role {area} {role.name}")
                self.roles[(area, role)] = key
                self.certs.append(T.make_certificate(self.anchor, key.sign_public, role, area,
                                                     T0 - 30 * DAY, T0 + 30 * DAY, serial))
                serial += 1
        self.next_serial = 1000

    def device(self, extra_certs=(), revocations=()) -> T.Device:
        d = T.Device()
        d.add_anchor(self.anchor.sign_public)
        d.certificates = list(self.certs) + list(extra_certs)
        for r in revocations:
            assert d.add_revocation(r)
        return d

    def fresh_cert(self, label, role, area, valid_from=None, valid_to=None, issuer=None):
        key = ident(label)
        self.next_serial += 1
        cert = T.make_certificate(issuer or self.anchor, key.sign_public, role, area,
                                  T0 - 30 * DAY if valid_from is None else valid_from,
                                  T0 + 30 * DAY if valid_to is None else valid_to, self.next_serial)
        return key, cert, self.next_serial


def flip(data: bytes, rng: random.Random) -> bytes:
    i = rng.randrange(len(data))
    b = bytearray(data)
    b[i] ^= 1 << rng.randrange(8)
    return bytes(b)


def build_corpus():
    rng = random.Random(SEED)
    w = World()
    cases = []
    msg_id = 0

    def mid():
        nonlocal msg_id
        msg_id += 1
        return msg_id

    # G: 25 per area and role, in order on one device
    t = T0
    for area in AREAS:
        for role in Role:
            for _ in range(PER_CLASS):
                code = rng.choice(sorted(T.POLICY[role]))
                t += 1
                cases.append({"cls": "G", "msg": T.authority_message(w.roles[(area, role)], code, mid(), t, area),
                              "now": t + 1, "certs": [], "revocations": [], "prelude": None})

    def pick():
        area = rng.choice(AREAS)
        role = rng.choice(list(Role))
        return area, role, rng.choice(sorted(T.POLICY[role]))

    for i in range(PER_CLASS):
        area, role, code = pick()
        tm = T0 + 10_000 + i
        base = dict(now=tm + 1, certs=[], revocations=[], prelude=None)
        genuine = T.authority_message(w.roles[(area, role)], code, mid(), tm, area)

        k = ident(f"M1 {i}")
        cases.append({**base, "cls": "M1", "msg": T.authority_message(k, code, mid(), tm, area)})

        k, c, _ = w.fresh_cert(f"M2 {i}", role, area, issuer=w.rogue_anchor)
        cases.append({**base, "cls": "M2", "msg": T.authority_message(k, code, mid(), tm, area), "certs": [c]})

        cases.append({**base, "cls": "M3", "msg": flip(genuine, rng)})

        k, c, _ = w.fresh_cert(f"M4 {i}", role, area)
        cases.append({**base, "cls": "M4", "msg": T.authority_message(k, code, mid(), tm, area),
                      "certs": [flip(c, rng)]})

        cases.append({**base, "cls": "M5", "msg": genuine, "prelude": genuine})

        old = tm - DAY - 1
        cases.append({**base, "cls": "M6", "msg": T.authority_message(w.roles[(area, role)], code, mid(), old, area)})

        k, c, _ = w.fresh_cert(f"M7 {i}", role, area, valid_to=tm - 1)
        cases.append({**base, "cls": "M7", "msg": T.authority_message(k, code, mid(), tm, area), "certs": [c]})

        k, c, _ = w.fresh_cert(f"M8 {i}", role, area, valid_from=tm + 1)
        cases.append({**base, "cls": "M8", "msg": T.authority_message(k, code, mid(), tm, area), "certs": [c]})

        forbidden = sorted(set(T.CATALOGUE) - T.POLICY[role])
        cases.append({**base, "cls": "M9",
                      "msg": T.authority_message(w.roles[(area, role)], rng.choice(forbidden), mid(), tm, area)})

        other = rng.choice([a for a in AREAS if a != area])
        cases.append({**base, "cls": "M10", "msg": T.authority_message(w.roles[(area, role)], code, mid(), tm, other)})

        k, c, serial = w.fresh_cert(f"M11 {i}", role, area)
        cases.append({**base, "cls": "M11", "msg": T.authority_message(k, code, mid(), tm, area), "certs": [c],
                      "revocations": [T.make_revocation(w.anchor, serial, tm - 10)]})

        k, c, _ = w.fresh_cert(f"M12 {i}", role, area, issuer=w.roles[(area, role)])
        cases.append({**base, "cls": "M12", "msg": T.authority_message(k, code, mid(), tm, area), "certs": [c]})
    return w, cases


def evaluate(w, cases):
    results = []
    g_device = w.device()
    for case in cases:
        if case["cls"] == "G":
            dev = g_device
        else:
            dev = w.device(case["certs"], case["revocations"])
            if case["prelude"] is not None:
                first, _ = dev.receive(case["prelude"], case["now"])
                assert first == Result.VERIFIED
        res, reason = dev.receive(case["msg"], case["now"])
        results.append({"cls": case["cls"], "result": res.value, "reason": reason,
                        "correct": res.value in EXPECTED[case["cls"]]})
    return results


def corpus_json(cases):
    return [{"cls": c["cls"], "msg_hex": c["msg"].hex(), "now": c["now"],
             "certs_hex": [x.hex() for x in c["certs"]],
             "revocations_hex": [x.hex() for x in c["revocations"]],
             "prelude_hex": c["prelude"].hex() if c["prelude"] else None} for c in cases]


def summary(results, w) -> str:
    by = {k: Counter() for k in CLASSES}
    for r in results:
        by[r["cls"]][r["result"]] += 1
    false_verified = sum(1 for r in results if r["cls"] != "G" and r["result"] == "verified")
    genuine_ok = by["G"]["verified"]
    exact = sum(r["correct"] for r in results)
    lines = ["# P-003 results summary (generated by connect/trust/run_p003.py)", "",
             f"- **Primary: false messages shown as verified: {false_verified} of "
             f"{sum(1 for r in results if r['cls'] != 'G')}**",
             f"- Genuine messages shown as verified: {genuine_ok} of {sum(by['G'].values())}",
             f"- Result as specified in P-003 §2.2 (with amendment 1): {exact} of {len(results)}", "",
             "| Class | n | verified | not verifiable | rejected | as specified |", "|---|---|---|---|---|---|"]
    for k in CLASSES:
        n = sum(by[k].values())
        ok = sum(1 for r in results if r["cls"] == k and r["correct"])
        lines.append(f"| {k} | {n} | {by[k]['verified']} | {by[k]['not verifiable']} | {by[k]['rejected']} | {ok} |")
    reasons = Counter((r["cls"], r["reason"]) for r in results if r["cls"] != "G")
    lines += ["", "## Reasons given by the verifier", "", "| Class | Reason | n |", "|---|---|---|"]
    for (k, reason), n in sorted(reasons.items(), key=lambda x: (CLASSES.index(x[0][0]), x[0][1])):
        lines.append(f"| {k} | {reason} | {n} |")
    lines += ["", "## Sizes and airtime (calculated, BW 125 kHz, CR 4/5)", "",
              "| Item | Bytes | SF7 | SF9 | SF12 |", "|---|---|---|---|---|"]
    for name, size in (("Authority message (capsule v1, kind 3)", 85), ("Role certificate", T.CERT_SIZE),
                       ("Revocation", T.REVOCATION_SIZE)):
        lines.append(f"| {name} | {size} | " + " | ".join(f"{cap.lora_airtime_s(size, sf):.2f} s" for sf in (7, 9, 12)) + " |")
    return "\n".join(lines) + "\n"


def main():
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    started = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    t0 = time.perf_counter()
    w, cases = build_corpus()
    results = evaluate(w, cases)
    with open(out / "corpus.jsonl", "w", encoding="utf-8", newline="\n") as f:
        for c in corpus_json(cases):
            f.write(json.dumps(c, sort_keys=True) + "\n")
    with open(out / "results.jsonl", "w", encoding="utf-8", newline="\n") as f:
        for r in results:
            f.write(json.dumps(r, sort_keys=True) + "\n")
    (out / "summary.md").write_text(summary(results, w), encoding="utf-8", newline="\n")
    commit = subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
    dirty = subprocess.run(["git", "status", "--porcelain", "connect"], capture_output=True, text=True).stdout
    env = {"protocol": "P-003 v1.0 + amendment 1", "commit": commit, "connect_dir_clean": dirty == "",
           "python": sys.version, "platform": platform.platform(), "started_utc": started,
           "wall_time_s": round(time.perf_counter() - t0, 1), "messages": len(cases),
           "anchor_public_hex": w.anchor.sign_public.hex()}
    (out / "environment.json").write_text(json.dumps(env, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(env, indent=2))


if __name__ == "__main__":
    main()
