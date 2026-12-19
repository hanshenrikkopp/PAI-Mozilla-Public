"""Reproduce the local scenarios and write one machine-readable result file."""

import json
from pathlib import Path
import random
from tempfile import TemporaryDirectory
import unittest

from simulator import ROUTES, Simulator


SIZES = (192, 1280, 2584, 2648)
SEED = 42
RESULTS = {}


def synthetic(size, salt=0):
    return random.Random(SEED + size + salt).randbytes(size)


def advance(sim, ticks=1):
    for _ in range(ticks):
        sim.step()


class Scenarios(unittest.TestCase):
    def record(self, sim, name=None):
        RESULTS[name or self._testMethodName] = sim.metrics()

    def test_normal_100_with_explicit_replies(self):
        sim = Simulator()
        ids = [sim.send("pai-a", "pai-b", synthetic(SIZES[i % 4], i)) for i in range(100)]
        sim.step()
        self.assertEqual(len(sim.inbox["pai-b"]), 100)
        self.assertFalse(sim.receipts)
        self.assertFalse(sim.replies)
        replies = [sim.reply("pai-b", key, synthetic(192, key)) for key in ids]
        sim.step()
        self.assertEqual(set(sim.receipts), set(ids))
        self.assertEqual(sim.replies, {key: [reply] for key, reply in zip(ids, replies)})
        for key in ids:
            self.assertEqual(sim.inbox["pai-b"][key].payload, sim.device_inbox["mac"][key])
        for key in replies:
            self.assertEqual(sim.inbox["pai-a"][key].payload, sim.device_inbox["windows"][key])
        self.assertEqual(sim.metrics()["delivery_percent"], 100)
        self.assertEqual(sim.false_receipts, 0)
        self.record(sim)
        RESULTS[self._testMethodName].update(messages_with_reply=len(sim.replies), messages_submitted=len(ids))

    def test_receipt_return_loss_and_queue_reservation(self):
        sim = Simulator(queue_limit=1)
        key = sim.send("pai-a", "pai-b", synthetic(192))
        sim.step()
        sim.fault = lambda r, c, d, h, o, data: () if c.kind == "receipt" else (data,)
        sim.step()
        self.assertIn(key, sim.inbox["pai-b"])
        self.assertFalse(sim.receipts)
        self.assertFalse(sim.replies)
        with self.assertRaises(OverflowError):
            sim.send("pai-a", "pai-b", synthetic(192))
        sim.fault = lambda r, c, d, h, o, data: (data,)
        sim.step()
        self.assertIn(key, sim.receipts)
        self.assertEqual(sim.false_receipts, 0)
        self.record(sim)
        sim.send("pai-a", "pai-b", synthetic(192))

    def test_internet_and_mobile_outage(self):
        sim = Simulator()
        sim.offline.update({"wan", "cell"})
        sim.allowed.update({"internet", "mobile"})
        key = sim.send("pai-a", "pai-b", synthetic(192))
        sim.step()
        sim.reply("pai-b", key, synthetic(192))
        sim.step()
        self.assertIn(key, sim.receipts)
        self.assertIn(key, sim.replies)
        self.assertTrue(all(event[2] == "wifi_mesh" for event in sim.events if event[0] == "forwarded"))
        self.record(sim)

    def test_relay_outage_and_route_policy(self):
        sim = Simulator()
        sim.offline.update({"mesh", "relay-a"})
        sim.allowed.discard("alternative_radio")
        key = sim.send("pai-a", "pai-b", synthetic(2584))
        sim.step()
        self.assertIn(key, sim.pending)
        self.assertTrue(sim.relay_queues["router-a"])
        self.assertFalse(sim.inbox["pai-b"])
        self.assertFalse(sim.receipts)
        sim.allowed.add("alternative_radio")
        advance(sim, 2)
        self.assertEqual(sim.inbox["pai-b"][key].payload, synthetic(2584))
        self.assertIn(key, sim.receipts)
        self.assertTrue(any(e[:2] == ("forwarded", key) and e[2] == "alternative_radio"
                            for e in sim.events))
        self.record(sim)

    def test_no_route_and_recovery(self):
        sim = Simulator()
        sim.offline.update({"mesh", "relay-a", "alt-radio"})
        key = sim.send("pai-a", "pai-b", synthetic(1280))
        advance(sim, 3)
        self.assertFalse(sim.inbox["pai-b"])
        self.assertFalse(sim.receipts)
        self.assertEqual(sim.retry_rounds, 0)
        self.assertEqual(sim.metrics()["delivery_percent"], 0)
        self.record(sim, "no_route")
        sim.offline.remove("relay-a")
        advance(sim, 2)
        self.assertIn(key, sim.receipts)
        self.assertEqual(sim.metrics()["delivery_ticks_median"], 4)
        self.record(sim, "route_restored")

    def test_fragment_capacities_and_packet_sizes(self):
        for route in ROUTES[:3]:
            for size in SIZES:
                with self.subTest(route=route.name, size=size):
                    sim = Simulator()
                    sim.allowed = {route.name}
                    hops = len(route.backbone) + 1
                    fragments = (size + route.capacity - 1) // route.capacity
                    key = sim.send("pai-a", "pai-b", synthetic(size))
                    sim.step()
                    bitmap = 1 + (size + 7) // 8
                    feedback = (bitmap + route.capacity - 1) // route.capacity + 1
                    feedback_bytes = bitmap + 1 + 40 * feedback
                    self.assertEqual(sim.feedback_frames, 2 * hops * feedback)
                    self.assertEqual(sim.feedback_bytes, 2 * hops * feedback_bytes)
                    self.assertEqual(sim.frames, 2 * hops * (fragments + feedback))
                    self.assertEqual(sim.bytes_sent, 2 * hops * (size + 40 * fragments + feedback_bytes))
                    self.assertEqual(sim.radio_hops, sim.frames)
                    self.assertEqual(sim.inbox["pai-b"][key].payload, synthetic(size))
                    self.record(sim, f"{route.name}_{size}")

    def test_partial_transfer_switches_capacity_and_restarts(self):
        with TemporaryDirectory() as directory:
            checkpoint = Path(directory) / "queue.json"
            sim = Simulator(checkpoint=checkpoint)
            sim.offline.add("mesh")
            sent = []

            def first_round(route, capsule, device, hop, offset, data):
                return () if hop == 1 and offset in (160, 320) else (data,)

            sim.fault = first_round
            key = sim.send("pai-a", "pai-b", synthetic(1280))
            sim.step()
            self.assertFalse(sim.receipts)
            self.assertIn(key, sim.pending)
            self.assertNotIn(key, sim.inbox["pai-b"])
            sim.offline.add("relay-a")
            queued = sim.send("pai-a", "pai-b", synthetic(192))
            sim = Simulator.resume(checkpoint)
            self.assertIn(queued, sim.pending)
            partial = sim.pending[key].legs["mac"][0].hops[1]
            self.assertEqual(partial.attempts, 1)
            self.assertEqual(len(partial.parts), 960)
            self.assertEqual(partial.reported, set(partial.parts))

            def observe(route, capsule, device, hop, offset, data):
                if capsule.id == key and device == "mac" and hop == 0:
                    sent.append((route, offset, len(data)))
                return (data,)

            sim.fault = observe
            advance(sim, 2)
            self.assertEqual(sent, [("alternative_radio", offset, 64) for offset in range(0, 1280, 64)])
            self.assertEqual(sim.inbox["pai-b"][key].payload, synthetic(1280))
            self.assertEqual(set(sim.receipts), {key, queued})
            self.record(sim)

    def test_random_and_burst_loss(self):
        for mode in ("random", "burst"):
            with self.subTest(mode=mode):
                sim = Simulator(retries=10)
                sim.allowed = {"pai_relay"}
                rng = random.Random(SEED)
                attempts, losses = 0, 0

                def drop(route, capsule, device, hop, offset, data):
                    nonlocal attempts, losses
                    attempts += 1
                    lost = rng.random() < 0.04 if mode == "random" else 6 <= attempts <= 15
                    losses += lost
                    return () if lost else (data,)

                sim.fault = drop
                key = sim.send("pai-a", "pai-b", synthetic(2648))
                advance(sim, 15)
                self.assertGreater(losses, 0)
                self.assertGreater(sim.retry_rounds, 0)
                self.assertIn(key, sim.receipts)
                self.assertEqual(sim.inbox["pai-b"][key].payload, synthetic(2648))
                self.record(sim, f"{mode}_loss")

    def test_reordering_and_identical_duplicates(self):
        sim = Simulator()
        sim.reorder = True
        sim.allowed = {"pai_relay"}
        sim.fault = lambda r, c, d, h, o, data: (data, data) if h == 2 and o == 0 else (data,)
        key = sim.send("pai-a", "pai-b", synthetic(2584))
        advance(sim, 2)
        self.assertEqual(sim.inbox["pai-b"][key].payload, synthetic(2584))
        self.assertIn(key, sim.receipts)
        self.assertGreater(sim.duplicates, 2)
        self.record(sim)

    def test_invalid_missing_and_conflicting_fragments_never_receipted(self):
        for mode, marker in (("missing", None), ("changed", "invalid"), ("conflicting", "conflict")):
            with self.subTest(mode=mode):
                sim = Simulator(retries=2)
                sim.allowed = {"pai_relay"}

                def fault(route, capsule, device, hop, offset, data):
                    if hop != 2 or offset:
                        return (data,)
                    changed = bytes([data[0] ^ 1]) + data[1:]
                    return {"missing": (), "changed": (changed,), "conflicting": (data, changed)}[mode]

                sim.fault = fault
                key = sim.send("pai-a", "pai-b", synthetic(192))
                advance(sim, 6)
                self.assertNotIn(key, sim.pending)
                self.assertIn(("retry_limit", key), sim.events)
                self.assertEqual(sim.retry_rounds, 4)
                self.assertNotIn(key, sim.inbox["pai-b"])
                self.assertFalse(sim.receipts)
                self.assertEqual(sim.false_receipts, 0)
                if marker:
                    self.assertIn((marker, key, "mac"), sim.events)
                self.record(sim, f"{mode}_fragment")

    def test_expiry_hop_limit_and_bounded_queue(self):
        sim = Simulator(queue_limit=1)
        key = sim.send("pai-a", "pai-b", synthetic(192), ttl=3, hop_limit=1)
        with self.assertRaises(OverflowError):
            sim.send("pai-b", "pai-a", synthetic(192))
        advance(sim, 3)
        self.assertIn(("expired", key), sim.events)
        self.assertFalse(sim.pending)
        self.assertEqual(sim.frames, 0)
        self.assertFalse(sim.receipts)
        self.record(sim)

    def test_low_participation_and_multiple_authorized_devices(self):
        sim = Simulator()
        sim.offline.update({"windows", "ipad", "mesh", "relay-a", "android"})
        key = sim.send("pai-a", "pai-b", synthetic(1280))
        sim.step()
        self.assertIn(key, sim.device_inbox["mac"])
        self.assertNotIn(key, sim.device_inbox["android"])
        sim.offline.remove("android")
        advance(sim, 2)
        self.assertIn(key, sim.device_inbox["android"])
        self.assertNotIn(key, sim.device_inbox["tablet"])
        self.assertEqual(list(sim.inbox["pai-b"]), [key])
        self.assertIn(key, sim.receipts)
        self.assertEqual(sum(event[:2] == ("receipt_received", key) for event in sim.events), 1)
        self.record(sim)

    def test_concurrent_messages_and_distinct_delivery_stages(self):
        sim = Simulator()
        a = sim.send("pai-a", "pai-b", synthetic(192, 1))
        b = sim.send("pai-b", "pai-a", synthetic(192, 2))
        sim.fault = lambda r, c, d, h, o, data: () if c.id == a and h == 3 else (data,)
        sim.step()
        self.assertTrue(any(event[:2] == ("forwarded", a) for event in sim.events))
        self.assertNotIn(a, sim.inbox["pai-b"])
        self.assertIn(b, sim.inbox["pai-a"])
        self.assertFalse(sim.receipts)
        with self.assertRaises(KeyError):
            sim.reply("pai-b", a, synthetic(192))
        sim.fault = lambda r, c, d, h, o, data: (data,)
        advance(sim, 2)
        self.assertEqual(set(sim.receipts), {a, b})
        self.assertFalse(sim.replies)
        reply = sim.reply("pai-b", a, synthetic(192, 3))
        sim.step()
        self.assertEqual(sim.replies, {a: [reply]})
        self.assertEqual(sim.false_receipts, 0)
        self.record(sim)


    def test_silent_active_wifi_fails_over_for_messages_and_returns(self):
        for kind, first_dropped_hop in (("message", 0), ("message", 3), ("receipt", 0), ("reply", 0)):
            with self.subTest(kind=kind, first_dropped_hop=first_dropped_hop):
                sim = Simulator()
                traffic = []

                def drop(route, capsule, device, hop, offset, data):
                    traffic.append((route, capsule.id, capsule.kind, hop))
                    if route == "wifi_mesh" and capsule.kind == kind and hop >= first_dropped_hop:
                        return ()
                    return (data,)

                sim.fault = drop
                key = sim.send("pai-a", "pai-b", synthetic(192))
                advance(sim, 2)
                reply = sim.reply("pai-b", key, synthetic(192, 1))
                if kind == "receipt":
                    self.assertNotIn(key, sim.receipts)
                advance(sim, 3)
                self.assertIn(key, sim.receipts)
                self.assertEqual(sim.replies[key], [reply])
                target = {"message": key, "receipt": sim.receipts[key], "reply": reply}[kind]
                self.assertIn(("wifi_mesh", target, kind, first_dropped_hop), traffic)
                self.assertIn(("pai_relay", target, kind, 0), traffic)
                self.assertTrue(any(event[:2] == ("route_switched", target) for event in sim.events))
                self.assertEqual(sim.false_receipts, 0)
                self.record(sim, f"silent_wifi_{kind}_hop_{first_dropped_hop}")

    def test_missing_completion_feedback_triggers_switch_without_second_receipt(self):
        sim = Simulator()
        sim.feedback_fault = lambda r, c, d, h, o, data: (
            () if r == "wifi_mesh" and c.kind == "message" and o < 0 else (data,)
        )
        key = sim.send("pai-a", "pai-b", synthetic(192))
        sim.step()
        self.assertIn(key, sim.inbox["pai-b"])
        self.assertIn(key, sim.pending)
        self.assertFalse(sim.receipts)
        sim.step()
        self.assertIn(key, sim.receipts)
        self.assertNotIn(key, sim.pending)
        self.assertIn(("route_switched", key, "mac", "pai_relay"), sim.events)
        self.assertEqual(sum(event[:2] == ("receipt_received", key) for event in sim.events), 1)
        self.assertEqual(list(sim.inbox["pai-b"]), [key])
        self.assertEqual(sim.false_receipts, 0)
        self.record(sim)

    def test_selective_retransmission_depends_on_received_bitmap(self):
        for lose_bitmap in (False, True):
            with self.subTest(lose_bitmap=lose_bitmap):
                sim = Simulator()
                sim.allowed = {"pai_relay"}
                offsets = []

                def data_fault(route, capsule, device, hop, offset, data):
                    if capsule.kind == "message" and device == "mac" and hop == 1:
                        offsets.append((sim.now, offset))
                        if sim.now == 1 and offset == 160:
                            return ()
                    return (data,)

                def feedback_fault(route, capsule, device, hop, offset, data):
                    if lose_bitmap and sim.now == 1 and device == "mac" and hop == 1:
                        return ()
                    return (data,)

                sim.fault = data_fault
                sim.feedback_fault = feedback_fault
                key = sim.send("pai-a", "pai-b", synthetic(192))
                sim.step()
                self.assertNotIn(key, sim.device_inbox["mac"])
                advance(sim, 2)
                self.assertEqual([offset for tick, offset in offsets if tick == 2],
                                 [0, 160] if lose_bitmap else [160])
                self.assertEqual(sim.device_inbox["mac"][key], synthetic(192))
                self.assertIn(key, sim.receipts)
                self.assertGreater(sim.feedback_frames, 0)
                self.assertGreater(sim.feedback_bytes, 40 * sim.feedback_frames)
                self.record(sim, f"bitmap_lost_{lose_bitmap}")

    def test_temporal_relay_delivery_and_restart_with_sender_offline(self):
        with TemporaryDirectory() as directory:
            checkpoint = Path(directory) / "relay-state.json"
            sim = Simulator(checkpoint=checkpoint)
            sim.allowed = {"pai_relay"}
            sim.offline.update({"relay-b", "mac", "android"})
            key = sim.send("pai-a", "pai-b", synthetic(2584))
            sim.step()
            self.assertTrue(sim.relay_queues["relay-a"])
            self.assertFalse(sim.inbox["pai-b"])
            self.assertFalse(sim.receipts)

            sim.offline.update({"windows", "iphone", "ipad"})
            sim.restart_relay("relay-a")
            sim = Simulator.resume(checkpoint)
            sim.offline.remove("relay-b")
            sim.step()
            self.assertTrue(sim.relay_queues["relay-b"])
            self.assertFalse(sim.relay_queues["relay-a"])
            self.assertFalse(sim.receipts)

            sim.offline.difference_update({"mac", "android"})
            sim.offline.add("relay-a")
            sim.restart_relay("relay-b")
            sim.step()
            self.assertEqual(sim.device_inbox["mac"][key], synthetic(2584))
            self.assertEqual(sim.device_inbox["android"][key], synthetic(2584))
            self.assertFalse(sim.receipts)
            self.assertFalse(sim.replies)
            self.assertEqual(sim.false_receipts, 0)
            self.record(sim, "relay_delivery_without_sender")

            sim.offline.difference_update({"relay-a", "windows"})
            advance(sim, 2)
            self.assertIn(key, sim.receipts)
            self.assertEqual(sim.false_receipts, 0)
            self.record(sim, "relay_delivery_receipt_after_reconnect")

    def test_relay_queue_limit_expiry_and_duplicate_retransmission(self):
        sim = Simulator(relay_queue_limit=1)
        sim.allowed = {"pai_relay"}
        sim.offline.add("relay-b")
        first = sim.send("pai-a", "pai-b", synthetic(192), ttl=3)
        second = sim.send("pai-a", "pai-b", synthetic(192, 1), ttl=12)

        def drop_first_bitmap(route, capsule, device, hop, offset, data):
            return () if sim.now == 1 and capsule.id == first and hop == 0 else (data,)

        sim.feedback_fault = drop_first_bitmap
        sim.step()
        self.assertEqual(len(sim.relay_queues["relay-a"]), 1)
        sim.step()
        self.assertEqual(len(sim.relay_queues["relay-a"]), 1)
        self.assertGreater(sim.duplicates, 0)
        self.assertIn(("relay_full", second, "relay-a"), sim.events)
        self.assertFalse(sim.receipts)
        sim.offline.remove("relay-b")
        advance(sim, 3)
        self.assertIn(("expired", first), sim.events)
        self.assertNotIn(first, sim.inbox["pai-b"])
        self.assertNotIn(first, sim.receipts)
        self.assertIn(second, sim.receipts)
        self.assertTrue(all(not queue for queue in sim.relay_queues.values()))
        self.assertEqual(sim.false_receipts, 0)
        self.record(sim)


if __name__ == "__main__":
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(Scenarios)
    result = unittest.TextTestRunner(verbosity=2).run(suite)
    failures = result.failures + result.errors
    failed_tests = {str(getattr(test, "test_case", test)) for test, _ in failures}
    summary = {
        "seed": SEED,
        "tests_passed": result.testsRun - len(failed_tests) - len(result.skipped),
        "tests_failed": len(failed_tests),
        "scenarios": RESULTS,
    }
    if failures:
        summary["failures"] = sorted(failed_tests)
    Path(__file__).with_name("test_results.json").write_text(
        json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    raise SystemExit(0 if result.wasSuccessful() else 1)
