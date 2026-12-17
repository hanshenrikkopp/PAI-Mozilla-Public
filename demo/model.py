"""Synthetic scenario model. No real AI, network, identity or cryptography."""
from collections import deque
from dataclasses import dataclass

@dataclass(frozen=True)
class Notice:
    # 'issuer_fixture' and 'integrity_fixture' are stipulated test values,
    # never inputs obtained from an actual authority or verified signature.
    issuer_fixture: str
    integrity_fixture: bool
    expires_at: int
    text: str

def local_view(notice: Notice, now: int) -> dict:
    """Fail closed on deliberately invalid fixtures. No actual verification."""
    valid = (notice.issuer_fixture == "fictional-authority"
             and notice.integrity_fixture and now < notice.expires_at)
    if not valid:
        return {"fixture_status": "blocked", "guidance": None}
    return {"fixture_status": "synthetic-allowed",
            "guidance": "Training exercise: read the practice notice and choose whether to seek clarification.",
            "notice": notice.text}

DOMAINS = {"citizen-a": "citizen", "citizen-b": "citizen",
           "enterprise-relay": "enterprise", "enterprise-b": "enterprise"}

def delivery(source, destination, contacts, *,
             powered=None, authorized_cross=False,
             relay_opt_in=False, end_receipt=False, traffic="public-exercise"):
    """Graph reachability only. Does not transmit, authenticate or deliver.
    A synthetic endpoint receipt is a separate stipulated input, not a radio result.
    A route is never treated as proof of delivery.
    """
    live = set(DOMAINS) if powered is None else set(powered)
    if source not in DOMAINS or destination not in DOMAINS:
        return {"state": "blocked", "hops": None}
    if source not in live or destination not in live:
        return {"state": "no-path", "hops": None}
    queue = deque([(source, 0)])
    seen = {source}
    while queue:
        node, hops = queue.popleft()
        if node == destination:
            return {"state": "fixture-receipt" if end_receipt else "route-only-pending",
                    "hops": hops}
        for a,b in contacts:
            other = b if a == node else a if b == node else None
            if other not in DOMAINS or other not in live or other in seen:
                continue
            if DOMAINS[node] != DOMAINS[other]:
                if not (authorized_cross and relay_opt_in and traffic == "public-exercise"):
                    continue
            if "enterprise-relay" in (node, other) and not relay_opt_in:
                continue
            seen.add(other)
            queue.append((other, hops+1))
    return {"state": "no-path", "hops": None}

if __name__ == "__main__":
    print("SYNTHETIC EXERCISE ONLY — not an emergency tool or security verification")
    print(local_view(Notice("fictional-authority", True, 10, "Practice notice: fictional exercise only."), 1))
    contacts = [("citizen-a", "enterprise-relay"), ("enterprise-relay", "citizen-b")]
    for name, auth, opt in [("isolated",False,True),("authorized opt-in",True,True)]:
        print(name, delivery("citizen-a","citizen-b",contacts,authorized_cross=auth,relay_opt_in=opt))
