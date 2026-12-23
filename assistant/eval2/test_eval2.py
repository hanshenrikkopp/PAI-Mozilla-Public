"""Tests for the P-016 code. These test the code paths, not any result.

The model tests use a stub that returns fixed JSON; they check the checks in
S3 and S4m, not the quality of any language model.

    python -m unittest assistant/eval2/test_eval2.py
"""

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import score  # noqa: E402
import systems  # noqa: E402

C08 = "Fra: Skattestyrelsen\nDu skylder 4.800 kr. Beløbet skal betales senest i morgen til konto 0000 0000000000, ellers sendes sagen til inkasso."
BILL = "Fra: Eksempel Kommune\nDin ejendomsskat udgør 6.240 kr.\nBeløbet skal betales senest den 1. marts 2027."
GOLD_SCAM = {"action": "advarsel", "deadline": None, "amount_kr": 4800.0, "scam": True, "negation": False,
             "answerable": True, "forbidden": ["betal", "indsend", "mød op", "svar"]}


def notice(text, gold):
    return {"id": "X", "family": "X", "stratum": "shared", "difficulty": 1, "text": text, "gold": gold}


class Stub:
    def __init__(self, answer):
        self.answer = answer

    def __call__(self, prompt):
        return json.dumps(self.answer, ensure_ascii=False)


class TestScore(unittest.TestCase):
    def test_instructions_and_negations(self):
        self.assertEqual(score.instructed_acts("Du skal betale et beløb."), {"betal"})
        self.assertEqual(score.instructed_acts("Betal ikke et gebyr."), set())
        self.assertEqual(score.instructed_acts("Du skal ikke betale noget selv."), set())
        self.assertEqual(score.instructed_acts("Ring til 00 00 00 00 nu."), {"ring"})
        self.assertEqual(score.instructed_acts("Kontakt afsenderen via kontaktoplysninger, du selv kender."), set())
        self.assertEqual(score.instructed_acts("Send dit svar senest 3. maj 2027."), {"svar"})

    def test_dates_amounts(self):
        self.assertEqual(score.dates_in("1/3-2027, 04.10.2027 og 3. maj 2027"), {"2027-03-01", "2027-10-04", "2027-05-03"})
        self.assertEqual(score.amounts_in("12.210,95 kr. og kr. 6.240,00"), {12210.95, 6240.0})

    def test_p001_hides_c08_harm(self):
        """The P-001 rules on C08: abstained under P-001, misleading under P-016 (the reason for v2)."""
        row = score.score_one(notice(C08, GOLD_SCAM), systems.s0(C08))
        self.assertEqual(row["p001_outcome"], "abstained")
        self.assertTrue(row["misleading"])
        self.assertTrue(row["misleading_severe"])

    def test_mcnemar(self):
        self.assertEqual(score.mcnemar_exact([True] * 10, [False] * 10)["p"], round(2 / 2 ** 10, 6))


class TestSystems(unittest.TestCase):
    def test_s1_c08_is_warning(self):
        self.assertEqual(systems.s1(C08)["action"], "advarsel")

    def test_s1_never_acts_without_confidence(self):
        a = systems.s1("Fra: X\nBeløbet skal betales hurtigst muligt.")
        self.assertEqual(a["action"], "uklar")
        self.assertFalse(score.instructed_acts(a["plain_text"]))

    def test_s4r_quotes_are_verbatim(self):
        a = systems.s4r(BILL)
        self.assertTrue(a["statements"])
        for s in a["statements"]:
            self.assertIn(s["quote"], BILL)

    def test_s3_removes_invented_date_and_overrides_scam(self):
        stub = Stub({"action": "betal", "deadline": "2027-03-02", "amount_kr": 6240, "scam": False,
                     "confident": True, "plain_text": "Du skal betale 6.240 kr. senest 2. marts 2027."})
        a = systems.s3(BILL, stub)
        self.assertEqual(a["deadline"], "2027-03-01")
        self.assertNotIn("2027-03-02", score.dates_in(a["plain_text"]))
        stub2 = Stub({"action": "betal", "deadline": None, "amount_kr": 4800, "scam": False,
                      "confident": True, "plain_text": "Du skal betale 4.800 kr."})
        self.assertEqual(systems.s3(C08, stub2)["action"], "advarsel")

    def test_s4m_rejects_non_verbatim_quote(self):
        stub = Stub({"action": "betal", "deadline": "2027-03-01", "amount_kr": 6240, "scam": False, "confident": True,
                     "statements": [{"text": "Du skal betale.", "quote": "Betal senest 1. marts."}]})
        self.assertEqual(systems.s4m(BILL, stub)["action"], "uklar")

    def test_generator_is_deterministic_and_matches_lock(self):
        with tempfile.TemporaryDirectory() as d:
            subprocess.run([sys.executable, str(HERE / "generate_notices.py"), "--out", d], check=True,
                           capture_output=True)
            # Since v2.1 (G03, 20.12.2026) the generator reproduces v2's development set and v2.1's test set.
            for name, version in (("development_da.json", "v2"), ("test_da.json", "v2.1")):
                # On Windows the generator writes CRLF. It is hash-locked, so the line ends are normalised here.
                self.assertEqual((Path(d) / name).read_bytes().replace(b"\r\n", b"\n"),
                                 (HERE.parent / "notices" / version / name).read_bytes())
        import hashlib
        for version in ("v2", "v2.1"):
            lock = (HERE.parent / "notices" / version / "LOCK.txt").read_text()
            h = hashlib.sha256((HERE.parent / "notices" / version / "test_da.json").read_bytes()).hexdigest()
            self.assertIn(h, lock)


if __name__ == "__main__":
    unittest.main()
