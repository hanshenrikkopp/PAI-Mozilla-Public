"""Local, deterministic transport model for opaque synthetic capsules."""

from dataclasses import asdict, dataclass, field, replace
from itertools import groupby, pairwise
from math import ceil
from pathlib import Path
from statistics import median
import json


DEVICES = {
    "windows": ("pai-a", "Windows-PC"),
    "iphone": ("pai-a", "iPhone"),
    "ipad": ("pai-a", "iPad"),
    "mac": ("pai-b", "Mac"),
    "android": ("pai-b", "Android"),
    "tablet": ("pai-b", "Tablet"),
}
AUTHORIZED = frozenset({"windows", "iphone", "mac", "android", "ipad"})
# The tablet is present in the model without authorization for pai-b.
FRAME_OVERHEAD = 40
MAX_BYTES = 2648


@dataclass(frozen=True)
class Route:
    name: str
    backbone: tuple[str, ...]
    capacity: int
    radio: bool = True


ROUTES = (
    Route("wifi_mesh", ("router-a", "mesh", "router-b"), 1024),
    Route("pai_relay", ("relay-a", "relay-b"), 160),
    Route("alternative_radio", ("alt-radio",), 64),
    Route("internet", ("wan",), 1024, False),
    Route("mobile", ("cell",), 160),
)


ROUTE_BY_NAME = {route.name: route for route in ROUTES}


@dataclass(frozen=True)
class Capsule:
    id: int
    sender: str
    recipient: str
    payload: bytes
    kind: str
    related: int | None
    created: int
    expires: int
    hop_limit: int


@dataclass
class Hop:
    parts: dict[int, int] = field(default_factory=dict)
    reported: set[int] = field(default_factory=set)
    attempts: int = 0
    ready: bool = False
    acknowledged: bool = False
    released: bool = False
    stored: bool = False


@dataclass
class Leg:
    route: str
    path: tuple[str, ...]
    hops: list[Hop]
    confirmations: int = 0


@dataclass
class Delivery:
    capsule: Capsule
    legs: dict[str, list[Leg]] = field(default_factory=dict)
    complete: set[str] = field(default_factory=set)


class Simulator:
    def __init__(self, *, queue_limit=128, relay_queue_limit=256, retries=4, checkpoint=None):
        self.queue_limit = queue_limit
        self.relay_queue_limit = relay_queue_limit
        self.relay_queues = {node: {} for route in ROUTES for node in route.backbone}
        self.retries = retries
        self.checkpoint = Path(checkpoint) if checkpoint else None
        self.now = 0
        self.next_id = 1
        self.pending = {}
        self.inbox = {"pai-a": {}, "pai-b": {}}
        self.device_inbox = {device: {} for device in DEVICES}
        self.receipts = {}
        self.replies = {}
        self.events = []
        self.offline = set()
        self.blocked_links = set()
        self.allowed = {route.name for route in ROUTES if route.radio} - {"mobile"}
        self.fault = lambda route, capsule, device, hop, offset, data: (data,)
        self.feedback_fault = lambda route, capsule, device, hop, offset, data: (data,)
        self.feedback_frames = 0
        self.feedback_bytes = 0
        self.reorder = False
        self.radio_hops = 0
        self.frames = 0
        self.bytes_sent = 0
        self.retry_rounds = 0
        self.duplicates = 0
        self.submitted = 0
        self.latencies = []

    def send(self, sender, recipient, payload, *, ttl=30, hop_limit=8):
        item = self._enqueue(sender, recipient, payload, "message", None, ttl, hop_limit)
        self.submitted += 1
        self.save()
        return item

    def reply(self, sender, original_id, payload, *, ttl=30, hop_limit=8):
        original = self.inbox[sender][original_id]
        if original.kind != "message":
            raise ValueError("A reply requires a received message")
        item = self._enqueue(sender, original.sender, payload, "reply", original_id, ttl, hop_limit)
        self.save()
        return item

    def _enqueue(self, sender, recipient, payload, kind, related, ttl, hop_limit):
        if sender == recipient or sender not in self.inbox or recipient not in self.inbox:
            raise ValueError("Expected two distinct PAI IDs")
        if not isinstance(payload, bytes) or not 1 <= len(payload) <= MAX_BYTES:
            raise ValueError("Expected an opaque bytes object of size 1–2648")
        if ttl <= 0 or hop_limit <= 0:
            raise ValueError("TTL and hop limit must be positive")
        # Independent bounded queues prevent user traffic from consuming receipt capacity.
        if sum((item.capsule.kind == "receipt") == (kind == "receipt")
               for item in self.pending.values()) >= self.queue_limit:
            raise OverflowError("Local queue is full")
        if kind == "message":
            reserved = sum(
                item.capsule.kind == "receipt" or (
                    item.capsule.kind == "message"
                    and item.capsule.id not in self.inbox[item.capsule.recipient]
                )
                for item in self.pending.values()
            )
            if reserved >= self.queue_limit:
                raise OverflowError("Receipt queue has no available reservation")
        capsule = Capsule(self.next_id, sender, recipient, payload, kind, related,
                          self.now, self.now + ttl, hop_limit)
        self.next_id += 1
        self.pending[capsule.id] = Delivery(capsule)
        self.events.append(("queued", capsule.id))
        return capsule.id

    def _devices(self, owner):
        return [device for device in DEVICES if device in AUTHORIZED and DEVICES[device][0] == owner]

    def _candidates(self, capsule, target):
        for route in ROUTES:
            if route.name not in self.allowed or len(route.backbone) + 1 > capsule.hop_limit:
                continue
            backbone = route.backbone if capsule.sender == "pai-a" else route.backbone[::-1]
            for source in self._devices(capsule.sender):
                path = (source, *backbone, target)
                if self._link(*path[:2]):
                    yield route, path
                    break

    def _link(self, source, target):
        return (source not in self.offline and target not in self.offline
                and frozenset((source, target)) not in self.blocked_links)

    def step(self):
        """Advance one tick. Consecutive available hops may operate in the same tick."""
        self.now += 1
        for item in list(self.pending.values()):
            capsule = item.capsule
            if self.now >= capsule.expires:
                self.events.append(("expired", capsule.id))
                self._discard(item)
        for item in list(self.pending.values()):
            capsule = item.capsule
            targets = self._devices(capsule.recipient)
            for device in targets:
                if device not in item.complete:
                    self._advance(item, device)
            if set(targets) == item.complete:
                self._discard(item)
            elif all(device in item.complete or self._exhausted(item, device) for device in targets):
                self.events.append(("retry_limit", capsule.id))
                self._discard(item)
        self.save()

    def _exhausted(self, item, device):
        eligible = {route.name for route in ROUTES
                    if route.name in self.allowed and len(route.backbone) + 1 <= item.capsule.hop_limit}
        exhausted = {leg.route for leg in item.legs[device]
                     if leg.confirmations > self.retries
                     or any(not hop.ready and hop.attempts > self.retries for hop in leg.hops)}
        return bool(eligible) and eligible <= exhausted

    def _discard(self, item):
        for legs in item.legs.values():
            for leg in legs:
                for node in leg.path[1:-1]:
                    self.relay_queues[node].pop((item.capsule.id, leg.path), None)
        del self.pending[item.capsule.id]

    def _advance(self, item, device):
        capsule = item.capsule
        legs = item.legs.setdefault(device, [])
        # Each candidate gets a bounded attempt. No end-to-end feedback by the
        # next round lets the source launch an independent copy on another path.
        for leg in legs:
            if leg.route in self.allowed and self._forward(capsule, device, leg):
                item.complete.add(device)
                return
        used = {leg.route for leg in legs}
        candidates = sorted(self._candidates(capsule, device),
                            key=lambda choice: not all(self._link(*edge) for edge in pairwise(choice[1])))
        for route, path in candidates:
            if route.name in used:
                continue
            if legs:
                self.events.append(("route_switched", capsule.id, device, route.name))
                self.retry_rounds += 1
            leg = Leg(route.name, path, [Hop() for _ in path[1:]])
            legs.append(leg)
            if self._forward(capsule, device, leg):
                item.complete.add(device)
            break

    def _forward(self, capsule, device, leg):
        route = ROUTE_BY_NAME[leg.route]
        size = len(capsule.payload)
        for index, (source, target) in enumerate(pairwise(leg.path)):
            hop = leg.hops[index]
            if hop.acknowledged or hop.attempts > self.retries or not self._link(source, target):
                continue
            previous = leg.hops[index - 1] if index else None
            if previous is not None and (not previous.ready or previous.released):
                continue
            relay = None if target == device else self.relay_queues[target]
            key = (capsule.id, leg.path)
            if relay is not None and not hop.released and not hop.stored:
                if len(relay) >= self.relay_queue_limit:
                    self.events.append(("relay_full", capsule.id, target))
                    continue
            payload = (bytes(previous.parts[offset] for offset in range(size))
                       if previous is not None else capsule.payload)
            self._transfer(capsule, device, route, leg, index, payload)
            if relay is not None and not hop.released and (hop.parts or hop.ready):
                relay[key] = hop
                hop.stored = True
            if hop.acknowledged and previous is not None:
                previous.parts.clear()
                previous.released = True
                previous.stored = False
                self.relay_queues[source].pop(key, None)
        return self._completion_feedback(capsule, device, route, leg)

    def _transmit(self, route, capsule, device, hop, offset, data, *, feedback=False):
        self.frames += 1
        self.bytes_sent += len(data) + FRAME_OVERHEAD
        self.radio_hops += int(route.radio or hop in (0, len(route.backbone)))
        if feedback:
            self.feedback_frames += 1
            self.feedback_bytes += len(data) + FRAME_OVERHEAD
            return self.feedback_fault(route.name, capsule, device, hop, offset, data)
        return self.fault(route.name, capsule, device, hop, offset, data)

    def _transfer(self, capsule, device, route, leg, index, payload):
        hop = leg.hops[index]
        if hop.attempts:
            self.retry_rounds += 1
        hop.attempts += 1
        size = len(payload)
        missing = (offset for offset in range(size) if offset not in hop.reported)
        arrived = []
        for _, offsets in groupby(enumerate(missing), lambda pair: pair[1] - pair[0]):
            run = [offset for _, offset in offsets]
            for start in range(run[0], run[-1] + 1, route.capacity):
                end = min(start + route.capacity, run[-1] + 1)
                frames = self._transmit(route, capsule, device, index, start, payload[start:end])
                arrived.extend((start, frame, end - start) for frame in frames)
        if not arrived:
            return

        self._assemble(capsule, device, route, leg, index, arrived)
        # Feedback contains receiver coverage, not simulator-wide fragment state.
        # A lost or corrupted bitmap leaves the sender's previous view intact.
        bitmap = bytearray(1 + ceil(size / 8))
        bitmap[0] = int(hop.ready)
        for offset in (range(size) if hop.ready else hop.parts):
            bitmap[1 + offset // 8] |= 1 << (offset % 8)
        received = self._feedback(route, capsule, device, index, bytes(bitmap))
        if received is not None:
            hop.acknowledged = bool(received[0])
            hop.reported = {
                offset for offset in range(size)
                if received[1 + offset // 8] & (1 << (offset % 8))
            }

    def _feedback(self, route, capsule, device, index, payload, *, completion=False):
        received = []
        for offset in range(0, len(payload), route.capacity):
            frame = payload[offset:offset + route.capacity]
            wire_offset = -1 - offset if completion else offset
            copies = self._transmit(route, capsule, device, index, wire_offset, frame, feedback=True)
            # The simulated channel drops damaged control frames.
            received.append(next((copy for copy in copies if copy == frame), None))
        if any(frame is None for frame in received):
            return None
        return b"".join(received)

    def _completion_feedback(self, capsule, device, route, leg):
        # The endpoint's transport confirmation is independent of the application receipt.
        if not leg.hops[-1].ready or leg.confirmations > self.retries:
            return False
        edges = list(pairwise(leg.path))
        if not all(self._link(*edge) for edge in edges):
            return False
        leg.confirmations += 1
        for index in reversed(range(len(edges))):
            if self._feedback(route, capsule, device, index, b"C", completion=True) is None:
                return False
        return True

    def _assemble(self, capsule, device, route, leg, index, arrived):
        hop = leg.hops[index]
        target = leg.path[index + 1]
        if hop.ready:
            self.duplicates += len(arrived)
            return
        conflict = False
        for start, data, expected_length in reversed(arrived) if self.reorder else arrived:
            if len(data) != expected_length:
                conflict = True
                continue
            if any(offset in hop.parts for offset in range(start, start + len(data))):
                self.duplicates += 1
            for offset, value in enumerate(data, start):
                if hop.parts.setdefault(offset, value) != value:
                    conflict = True
        if conflict:
            self.events.append(("conflict", capsule.id, target))
            hop.parts.clear()
        if len(hop.parts) != len(capsule.payload):
            return
        assembled = bytes(hop.parts[offset] for offset in range(len(capsule.payload)))
        # Only the endpoint uses the synthetic reference oracle. Relays store
        # opaque bytes and cannot attest to final delivery or authenticity.
        if target == device:
            if assembled != capsule.payload:
                self.events.append(("invalid", capsule.id, device))
                hop.parts.clear()
                return
            self._receive(capsule, device, assembled)
            hop.parts.clear()
        else:
            self.events.append(("forwarded", capsule.id, route.name, target))
            self.events.append(("relay_stored", capsule.id, target, device))
        hop.ready = True

    def restart_relay(self, node):
        """Reload one relay's local queue image without restarting other nodes."""
        if node not in self.relay_queues:
            raise ValueError("Unknown relay")
        queue = self.relay_queues[node]
        image = {key: json.loads(json.dumps(self._encode_hop(hop))) for key, hop in queue.items()}
        queue.clear()
        for (capsule_id, path), row in image.items():
            legs = self.pending[capsule_id].legs[path[-1]]
            leg = next(candidate for candidate in legs if candidate.path == path)
            restored = self._decode_hop(row)
            leg.hops[path.index(node) - 1] = restored
            queue[capsule_id, path] = restored
        self.events.append(("relay_restarted", node))
        self.save()

    @staticmethod
    def _encode_hop(hop):
        return {**vars(hop), "reported": sorted(hop.reported)}

    @staticmethod
    def _decode_hop(row):
        return Hop(**{**row, "parts": {int(key): value for key, value in row["parts"].items()},
                      "reported": set(row["reported"])})


    def _valid_receipt(self, receipt):
        original = self.inbox[receipt.sender].get(receipt.related)
        return (
            original is not None
            and original.kind == "message"
            and original.sender == receipt.recipient
            and receipt.payload == original.id.to_bytes(8, "big")
        )

    @property
    def false_receipts(self):
        accepted = {capsule.id: capsule for inbox in self.inbox.values() for capsule in inbox.values()
                    if capsule.kind == "receipt"}
        return sum(
            receipt_id not in accepted
            or accepted[receipt_id].related != original_id
            or not self._valid_receipt(accepted[receipt_id])
            for original_id, receipt_id in self.receipts.items()
        )

    def _receive(self, capsule, device, assembled):
        capsule = replace(capsule, payload=assembled)
        if capsule.kind == "receipt" and not self._valid_receipt(capsule):
            self.events.append(("receipt_rejected", capsule.id, device))
            return
        self.device_inbox[device][capsule.id] = assembled
        user_inbox = self.inbox[capsule.recipient]
        if capsule.id in user_inbox:
            self.duplicates += 1
            return
        user_inbox[capsule.id] = capsule
        self.events.append(("endpoint_received", capsule.id, device))
        if capsule.kind == "receipt":
            self.receipts[capsule.related] = capsule.id
            self.events.append(("receipt_received", capsule.related, capsule.id))
        elif capsule.kind == "reply":
            self.replies.setdefault(capsule.related, []).append(capsule.id)
            self.events.append(("reply_received", capsule.related, capsule.id))
        else:
            self.latencies.append(self.now - capsule.created)
            self._enqueue(capsule.recipient, capsule.sender, capsule.id.to_bytes(8, "big"),
                          "receipt", capsule.id, capsule.expires - self.now, capsule.hop_limit)

    def metrics(self):
        times = sorted(self.latencies)
        return {
            "delivery_percent": round(100 * len(times) / self.submitted, 4) if self.submitted else None,
            "delivery_ticks_median": median(times) if times else None,
            "delivery_ticks_p95": times[ceil(0.95 * len(times)) - 1] if times else None,
            "radio_hops": self.radio_hops,
            "transmitted_fragments": self.frames,
            "transmitted_bytes": self.bytes_sent,
            "feedback_fragments": self.feedback_frames,
            "feedback_bytes": self.feedback_bytes,
            "retries": self.retry_rounds,
            "duplicates": self.duplicates,
            "false_delivery_receipts": self.false_receipts,
        }

    def save(self):
        if self.checkpoint is None:
            return

        def encode(capsule):
            encoded = asdict(capsule)
            encoded["payload"] = capsule.payload.hex()
            return encoded

        state = {
            "now": self.now, "next_id": self.next_id,
            "queue_limit": self.queue_limit, "retries": self.retries,
            "relay_queue_limit": self.relay_queue_limit,
            "pending": [
                {"capsule": encode(item.capsule), "complete": sorted(item.complete),
                 "legs": {device: [
                     {"route": leg.route, "path": leg.path, "confirmations": leg.confirmations,
                      "hops": [self._encode_hop(hop) for hop in leg.hops]}
                     for leg in legs
                 ] for device, legs in item.legs.items()}}
                for item in self.pending.values()
            ],
            "inbox": {user: [encode(c) for c in inbox.values()] for user, inbox in self.inbox.items()},
            "device_inbox": {
                device: {key: data.hex() for key, data in inbox.items()}
                for device, inbox in self.device_inbox.items()
            },
            "receipts": self.receipts, "replies": self.replies,
            "allowed": sorted(self.allowed), "offline": sorted(self.offline),
            "blocked_links": sorted(sorted(link) for link in self.blocked_links),
            "counters": {key: getattr(self, key) for key in (
                "radio_hops", "frames", "bytes_sent", "retry_rounds", "duplicates",
                "submitted", "latencies", "feedback_frames", "feedback_bytes"
            )},
        }
        temp = self.checkpoint.with_suffix(self.checkpoint.suffix + ".tmp")
        temp.write_text(json.dumps(state), encoding="utf-8")
        temp.replace(self.checkpoint)

    @classmethod
    def resume(cls, checkpoint):
        state = Path(checkpoint).read_text(encoding="utf-8")
        state = json.loads(state)

        def decode(data):
            return Capsule(**{**data, "payload": bytes.fromhex(data["payload"])})

        sim = cls(checkpoint=checkpoint, queue_limit=state["queue_limit"], retries=state["retries"],
                  relay_queue_limit=state["relay_queue_limit"])
        sim.now, sim.next_id = state["now"], state["next_id"]
        for row in state["pending"]:
            capsule = decode(row["capsule"])
            item = Delivery(capsule, complete=set(row["complete"]))
            sim.pending[capsule.id] = item
            for device, entries in row["legs"].items():
                item.legs[device] = []
                for entry in entries:
                    path = tuple(entry["path"])
                    leg = Leg(entry["route"], path, [cls._decode_hop(hop) for hop in entry["hops"]],
                              entry["confirmations"])
                    item.legs[device].append(leg)
                    for node, hop in zip(path[1:-1], leg.hops):
                        if hop.stored:
                            sim.relay_queues[node][capsule.id, path] = hop
        sim.inbox = {user: {row["id"]: decode(row) for row in rows} for user, rows in state["inbox"].items()}
        sim.device_inbox = {
            device: {int(key): bytes.fromhex(data) for key, data in inbox.items()}
            for device, inbox in state["device_inbox"].items()
        }
        sim.receipts = {int(key): value for key, value in state["receipts"].items()}
        sim.replies = {int(key): value for key, value in state["replies"].items()}
        sim.allowed, sim.offline = set(state["allowed"]), set(state["offline"])
        sim.blocked_links = {frozenset(link) for link in state["blocked_links"]}
        for key, value in state["counters"].items():
            setattr(sim, key, value)
        return sim
