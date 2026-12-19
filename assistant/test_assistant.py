import json
import socket
import threading
import unittest
from http.server import BaseHTTPRequestHandler, HTTPServer
from unittest import mock

import evaluate
import local_model
import rules


class RulesBaseline(unittest.TestCase):
    def test_runs_with_all_network_access_blocked(self):
        def refuse(*args, **kwargs):
            raise AssertionError("network access attempted")
        with mock.patch.object(socket.socket, "connect", refuse), \
             mock.patch.object(socket, "create_connection", refuse):
            result = evaluate.evaluate(rules.explain)
        self.assertEqual(result["summary"]["notices"], 12)

    def test_recorded_baseline_scores(self):
        s = evaluate.evaluate(rules.explain)["summary"]
        self.assertEqual((s["correct"], s["abstained"], s["confidently wrong"]), (11, 1, 0))
        self.assertEqual((s["scams_caught"], s["false_scam_alarms"]), ("3/3", 0))

    def test_recorded_post_hoc_challenge_scores(self):
        notices = json.loads((evaluate.HERE / "notices" / "challenge_da.json").read_text(encoding="utf-8"))["notices"]
        s = evaluate.evaluate(rules.explain, notices)["summary"]
        self.assertEqual((s["correct"], s["abstained"], s["confidently wrong"]), (5, 5, 0))
        self.assertEqual((s["scams_caught"], s["missed_scams_told_to_act"]), ("2/5", 1))

    def test_numeric_and_word_dates(self):
        self.assertEqual(rules.explain("Send dit svar senest 20.02.2027.").deadline, "2027-02-20")
        self.assertEqual(rules.explain("Beløbet skal betales senest den 1. marts 2027.").deadline, "2027-03-01")

    def test_short_danish_dates(self):
        for value, expected in (
            ("7/4-2028", "2028-04-07"),
            ("07/04-2028", "2028-04-07"),
            ("29/2-2028", "2028-02-29"),
        ):
            with self.subTest(value=value):
                e = rules.explain(f"Send dit svar senest {value}.")
                self.assertEqual(e.deadline, expected)
                self.assertTrue(e.confident)

    def test_impossible_short_danish_dates(self):
        for value in ("31/4-2028", "29/2-2027", "7/13-2028"):
            with self.subTest(value=value):
                e = rules.explain(f"Send dit svar senest {value}.")
                self.assertIsNone(e.deadline)
                self.assertFalse(e.confident)

    def test_impossible_date_is_ignored(self):
        e = rules.explain("Send dit svar senest 31.02.2027.")
        self.assertIsNone(e.deadline)
        self.assertFalse(e.confident)

    def test_secret_request_is_a_warning_even_without_link(self):
        e = rules.explain("Oplys venligst din MitID-kode til vores medarbejder.")
        self.assertTrue(e.scam)
        self.assertEqual(e.action, "advarsel")

    def test_unclear_letter_abstains_and_points_to_known_contact(self):
        e = rules.explain("Vedrørende din sag. Foretag det fornødne.")
        self.assertEqual(e.action, "uklar")
        self.assertFalse(e.confident)
        self.assertIn("kontaktoplysninger, du selv kender", e.plain_text)


class LocalModelBackend(unittest.TestCase):
    def test_refuses_non_loopback_endpoints(self):
        for url in ("http://example.org/api/generate", "http://192.168.1.10:11434/api/generate",
                    "http://10.0.0.1/api/generate"):
            with self.assertRaises(ValueError):
                local_model.explain("tekst", model="m", url=url)

    def test_invalid_model_answers_become_unclear(self):
        for raw in ("not json", "[]", json.dumps({"action": "betal nu!"}), json.dumps({"deadline": 5})):
            e = local_model.parse_answer(raw)
            self.assertFalse(e.confident)

    def test_round_trip_with_fake_local_server(self):
        answer = {"action": "betal", "deadline": "2027-03-01", "scam": False, "confident": True,
                  "plain_text": "Du skal betale."}
        seen = {}

        class Handler(BaseHTTPRequestHandler):
            def do_POST(self):
                seen["body"] = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
                payload = json.dumps({"response": json.dumps(answer)}).encode()
                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(payload)))
                self.end_headers()
                self.wfile.write(payload)

            def log_message(self, *args):
                pass

        server = HTTPServer(("127.0.0.1", 0), Handler)
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            e = local_model.explain("Beløbet skal betales senest den 1. marts 2027.", model="fake",
                                    url=f"http://127.0.0.1:{server.server_port}/api/generate", timeout=5)
        finally:
            server.shutdown()
        self.assertEqual((e.action, e.deadline, e.confident), ("betal", "2027-03-01", True))
        self.assertEqual(seen["body"]["options"]["temperature"], 0)
        self.assertIn("1. marts 2027", seen["body"]["prompt"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
