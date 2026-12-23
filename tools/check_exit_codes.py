"""Damage a temporary copy of the repository and require that the CI commands fail on it.

    python tools/check_exit_codes.py

A green job only means something if each command returns an error when something is wrong. This script copies the
repository, damages results, data and tests in the copy, runs the commands from .github/workflows/tests.yml there, and
requires both a non-zero exit code and the message that belongs to the damage. It also requires the published number of
tests in each suite, because Python 3.10 and 3.11 exit with 0 when no tests are found.

The same commands are run on the undamaged repository by the other CI steps. The repository itself is not modified.
Not covered: the QR and sound suites beyond their unittest call (they need extra libraries), and
assistant/evaluate.py on its own, which prints scores and has no pass or fail limit.
Standard library only.
"""
import concurrent.futures
import json
import os
import pathlib
import shutil
import subprocess
import sys
import tempfile
import textwrap

ROOT = pathlib.Path(__file__).resolve().parent.parent
PARTS = [".github", "assistant", "connect", "demo", "evidence", "simulator", "tools"]
# Tests found without optional libraries. A module that needs a missing library still counts as one test.
SUITES = {"demo": 15, "assistant": 10, "connect/capsule": 26, "connect/sim": 44, "connect/trust": 8,
          "assistant/eval2": 10, "assistant/eval3": 10}
FAULTY_TEST = "import unittest\n\n\nclass Fault(unittest.TestCase):\n    def test_fault(self):\n        self.fail('planted')\n"


def edit(path, change):
    """Apply change() to a file as text, keeping its line ends."""
    before = path.read_bytes().decode("utf-8")
    after = change(before)
    assert before != after, f"{path}: the damage changed nothing"
    path.write_bytes(after.encode("utf-8"))


def edit_json(path, change):
    data = json.loads(path.read_text(encoding="utf-8"))
    change(data)
    path.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8", newline="\n")


def inline_step(name):
    """The Python code of a 'shell: python' step in the workflow."""
    lines = (ROOT / ".github/workflows/tests.yml").read_text(encoding="utf-8").splitlines()
    start = next(i for i, line in enumerate(lines) if line.strip().startswith("- name: " + name))
    run = next(i for i in range(start, len(lines)) if lines[i].strip() == "run: |")
    code = []
    for line in lines[run + 1:]:
        if line.strip() and not line.startswith(" " * 10):
            break
        code.append(line)
    return textwrap.dedent("\n".join(code)) + "\n"


def damage(copy):
    for suite in [*SUITES, "connect/qr", "connect/sound"]:
        (copy / suite / "test_zz_fault.py").write_text(FAULTY_TEST, encoding="utf-8")

    def first_run(text):
        first, rest = text.split("\n", 1)
        run = json.loads(first)
        run["receipt_ratio"] += 0.5
        return json.dumps(run) + "\n" + rest

    edit(copy / "evidence/sim/P-002/2026-12-19_run1/runs.jsonl", first_run)
    edit(copy / "evidence/trust/P-003/2026-12-19_run1/summary.md", lambda t: t + "x\n")

    def without_last_table_row(text):
        lines = text.split("\n")
        del lines[max(i for i, line in enumerate(lines) if line.startswith("|"))]
        return "\n".join(lines)

    edit(copy / "evidence/sim/P-009/2026-12-19_run1/summary.md", without_last_table_row)
    edit(copy / "evidence/eval2/2026-12-20_test_rules/rows_S1.json", lambda t: t + " ")
    shutil.copy(copy / "evidence/eval3/2026-12-20_test/rows_S1.json", copy / "evidence/eval3/2026-12-20_test/rows_S9.json")
    edit_json(copy / "evidence/simulator/v0.3-test_results-original.json", lambda d: d.update(planted=True))
    edit(copy / "demo/model.py", lambda t: t + "# planted\n")
    edit_json(copy / "assistant/notices/notices_da.json", lambda d: d["notices"][0]["gold"].update(deadline="planted"))
    edit_json(copy / "assistant/demo/parity_expected.json", lambda d: d.pop())


def main():
    failed = []
    for suite, wanted in SUITES.items():  # one process per suite: test modules in different folders share names
        code = ("import sys, unittest; "
                "print(unittest.TestLoader().discover(sys.argv[1]).countTestCases())")
        out = subprocess.run([sys.executable, "-B", "-c", code, suite], cwd=ROOT, capture_output=True, text=True)
        found = int(out.stdout.split()[-1]) if out.returncode == 0 else -1
        print(f"{suite}: {found} tests found, at least {wanted} required")
        if found < wanted:
            failed.append(f"{suite}: too few tests")

    with tempfile.TemporaryDirectory() as d:
        copy, hashes = pathlib.Path(d) / "damaged", pathlib.Path(d) / "hashes"
        for part in PARTS:
            shutil.copytree(ROOT / part, copy / part, ignore=shutil.ignore_patterns("__pycache__"))
        damage(copy)
        for part in ("assistant", "evidence/llm"):
            shutil.copytree(ROOT / part, hashes / part, ignore=shutil.ignore_patterns("__pycache__"))
        edit(hashes / "evidence/llm/2026-12-19_gemma3-4b_P-001/rules_challenge.json", lambda t: t + " ")

        cases = [(f"unittest in {suite}", [sys.executable, "-m", "unittest", "discover", "-s", suite, "-p",
                                           "test_zz_fault.py"], ["FAILED (failures=1)"], copy)
                 for suite in [*SUITES, "connect/qr", "connect/sound"]]
        cases += [
            ("check_tables.py", [sys.executable, "tools/check_tables.py"],
             ["published", "expected 84 table rows, found 83"], copy),
            ("reproduce_assistant.py", [sys.executable, "tools/reproduce_assistant.py"],
             ["rows_S1.json DIFFERS FROM", "rows_S9.json was NOT PRODUCED"], copy),
            ("reproduce_simulator.py", [sys.executable, "tools/reproduce_simulator.py"], ["results DIFFER from"], copy),
            ("reproduce_connect.py (first run of each)", [sys.executable, "tools/reproduce_connect.py", "--step", "100000"],
             ["P-002: run 0 differs in ['receipt_ratio']", "summary.md DIFFERS from", "2 mismatches"], copy)]
        for name, message, folder in (
                ("Re-run a sample of the P-002 grid", "AssertionError: (0, 'receipt_ratio'", copy),
                ("Check published hashes", "model.py: SHA-256 differs", copy),
                ("Check P-001 evidence", "rules output on development differs", copy),
                ("Check P-001 evidence", "rules_challenge.json: hash differs", hashes)):
            cases.append((f"step '{name}': {message[:45]}", [sys.executable, "-c", inline_step(name)], [message], folder))
        if shutil.which("node"):
            cases.append(("test_parity.js", ["node", "assistant/demo/test_parity.js"], ["expected 262 notices"], copy))
        else:
            print("test_parity.js: not tried, node is not installed")

        def run(case):
            out = subprocess.run(case[1], cwd=case[3], capture_output=True, text=True, encoding="utf-8",
                                 env={**os.environ, "PYTHONIOENCODING": "utf-8", "PYTHONDONTWRITEBYTECODE": "1"})
            return out.returncode, out.stdout + out.stderr

        with concurrent.futures.ThreadPoolExecutor(min(4, os.cpu_count() or 1)) as pool:
            for (name, _, messages, _), (code, text) in zip(cases, pool.map(run, cases)):
                missing = [m for m in messages if m not in text]
                ok = code != 0 and not missing
                print(f"{name}: exit code {code}, {'as required' if ok else 'NOT AS REQUIRED'}")
                if not ok:
                    failed.append(name)
                    print(f"  expected a failure with {messages}\n{text[-1500:]}")
    print(f"{len(failed)} problems" if failed else f"all {len(cases)} damaged runs failed as they should")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
