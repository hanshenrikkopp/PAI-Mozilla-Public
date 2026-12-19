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
class Delivery:
    capsule: Capsule
    # Retain exact byte offsets so a new adapter can use another fragment size.
    parts: dict[str, dict[int, int]] = field(default_factory=dict)
    rounds: dict[str, int] = field(default_factory=dict)
    complete: set[str] = field(default_factory=set)


class Simulator:
    def __init__(self, *, queue_limit=128, retries=4, checkpoint=None):
        self.queue_limit = queue_limit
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

    def _route(self, capsule, target):
        for route in ROUTES:
            if route.name not in self.allowed or len(route.backbone) + 1 > capsule.hop_limit:
                continue
            backbone = route.backbone
            if capsule.sender == "pai-b":
                backbone = backbone[::-1]
            for source in self._devices(capsule.sender):
                path = (source, *backbone, target)
                if self.offline.isdisjoint(path) and all(
                    frozenset(link) not in self.blocked_links for link in pairwise(path)
                ):
                    return route, path
        return None

    def step(self):
        """Advance one simulated tick and attempt one round per queued destination."""
        self.now += 1
        for item in list(self.pending.values()):
            capsule = item.capsule
            if self.now >= capsule.expires:
                self.events.append(("expired", capsule.id))
                del self.pending[capsule.id]
                continue
            targets = self._devices(capsule.recipient)
            for device in targets:
                if device in item.complete or item.rounds.get(device, 0) > self.retries:
                    continue
                route = self._route(capsule, device)
                if route:
                    self._transfer(item, device, *route)
            reached_limit = all(
                device in item.complete or item.rounds.get(device, 0) > self.retries
                for device in targets
            )
            if reached_limit:
                if len(item.complete) != len(targets):
                    self.events.append(("retry_limit", capsule.id))
                del self.pending[capsule.id]
        self.save()

    def _transfer(self, item, device, route, path):
        capsule = item.capsule
        parts = item.parts.setdefault(device, {})
        rounds = item.rounds.get(device, 0)
        if rounds:
            self.retry_rounds += 1
        item.rounds[device] = rounds + 1
        arrived = []
        missing = (offset for offset in range(len(capsule.payload)) if offset not in parts)
        for _, offsets in groupby(enumerate(missing), lambda pair: pair[1] - pair[0]):
            run = [offset for _, offset in offsets]
            for start in range(run[0], run[-1] + 1, route.capacity):
                end = min(start + route.capacity, run[-1] + 1)
                frames = (capsule.payload[start:end],)
                for hop, (_, next_node) in enumerate(pairwise(path)):
                    forwarded = []
                    for data in frames:
                        self.frames += 1
                        self.bytes_sent += len(data) + FRAME_OVERHEAD
                        self.radio_hops += int(route.radio or hop in (0, len(path) - 2))
                        forwarded.extend(self.fault(route.name, capsule, device, hop, start, data))
                    frames = forwarded
                    if not frames:
                        break
                    if next_node != device:
                        self.events.append(("forwarded", capsule.id, route.name, next_node))
                arrived.extend((start, data, end - start) for data in frames)
        if self.reorder:
            arrived.reverse()
        conflict = False
        for start, data, expected_length in arrived:
            if len(data) != expected_length:
                conflict = True
                continue
            overlap = [index in parts for index in range(start, start + len(data))]
            if any(overlap):
                self.duplicates += 1
            for index, value in enumerate(data, start):
                if parts.setdefault(index, value) != value:
                    conflict = True
        if conflict:
            self.events.append(("conflict", capsule.id, device))
            parts.clear()
        if len(parts) != len(capsule.payload):
            return
        assembled = bytes(parts[index] for index in range(len(capsule.payload)))
        # Simulator oracle only. A real receiver has no copy of the sender's capsule.
        if assembled != capsule.payload:
            self.events.append(("invalid", capsule.id, device))
            parts.clear()
            return
        parts.clear()
        item.complete.add(device)
        self._receive(capsule, device, assembled)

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
            "pending": [
                {"capsule": encode(item.capsule), "parts": item.parts,
                 "rounds": item.rounds, "complete": sorted(item.complete)}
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
                "submitted", "latencies"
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

        sim = cls(checkpoint=checkpoint, queue_limit=state["queue_limit"], retries=state["retries"])
        sim.now, sim.next_id = state["now"], state["next_id"]
        for row in state["pending"]:
            capsule = decode(row["capsule"])
            parts = {device: {int(k): v for k, v in data.items()} for device, data in row["parts"].items()}
            sim.pending[capsule.id] = Delivery(capsule, parts, row["rounds"], set(row["complete"]))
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
