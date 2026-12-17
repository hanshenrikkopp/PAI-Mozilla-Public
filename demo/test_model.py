import unittest
from model import Notice, local_view, delivery

CITIZEN = [("citizen-a", "citizen-b")]
ENTERPRISE = [("enterprise-relay", "enterprise-b")]
BRIDGE = [("citizen-a", "enterprise-relay"), ("enterprise-relay", "citizen-b")]

class SyntheticModelTests(unittest.TestCase):
    def notice(self, issuer="fictional-authority", integrity=True, expires=10):
        return Notice(issuer, integrity, expires, "Fictional practice notice")

    def test_01_allowed_fixture(self):
        self.assertEqual(local_view(self.notice(), 1)["fixture_status"], "synthetic-allowed")
    def test_02_unknown_issuer(self):
        self.assertIsNone(local_view(self.notice(issuer="other"), 1)["guidance"])
    def test_03_integrity_failure(self):
        self.assertEqual(local_view(self.notice(integrity=False), 1)["fixture_status"],"blocked")
    def test_04_expiry_boundary(self):
        self.assertEqual(local_view(self.notice(), 10)["fixture_status"],"blocked")
    def test_05_after_expiry(self):
        self.assertIsNone(local_view(self.notice(), 11)["guidance"])
    def test_06_citizen_only(self):
        self.assertEqual(delivery("citizen-a","citizen-b",CITIZEN),{"state":"route-only-pending","hops":1})
    def test_07_enterprise_only(self):
        self.assertEqual(delivery("enterprise-relay","enterprise-b",ENTERPRISE,relay_opt_in=True)["hops"],1)
    def test_08_isolated_networks(self):
        self.assertEqual(delivery("citizen-a","citizen-b",BRIDGE,relay_opt_in=True)["state"],"no-path")
    def test_09_authorized_shared_path(self):
        self.assertEqual(delivery("citizen-a","citizen-b",BRIDGE,authorized_cross=True,relay_opt_in=True),{"state":"route-only-pending","hops":2})
    def test_10_no_opt_in(self):
        self.assertEqual(delivery("citizen-a","citizen-b",BRIDGE,authorized_cross=True)["state"],"no-path")
    def test_11_private_traffic_not_forwarded(self):
        self.assertEqual(delivery("citizen-a","citizen-b",BRIDGE,authorized_cross=True,relay_opt_in=True,traffic="private")["state"],"no-path")
    def test_12_relay_without_power(self):
        self.assertEqual(delivery("citizen-a","citizen-b",BRIDGE,powered={"citizen-a","citizen-b"},authorized_cross=True,relay_opt_in=True)["state"],"no-path")
    def test_13_endpoint_receipt_distinct(self):
        self.assertEqual(delivery("citizen-a","citizen-b",CITIZEN,end_receipt=True)["state"],"fixture-receipt")
    def test_14_receipt_without_path_rejected(self):
        self.assertEqual(delivery("citizen-a","citizen-b",[],end_receipt=True)["state"],"no-path")
    def test_15_unknown_endpoint(self):
        self.assertEqual(delivery("citizen-a","unknown",CITIZEN)["state"],"blocked")

if __name__ == "__main__":
    unittest.main(verbosity=2)
