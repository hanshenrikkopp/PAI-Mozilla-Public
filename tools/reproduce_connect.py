"""Re-run the published PAI Connect experiments and compare with the evidence files.

    python tools/reproduce_connect.py            # every 20th run of P-002, P-004, P-005 and P-009,
                                                 # every 100th run of P-010, all of P-003
    python tools/reproduce_connect.py --step 1   # every run (about 7 minutes on 4 cores for P-002 alone,
                                                 # about 6 minutes for P-010)

P-007 and P-008 need extra libraries and ffmpeg and have their own runners
(connect/qr/run_p007.py, connect/sound/run_p008.py).

The only field allowed to differ is ``run_time_s`` (wall-clock time of one run).
Every other field must be equal (floats within 1e-9). P-003 must be byte-identical.
Standard library only. Exit code 0 means every compared run matched.
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EVIDENCE = ROOT / "evidence"
IGNORED = {"run_time_s"}


def load(path: Path, name: str):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.path.insert(0, str(path.parent))
    spec.loader.exec_module(mod)
    return mod


def same(a, b) -> bool:
    if isinstance(a, float) or isinstance(b, float):
        return isinstance(a, (int, float)) and isinstance(b, (int, float)) and math.isclose(a, b, rel_tol=1e-9, abs_tol=1e-9)
    return a == b


def compare(protocol: str, configs, run, published: Path, step: int, extra=None) -> int:
    rows = [json.loads(line) for line in published.read_text(encoding="utf-8").splitlines()]
    if len(rows) != len(configs):
        print(f"{protocol}: {len(configs)} configurations but {len(rows)} published runs")
        return 1
    bad = 0
    checked = 0
    for i in range(0, len(rows), step):
        got = run(configs[i])
        if extra:
            got = {**extra(i), **got}
        want = rows[i]
        keys = (set(got) | set(want)) - IGNORED
        diff = [k for k in sorted(keys) if not same(got.get(k), want.get(k))]
        checked += 1
        if diff:
            bad += 1
            print(f"{protocol}: run {i} differs in {diff}")
    print(f"{protocol}: {checked - bad} of {checked} re-run configurations match {published.relative_to(ROOT)}")
    return bad


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--step", type=int, default=20, help="re-run every STEP-th configuration (1 = all)")
    args = ap.parse_args()
    failures = 0

    p2 = load(ROOT / "connect/sim/run_p002.py", "run_p002")
    grid = list(p2.primary_grid()) + list(p2.sensitivity_grid())
    n_primary = len(list(p2.primary_grid()))
    failures += compare("P-002", grid, p2._run, EVIDENCE / "sim/P-002/2026-12-19_run1/runs.jsonl", args.step,
                        extra=lambda i: {"part": "primary" if i < n_primary else "sensitivity"})

    p4 = load(ROOT / "connect/sim/run_p004.py", "run_p004")
    failures += compare("P-004", list(p4.grid()), p4._run, EVIDENCE / "sim/P-004/2026-12-19_run1/runs.jsonl", args.step)

    p5 = load(ROOT / "connect/sim/run_p005.py", "run_p005")
    failures += compare("P-005", list(p5.grid()), p5._run, EVIDENCE / "sim/P-005/2026-12-19_run1/runs.jsonl", args.step)

    p9 = load(ROOT / "connect/sim/run_p009.py", "run_p009")
    failures += compare("P-009", list(p9.grid()), p9._run, EVIDENCE / "sim/P-009/2026-12-19_run1/runs.jsonl", args.step)

    p10 = load(ROOT / "connect/sim/run_p010.py", "run_p010")
    failures += compare("P-010", list(p10.grid()), p10._run, EVIDENCE / "sim/P-010/2026-12-19_run1/runs.jsonl",
                        1 if args.step == 1 else args.step * 5)

    p3 = load(ROOT / "connect/trust/run_p003.py", "run_p003")
    world, cases = p3.build_corpus()
    results = p3.evaluate(world, cases)
    out = {
        "corpus.jsonl": "".join(json.dumps(c, sort_keys=True) + "\n" for c in p3.corpus_json(cases)),
        "results.jsonl": "".join(json.dumps(r, sort_keys=True) + "\n" for r in results),
        "summary.md": p3.summary(results, world),
    }
    folder = EVIDENCE / "trust/P-003/2026-12-19_run1"
    for name, text in out.items():
        ok = (folder / name).read_text(encoding="utf-8") == text
        failures += not ok
        print(f"P-003: {name} {'identical to' if ok else 'DIFFERS from'} the published file")

    print("all compared runs match" if failures == 0 else f"{failures} mismatches")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
