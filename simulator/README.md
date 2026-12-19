# PAI Connect Simulator (versions 0.1–0.3)

A local, deterministic Python model of how small, opaque, synthetic messages ("capsules") could travel between devices when ordinary internet and mobile networks are partly or fully unavailable. All networks, devices and relays are simulated. There is no real networking, radio, cryptography or physical range in this code.

The three versions are published as they were developed, so that the test history behind the figure "55/55 reproduced simulator tests" can be checked:

| Version | Tests | What it adds |
|---|---|---|
| [v0.1](v0.1/) | 13 | Basic model: routes, fragments, end receipt, delivery receipt and explicit reply as separate events; checkpoint and restart |
| [v0.2](v0.2/) | 18 | Store-and-forward relays, relay restart, route switching, selective retransmission based on received bitmaps |
| [v0.3](v0.3/) | 24 | Link model with per-step byte budgets, hybrid graphs (Wi-Fi, mesh, radio), and a participation experiment (96 runs) |
| **Total** | **55** | |

## Reproduce

Requires Python 3.10 or newer, standard library only. From the repository root:

```sh
python tools/reproduce_simulator.py
```

This runs each version's test suite in a temporary copy and checks that the produced results are identical to the recorded files in [../evidence/simulator/](../evidence/simulator/). The same check runs in CI on Linux, macOS and Windows.

To run a single version directly (note: this overwrites `test_results.json` in that folder):

```sh
cd simulator/v0.3
python -B test_simulator.py
```

## Example (v0.2)

```python
from simulator import Simulator

sim = Simulator()
sim.allowed = {"pai_relay"}
sim.offline.add("relay-b")
key = sim.send("pai-a", "pai-b", bytes([42]) * 192)
sim.step()  # The first relay stores the capsule.
sim.offline.update({"windows", "iphone", "ipad"})
sim.restart_relay("relay-a")
sim.offline.remove("relay-b")
sim.step()  # End delivery while the sender's devices are still offline.
print(key in sim.inbox["pai-b"], key in sim.receipts)  # True False
```

The example shows a key design rule: a message can arrive while the sender is offline, and "delivered" is not reported to the sender until a delivery receipt actually comes back.

## Model details

- **Separate states.** Forwarding to a relay, end delivery, transport acknowledgement, delivery receipt and explicit reply are separate events. A relay storing a capsule never counts as delivery.
- **Measurements.** Delivery percentage and median/p95 latency refer to the first valid end delivery per logical message ID. Time is in simulated steps; one step can include several fragments and hops. Fragments, radio hops and bytes are counted per simulated transmission per hop, including return traffic. Each frame carries 40 illustrative overhead bytes.
- **Restart.** `Simulator(checkpoint=path)` saves state atomically after each step and `Simulator.resume(path)` restores queues, fragments and retries. Fault filters and the event log are volatile.
- **v0.3 links.** `Link(a, b, profile, medium, mtu, budget)` defines technology, payload per fragment and a shared byte budget per step for both directions. `allowed` lists permitted profiles, `offline` disconnected nodes and `blocked_links` disconnected links. Relays choose an alternative onward link from local storage within the remaining hop limit, and wait after unsuccessful rounds. Capsule expiry is independent of the waiting time.
- **v0.3 participation experiment.** 96 runs cover 1, 5, 10 and 25 % participation among 200 synthetic households, with and without eight relays, at two building densities (20 × 10 grid, neighbour spacing 1.0 or 1.65, dimensionless). Each of the 16 configurations uses seeds 42–47 and the same six endpoint pairs, drawn from three distance bands. Household links form at distance ≤ 2.25, relay access at ≤ 3.9 and relay-to-relay radio bridges at ≤ 8.3. Wi-Fi uses MTU 160 and 576 bytes per step; radio bridges MTU 64 and 480 bytes per step. One sender link is down in steps 1–3 and one relay in steps 1–5. Each run sends one 192-byte capsule, a delivery receipt and a separate reply, with a hop limit of 12. A separate check computes whether any path exists within the hop limit.

## Limits

Results apply only to these graphs and assumptions. Physical range, transmission time, energy use and cryptography are not modelled or validated. The tests check that the model behaves as specified. They are internal and have not been independently reviewed. The recorded results were produced in the developer's environment during development (12 December 2026) and reproduced on Linux on 19 December 2026.
