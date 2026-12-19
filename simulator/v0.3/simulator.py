"""Local, deterministic transport model for opaque synthetic capsules."""

from collections import deque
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


ROUTES = (
    Route("wifi_mesh", ("router-a", "mesh", "router-b"), 1024),
    Route("pai_relay", ("relay-a", "relay-b"), 160),
    Route("alternative_radio", ("alt-radio",), 64),
    Route("internet", ("wan",), 1024),
    Route("mobile", ("cell",), 160),
)


@dataclass(frozen=True)
class Link:
    a: str
    b: str
    profile: str
    medium: str
    mtu: int
    budget: int = 262144

    def __post_init__(self):
        minimum = 2 * FRAME_OVERHEAD + 3 + (FRAME_OVERHEAD if self.mtu == 1 else 0)
        if self.a == self.b or not 1 <= self.mtu <= 1024 or self.budget < minimum:
            raise ValueError("Invalid link endpoints, MTU or per-tick wire budget")

    @property
    def key(self):
        return frozenset((self.a, self.b))

    @property
    def radio(self):
        return self.medium != "wired"


def default_links():
    for route in ROUTES:
        backbone = route.backbone
        media = {
            "wifi_mesh": ("wifi", "mesh", "mesh", "wifi"),
            "pai_relay": ("wifi", "radio", "wifi"),
            "alternative_radio": ("radio", "radio"),
            "internet": ("wifi", "wifi"),
            "mobile": ("mobile", "mobile"),
        }[route.name]
        for left in (device for device in AUTHORIZED if DEVICES[device][0] == "pai-a"):
            yield Link(left, backbone[0], route.name, media[0], route.capacity)
        for a, b, medium in zip(backbone, backbone[1:], media[1:]):
            yield Link(a, b, route.name, medium, route.capacity)
        for right in (device for device in AUTHORIZED if DEVICES[device][0] == "pai-b"):
            yield Link(backbone[-1], right, route.name, media[-1], route.capacity)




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
    sent: set[int] = field(default_factory=set)
    stalls: int = 0
    retry_at: int = 0
    reset_pending: bool = False


@dataclass
class Leg:
    path: tuple[str, ...]
    hops: list[Hop]
    anchor: tuple[str, ...] | None = None
    prefix: tuple[str, ...] = ()
    confirmation_hop: int | None = None
    confirmation_stalls: int = 0
    confirmation_retry_at: int = 0


@dataclass
class Delivery:
    capsule: Capsule
    holders: tuple[str, ...]
    legs: dict[str, list[Leg]] = field(default_factory=dict)
    complete: set[str] = field(default_factory=set)


class Simulator:
    def __init__(self, *, queue_limit=128, relay_queue_limit=256, retries=4,
                 retry_wait=4, links=None, devices=None, checkpoint=None):
        self.queue_limit = queue_limit
        self.relay_queue_limit = relay_queue_limit
        if min(queue_limit, relay_queue_limit, retry_wait) < 1 or retries < 0:
            raise ValueError("Queue and waiting limits must be positive, retries nonnegative")
        self.devices = AUTHORIZED if devices is None else frozenset(devices)
        if not self.devices <= AUTHORIZED:
            raise ValueError("Unknown or unauthorized endpoint")
        self.custom_graph = links is not None
        self.links = {}
        self.adjacency = {}
        for link in default_links() if links is None else links:
            if link.key in self.links:
                raise ValueError("Only one link per endpoint pair is supported")
            self.links[link.key] = link
            self.adjacency.setdefault(link.a, []).append(link.b)
            self.adjacency.setdefault(link.b, []).append(link.a)
        self.relay_queues = {node: {} for node in self.adjacency if node not in DEVICES}
        self.retry_wait = retry_wait
        self.remaining = {}
        self.link_usage = {}
        self.trace_links = False
        self.queue_rejections = 0
        self.expiries = 0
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
        self.allowed = {link.profile for link in self.links.values()}
        if not self.custom_graph:
            self.allowed.difference_update({"internet", "mobile"})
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

    def send(self, sender, recipient, payload, *, ttl=30, hop_limit=8, source=None, copies=()):
        """Copies are explicitly provisioned with the same local bytes at submission."""
        authorized = self._devices(sender)
        source = source or next((node for node in authorized if node not in self.offline),
                                authorized[0] if authorized else None)
        holders = tuple(dict.fromkeys((source, *copies)))
        if any(node not in authorized for node in holders):
            raise ValueError("Each capsule holder must be an authorized source device")
        item = self._enqueue(sender, recipient, payload, "message", None, ttl, hop_limit, holders)
        self.submitted += 1
        self.save()
        return item

    def reply(self, sender, original_id, payload, *, ttl=30, hop_limit=8, source=None):
        original = self.inbox[sender][original_id]
        if original.kind != "message":
            raise ValueError("A reply requires a received message")
        holders = [node for node in self._devices(sender) if original_id in self.device_inbox[node]]
        source = source or next((node for node in holders if node not in self.offline), holders[0])
        if source not in holders:
            raise ValueError("The reply source has not received the original capsule")
        item = self._enqueue(sender, original.sender, payload, "reply", original_id, ttl, hop_limit, (source,))
        self.save()
        return item

    def _enqueue(self, sender, recipient, payload, kind, related, ttl, hop_limit, holders):
        if sender == recipient or sender not in self.inbox or recipient not in self.inbox:
            raise ValueError("Expected two distinct PAI IDs")
        if not isinstance(payload, bytes) or not 1 <= len(payload) <= MAX_BYTES:
            raise ValueError("Expected an opaque bytes object of size 1–2648")
        if ttl <= 0 or hop_limit <= 0:
            raise ValueError("TTL and hop limit must be positive")
        # Independent bounded queues prevent user traffic from consuming receipt capacity.
        if sum((item.capsule.kind == "receipt") == (kind == "receipt")
               for item in self.pending.values()) >= self.queue_limit:
            self.queue_rejections += 1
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
                self.queue_rejections += 1
                raise OverflowError("Receipt queue has no available reservation")
        capsule = Capsule(self.next_id, sender, recipient, payload, kind, related,
                          self.now, self.now + ttl, hop_limit)
        self.next_id += 1
        self.pending[capsule.id] = Delivery(capsule, holders)
        self.events.append(("queued", capsule.id))
        return capsule.id

    def _devices(self, owner):
        return [device for device in DEVICES if device in self.devices and DEVICES[device][0] == owner]

    def _link(self, source, target, *, live=True):
        key = frozenset((source, target))
        link = self.links.get(key)
        return (link is not None and link.profile in self.allowed and
                (not live or (source not in self.offline and target not in self.offline
                              and key not in self.blocked_links)))

    def _path(self, start, target, forbidden, remaining, live):
        seen = set(forbidden) | {start}
        queue = deque([(start,)])
        while queue:
            path = queue.popleft()
            node = path[-1]
            if node == target:
                return path
            if len(path) > remaining:
                continue
            for neighbor in self.adjacency.get(node, ()):
                if (neighbor not in seen and (neighbor not in DEVICES or neighbor == target)
                        and self._link(node, neighbor, live=live)):
                    seen.add(neighbor)
                    queue.append((*path, neighbor))
        return None

    def _candidates(self, source, target, prefix, hop_limit, used_first):
        remaining = hop_limit - len(prefix)
        if remaining < 1:
            return []
        forbidden = set(prefix) | {source}
        complete, partial = [], []
        for neighbor in self.adjacency.get(source, ()):
            if (neighbor in forbidden or neighbor in used_first
                    or (neighbor in DEVICES and neighbor != target)
                    or not self._link(source, neighbor)):
                continue
            rest = self._path(neighbor, target, forbidden, remaining - 1, True)
            if rest is not None:
                complete.append((source, *rest))
            else:
                rest = self._path(neighbor, target, forbidden, remaining - 1, False)
                if rest is not None:
                    partial.append((source, *rest))
        return complete + partial

    def step(self):
        """Advance one tick, sharing each link budget between both directions."""
        self.now += 1
        self.remaining = {key: link.budget for key, link in self.links.items()}
        for item in list(self.pending.values()):
            capsule = item.capsule
            if self.now >= capsule.expires:
                self.expiries += 1
                self.events.append(("expired", capsule.id))
                self._discard(item)
        for item in list(self.pending.values()):
            targets = self._devices(item.capsule.recipient)
            for device in targets:
                if device not in item.complete:
                    self._advance(item, device)
            if set(targets) == item.complete:
                self._discard(item)
        self.link_usage = {key: link.budget - self.remaining[key] for key, link in self.links.items()}
        self.save()

    def _discard(self, item):
        for legs in item.legs.values():
            for leg in legs:
                for node in leg.path[1:-1]:
                    self.relay_queues[node].pop((item.capsule.id, leg.path), None)
        del self.pending[item.capsule.id]

    def _advance(self, item, device):
        capsule = item.capsule
        legs = item.legs.setdefault(device, [])
        for leg in legs:
            if self._forward(capsule, device, leg):
                item.complete.add(device)
                return

        # A bounded number of independent fallback paths per target prevents
        # disconnected graphs from creating unbounded copies before expiry.
        if len(legs) >= 1 + max(4, self.retries):
            return
        origins = []
        for leg in legs:
            for index in reversed(range(1, len(leg.path) - 1)):
                node = leg.path[index]
                hop = leg.hops[index - 1]
                following = leg.hops[index]
                if (hop.ready and not hop.released
                        and (following.stalls or following.retry_at > self.now
                             or not self._link(node, leg.path[index + 1]))):
                    origins.append((node, leg.path, (*leg.prefix, *leg.path[:index]),
                                    {leg.path[index + 1]}))
        origins.extend((source, None, (), set()) for source in item.holders)
        for source, anchor, prefix, used in origins:
            used.update(leg.path[1] for leg in legs if leg.path[0] == source and leg.anchor == anchor)
            choices = self._candidates(source, device, prefix, capsule.hop_limit, used)
            if not choices:
                continue
            path = choices[0]
            if any(leg.path == path for leg in legs):
                continue
            profile = self.links[frozenset(path[:2])].profile
            if legs:
                self.events.append(("route_switched", capsule.id, device, profile))
                if anchor:
                    self.events.append(("relay_rerouted", capsule.id, source, path[1]))
                self.retry_rounds += 1
            leg = Leg(path, [Hop() for _ in path[1:]], anchor, prefix)
            legs.append(leg)
            if self._forward(capsule, device, leg):
                item.complete.add(device)
            break

    def _forward(self, capsule, device, leg):
        size = len(capsule.payload)
        for index, (source, target) in enumerate(pairwise(leg.path)):
            hop = leg.hops[index]
            if hop.acknowledged or self.now < hop.retry_at or not self._link(source, target):
                continue
            anchor_key = (capsule.id, leg.anchor)
            previous = leg.hops[index - 1] if index else None
            if index == 0 and leg.anchor is not None:
                previous = self.relay_queues[source].get(anchor_key)
                if previous is None:
                    continue
            if previous is not None and (not previous.ready or previous.released):
                continue
            relay = None if target == device else self.relay_queues[target]
            key = (capsule.id, leg.path)
            link = self.links[frozenset((source, target))]
            if self.remaining[link.key] < 2 * FRAME_OVERHEAD + 3:
                continue
            if relay is not None and not hop.released and not hop.stored:
                if len(relay) >= self.relay_queue_limit:
                    self.queue_rejections += 1
                    self.events.append(("relay_full", capsule.id, target))
                    continue
            payload = (bytes(previous.parts[offset] for offset in range(size))
                       if previous is not None else capsule.payload)
            self._transfer(capsule, device, link, leg, index, payload)
            if relay is not None and not hop.released and (hop.parts or hop.ready):
                relay[key] = hop
                hop.stored = True
            if hop.acknowledged and previous is not None:
                previous.parts.clear()
                previous.released = True
                previous.stored = False
                self.relay_queues[source].pop(key if index else anchor_key, None)
        return self._completion_feedback(capsule, device, leg)

    def _transmit(self, link, capsule, device, hop, offset, data, *, feedback=False):
        wire_bytes = len(data) + FRAME_OVERHEAD
        if wire_bytes > self.remaining[link.key]:
            raise RuntimeError("Link wire budget exceeded")
        self.remaining[link.key] -= wire_bytes
        self.frames += 1
        self.bytes_sent += wire_bytes
        self.radio_hops += int(link.radio)
        if feedback:
            self.feedback_frames += 1
            self.feedback_bytes += wire_bytes
            return self.feedback_fault(link.profile, capsule, device, hop, offset, data)
        if self.trace_links:
            self.events.append(("link_tx", capsule.id, link.medium, len(data)))
        return self.fault(link.profile, capsule, device, hop, offset, data)

    @staticmethod
    def _feedback_cost(length, mtu):
        return length + FRAME_OVERHEAD * ceil(length / mtu)

    def _batch(self, link, missing):
        # Leave space for feedback about this batch on the same shared link.
        left = self.remaining[link.key]
        count = 0
        for _, offsets in groupby(enumerate(missing), lambda pair: pair[1] - pair[0]):
            run = [offset for _, offset in offsets]
            start, end = run[0], run[-1] + 1
            while start < end:
                length = min(link.mtu, end - start, max(0, left - FRAME_OVERHEAD))
                while length and (FRAME_OVERHEAD + length
                                  + self._feedback_cost(1 + ceil((count + length) / 8), link.mtu) > left):
                    length -= 1
                if not length:
                    return
                yield start, start + length
                left -= FRAME_OVERHEAD + length
                count += length
                start += length

    def _transfer(self, capsule, device, link, leg, index, payload):
        hop = leg.hops[index]
        missing = (offset for offset in range(len(payload)) if offset not in hop.reported)
        spans = list(self._batch(link, missing))
        if not spans:
            return
        positions = [offset for start, end in spans for offset in range(start, end)]
        if not hop.sent.isdisjoint(positions):
            self.retry_rounds += 1
        hop.sent.update(positions)
        hop.attempts += 1
        arrived = []
        for start, end in spans:
            for frame in self._transmit(link, capsule, device, index, start, payload[start:end]):
                arrived.append((start, frame, end - start))
        if arrived:
            self._assemble(capsule, device, link, leg, index, arrived)
            bitmap = bytearray(1 + ceil(len(positions) / 8))
            bitmap[0] = 1 if hop.ready else 2 if hop.reset_pending else 0
            for bit, offset in enumerate(positions):
                if hop.ready or offset in hop.parts:
                    bitmap[1 + bit // 8] |= 1 << (bit % 8)
            received = self._feedback(link, capsule, device, index, bytes(bitmap))
            if received is not None:
                before = len(hop.reported)
                hop.acknowledged = received[0] == 1
                if received[0] == 2:
                    hop.reported.clear()
                hop.reset_pending = False
                hop.reported.update(offset for bit, offset in enumerate(positions)
                                    if received[1 + bit // 8] & (1 << (bit % 8)))
                if hop.acknowledged or len(hop.reported) > before:
                    hop.stalls = 0
                    return
        hop.stalls += 1
        if hop.stalls >= self.retries + 1:
            hop.retry_at = self.now + self.retry_wait
            hop.stalls = 0
            self.events.append(("retry_wait", capsule.id, leg.path[index + 1], hop.retry_at))

    def _feedback(self, link, capsule, device, index, payload, *, completion=False):
        received = []
        for offset in range(0, len(payload), link.mtu):
            frame = payload[offset:offset + link.mtu]
            wire_offset = -1 - offset if completion else offset
            copies = self._transmit(link, capsule, device, index, wire_offset, frame, feedback=True)
            received.append(next((copy for copy in copies if copy == frame), None))
        if any(frame is None for frame in received):
            return None
        return b"".join(received)

    def _completion_feedback(self, capsule, device, leg):
        if not leg.hops[-1].ready or self.now < leg.confirmation_retry_at:
            return False
        if leg.confirmation_hop is None:
            leg.confirmation_hop = len(leg.hops) - 1
        while leg.confirmation_hop >= 0:
            index = leg.confirmation_hop
            source, target = leg.path[index:index + 2]
            if not self._link(source, target):
                return False
            link = self.links[frozenset((source, target))]
            if self.remaining[link.key] < FRAME_OVERHEAD + 1:
                return False
            if self._feedback(link, capsule, device, index, b"C", completion=True) is None:
                leg.confirmation_stalls += 1
                if leg.confirmation_stalls >= self.retries + 1:
                    leg.confirmation_retry_at = self.now + self.retry_wait
                    leg.confirmation_stalls = 0
                return False
            leg.confirmation_stalls = 0
            leg.confirmation_hop -= 1
        return True


    def _assemble(self, capsule, device, link, leg, index, arrived):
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
            hop.reset_pending = True
            hop.parts.clear()
        if len(hop.parts) != len(capsule.payload):
            return
        assembled = bytes(hop.parts[offset] for offset in range(len(capsule.payload)))
        # Only the endpoint uses the synthetic reference oracle. Relays store
        # opaque bytes and cannot attest to final delivery or authenticity.
        if target == device:
            if assembled != capsule.payload:
                self.events.append(("invalid", capsule.id, device))
                hop.reset_pending = True
                hop.parts.clear()
                return
            self._receive(capsule, device, assembled)
            hop.parts.clear()
        else:
            self.events.append(("forwarded", capsule.id, link.profile, target))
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
        return {**vars(hop), "reported": sorted(hop.reported), "sent": sorted(hop.sent)}

    @staticmethod
    def _decode_hop(row):
        return Hop(**{**row, "parts": {int(key): value for key, value in row["parts"].items()},
                      "reported": set(row["reported"]), "sent": set(row["sent"])})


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
                          "receipt", capsule.id, capsule.expires - self.now, capsule.hop_limit, (device,))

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
            "receipts": len(self.receipts),
            "replies": sum(map(len, self.replies.values())),
            "queue_rejections": self.queue_rejections,
            "expiries": self.expiries,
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
            "relay_queue_limit": self.relay_queue_limit, "retry_wait": self.retry_wait,
            "links": [asdict(link) for link in self.links.values()] if self.custom_graph else None,
            "devices": sorted(self.devices),
            "pending": [
                {"capsule": encode(item.capsule), "complete": sorted(item.complete), "holders": item.holders,
                 "legs": {device: [
                     {"path": leg.path, "anchor": leg.anchor, "prefix": leg.prefix,
                      "confirmation_hop": leg.confirmation_hop,
                      "confirmation_stalls": leg.confirmation_stalls,
                      "confirmation_retry_at": leg.confirmation_retry_at,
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
                "submitted", "latencies", "feedback_frames", "feedback_bytes", "queue_rejections", "expiries"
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
                  relay_queue_limit=state["relay_queue_limit"], retry_wait=state["retry_wait"],
                  links=None if state["links"] is None else [Link(**row) for row in state["links"]],
                  devices=state["devices"])
        sim.now, sim.next_id = state["now"], state["next_id"]
        for row in state["pending"]:
            capsule = decode(row["capsule"])
            item = Delivery(capsule, tuple(row["holders"]), complete=set(row["complete"]))
            sim.pending[capsule.id] = item
            for device, entries in row["legs"].items():
                item.legs[device] = []
                for entry in entries:
                    path = tuple(entry["path"])
                    leg = Leg(path, [cls._decode_hop(hop) for hop in entry["hops"]],
                              tuple(entry["anchor"]) if entry["anchor"] else None,
                              tuple(entry["prefix"]), entry["confirmation_hop"],
                              entry["confirmation_stalls"], entry["confirmation_retry_at"])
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
