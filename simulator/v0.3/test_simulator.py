"""Reproduce the local scenarios and write one machine-readable result file."""

import json
from itertools import combinations, product
from math import ceil, dist
from pathlib import Path
import random
from tempfile import TemporaryDirectory
import unittest

from simulator import Link, ROUTES, Simulator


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
        advance(sim, 4)
        self.assertEqual(len(sim.inbox["pai-b"]), 100)
        self.assertFalse(sim.replies)
        replies = [sim.reply("pai-b", key, synthetic(192, key)) for key in ids]
        advance(sim, 8)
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
                key = sim.send("pai-a", "pai-b", synthetic(192), ttl=10)
                advance(sim, 6)
                self.assertTrue(key in sim.pending)
                item = sim.pending[key]
                self.assertTrue(all(legs[0].hops[-1].attempts <= 4 for legs in item.legs.values()))
                self.assertTrue(any(event[:2] == ("retry_wait", key) for event in sim.events))
                advance(sim, 4)
                self.assertTrue(key not in sim.pending)
                self.assertIn(("expired", key), sim.events)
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


    def test_hybrid_graph_uses_wifi_mesh_and_radio(self):
        sim = Simulator(links=[
            Link("windows", "entry", "wifi", "wifi", 1024),
            Link("entry", "bridge", "mesh", "mesh", 160),
            Link("bridge", "mac", "radio", "radio", 64),
        ])
        sim.trace_links = True
        key = sim.send("pai-a", "pai-b", synthetic(2648))
        sim.step()
        self.assertEqual(sim.device_inbox["mac"][key], synthetic(2648))
        trace = [event for event in sim.events if event[:2] == ("link_tx", key)]
        self.assertEqual(list(dict.fromkeys(event[2] for event in trace)), ["wifi", "mesh", "radio"])
        self.assertTrue(all(event[3] <= {"wifi": 1024, "mesh": 160, "radio": 64}[event[2]]
                            for event in trace))
        sim.reply("pai-b", key, synthetic(192))
        sim.step()
        self.assertIn(key, sim.receipts)
        self.assertIn(key, sim.replies)
        self.record(sim)

    def test_relay_chooses_new_edge_after_original_source_goes_offline(self):
        links = [
            Link("windows", "entry", "wifi", "wifi", 160),
            Link("entry", "primary", "mesh", "mesh", 160),
            Link("primary", "mac", "wifi", "wifi", 160),
            Link("entry", "backup", "radio", "radio", 64),
            Link("backup", "exit", "mesh", "mesh", 160),
            Link("exit", "mac", "wifi", "wifi", 160),
        ]
        for hop_limit, expected in ((3, False), (4, True)):
            with self.subTest(hop_limit=hop_limit):
                with TemporaryDirectory() as directory:
                    checkpoint = Path(directory) / "hybrid.json"
                    sim = Simulator(links=links, checkpoint=checkpoint)
                    sim.offline.add("backup")
                    blocked = frozenset({"entry", "primary"})
                    sim.blocked_links.add(blocked)
                    key = sim.send("pai-a", "pai-b", synthetic(192), hop_limit=hop_limit)
                    sim.step()
                    self.assertTrue(sim.relay_queues["entry"])
                    self.assertFalse(sim.receipts)
                    sim.offline.update({"windows", "primary"})
                    sim.offline.remove("backup")
                    sim.restart_relay("entry")
                    sim = Simulator.resume(checkpoint)
                    sim.step()
                    self.assertEqual(key in sim.device_inbox["mac"], expected)
                    self.assertFalse(sim.receipts)
                    if expected:
                        self.assertIn(("relay_rerouted", key, "entry", "backup"), sim.events)
                        self.assertEqual(sim.device_inbox["mac"][key], synthetic(192))
                        sim.offline.remove("windows")
                        advance(sim, 2)
                        self.assertIn(key, sim.receipts)
                    else:
                        advance(sim, 30)
                        self.assertIn(("expired", key), sim.events)
                        self.assertFalse(sim.relay_queues["entry"])
                        self.assertFalse(sim.inbox["pai-b"])
                        self.assertFalse(sim.receipts)
                    self.assertEqual(sim.false_receipts, 0)
                    self.record(sim, f"relay_reroute_hops_{hop_limit}")

    def test_source_can_switch_only_to_an_explicitly_provisioned_holder(self):
        links = [
            Link("windows", "router", "wifi", "wifi", 64),
            Link("iphone", "router", "wifi", "wifi", 64),
            Link("router", "mac", "wifi", "wifi", 64),
        ]
        for copies in ((), ("iphone",)):
            with self.subTest(copies=copies):
                sim = Simulator(links=links)
                sim.fault = lambda r, c, d, h, o, data: () if sim.now == 1 else (data,)
                key = sim.send("pai-a", "pai-b", synthetic(192), source="windows", copies=copies)
                sim.step()
                self.assertFalse(sim.relay_queues["router"])
                sim.offline.add("windows")
                advance(sim, 3)
                self.assertEqual(key in sim.device_inbox["mac"], bool(copies))
                self.assertEqual(key in sim.receipts, bool(copies))
                if not copies:
                    sim.offline.remove("windows")
                    advance(sim, 2)
                    self.assertIn(key, sim.receipts)
                self.record(sim, f"explicit_source_copy_{bool(copies)}")

    def test_retry_cooldown_preserves_valid_payload_until_recovery(self):
        sim = Simulator(retries=1, retry_wait=4, links=[
            Link("windows", "mac", "radio", "radio", 64),
        ])
        sim.fault = lambda r, c, d, h, o, data: () if sim.now <= 2 else (data,)
        key = sim.send("pai-a", "pai-b", synthetic(192), ttl=12)
        advance(sim, 2)
        self.assertIn(("retry_wait", key, "mac", 6), sim.events)
        before = sim.frames
        advance(sim, 3)
        self.assertEqual(sim.frames, before)
        self.assertTrue(key in sim.pending)
        self.assertFalse(sim.receipts)
        advance(sim, 2)
        self.assertEqual(sim.device_inbox["mac"][key], synthetic(192))
        self.assertIn(key, sim.receipts)
        self.assertEqual(sim.latencies, [6])
        self.record(sim)

    def test_link_capacity_shared_by_both_directions_and_feedback(self):
        link = Link("windows", "mac", "radio", "radio", 64, 190)
        sim = Simulator(links=[link])
        a = sim.send("pai-a", "pai-b", synthetic(192), ttl=40)
        b = sim.send("pai-b", "pai-a", synthetic(192, 1), ttl=40)
        used = []
        for _ in range(20):
            before = sim.bytes_sent
            sim.step()
            used.append(sim.link_usage[link.key])
            self.assertEqual(sim.bytes_sent - before, used[-1])
            self.assertLessEqual(used[-1], link.budget)
        self.assertEqual(set(sim.receipts), {a, b})
        self.assertGreater(sim.feedback_bytes, 0)
        self.assertTrue(all(ticks > 1 for ticks in sim.latencies))
        self.assertEqual(sum(used), sim.bytes_sent)
        self.record(sim)

    def test_participation_matrix(self):
        for spacing, percent, relays in product((1.0, 1.65), (1, 5, 10, 25), (False, True)):
            with self.subTest(spacing=spacing, percent=percent, relays=relays):
                runs = []
                for seed in PARTICIPATION_SEEDS:
                    sim, key, connected = participation_run(seed, spacing, percent, relays)
                    delivered = key in sim.inbox["pai-b"]
                    if not connected:
                        self.assertFalse(delivered)
                        self.assertFalse(sim.receipts)
                        self.assertFalse(sim.replies)
                    if sim.receipts or sim.replies:
                        self.assertTrue(delivered)
                    if delivered:
                        self.assertEqual(sim.inbox["pai-b"][key].payload, synthetic(192, seed))
                    self.assertEqual(sim.false_receipts, 0)
                    runs.append((sim, connected))
                latencies = sorted(time for sim, _ in runs for time in sim.latencies)
                totals = ("radio_hops", "transmitted_fragments", "transmitted_bytes",
                          "feedback_fragments", "feedback_bytes", "retries", "duplicates",
                          "receipts", "replies", "queue_rejections", "expiries", "false_delivery_receipts")
                RESULTS[f"participation_{spacing}_{percent}_relays_{relays}"] = {
                    "trials": len(runs),
                    "static_paths_within_hop_limit": sum(connected for _, connected in runs),
                    "delivered": len(latencies),
                    "delivery_percent": 100 * len(latencies) / len(runs),
                    "delivery_ticks_p95": latencies[ceil(.95 * len(latencies)) - 1] if latencies else None,
                    **{metric: sum(sim.metrics()[metric] for sim, _ in runs) for metric in totals},
                }


PARTICIPATION_SEEDS = (42, 43, 44, 45, 46, 47)


def participation_run(seed, spacing, percent, relays):
    rng = random.Random(seed)
    cells = list(product(range(20), range(10)))
    rng.shuffle(cells)
    a = cells.pop(0)
    lower, upper = ((0, 3), (3, 8), (8, 24))[(seed - 42) % 3]
    b = next(cell for cell in cells if lower < dist(a, cell) <= upper)
    cells.remove(b)
    cells = [a, b, *cells[:2 * percent - 2]]
    households = {name: (x * spacing, y * spacing) for name, (x, y) in
                  zip(("windows", "mac", *(f"hh{i}" for i in range(len(cells) - 2))), cells)}
    sites = {
        f"pai{i}": (x * spacing, y * spacing)
        for i, (x, y) in enumerate(product((2, 7, 12, 17), (2, 7)))
    } if relays else {}
    links = []
    for (a, pa), (b, pb) in combinations(households.items(), 2):
        if dist(pa, pb) <= 2.25:
            links.append(Link(a, b, "household", "wifi", 160, 576))
    for (a, pa), (b, pb) in product(households.items(), sites.items()):
        if dist(pa, pb) <= 3.9:
            links.append(Link(a, b, "access", "wifi", 160, 576))
    for (a, pa), (b, pb) in combinations(sites.items(), 2):
        if dist(pa, pb) <= 8.3:
            links.append(Link(a, b, "relay", "radio", 64, 480))

    sim = Simulator(links=links, devices={"windows", "mac"}, queue_limit=8,
                    relay_queue_limit=4, retries=2)
    # Independent static reachability over the union of scheduled links.
    reachable = {"windows"}
    for _ in range(12):
        reachable |= {node for link in links if link.key & reachable for node in link.key}
    connected = "mac" in reachable
    key = sim.send("pai-a", "pai-b", synthetic(192, seed), source="windows", ttl=18, hop_limit=12)
    edges = [link.key for link in links if "windows" in link.key]
    disrupted_link = rng.choice(edges) if edges else None
    if disrupted_link:
        sim.blocked_links.add(disrupted_link)
    disrupted_relay = rng.choice(list(sites)) if sites else None
    if disrupted_relay:
        sim.offline.add(disrupted_relay)
    replied = False
    for tick in range(1, 24):
        if tick == 4 and disrupted_link:
            sim.blocked_links.remove(disrupted_link)
        if tick == 6 and disrupted_relay:
            sim.offline.remove(disrupted_relay)
        sim.step()
        if not replied and key in sim.inbox["pai-b"]:
            sim.reply("pai-b", key, synthetic(192, seed + 100), ttl=6, hop_limit=12)
            replied = True
    return sim, key, connected


if __name__ == "__main__":
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(Scenarios)
    result = unittest.TextTestRunner(verbosity=2).run(suite)
    failures = result.failures + result.errors
    failed_tests = {str(getattr(test, "test_case", test)) for test, _ in failures}
    summary = {
        "seed": SEED,
        "participation_seeds": PARTICIPATION_SEEDS,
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
