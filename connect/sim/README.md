# PAI Connect radio-channel simulation (step S2, protocol P-002)

This code implements the pre-registered protocol [P-002](../../docs/protocols/P-002_simulated_radio_channel.md), version 1.0 with amendment 1. It needs only the Python standard library and gives the same result every time for a given seed. **It is a model. Its results are not range figures for real radios.**

| File | Purpose |
|---|---|
| `lora_sim.py` | Discrete-event simulation: placement, path loss with shadowing, airtime, duty cycle, capture and half duplex, and the four forwarding strategies |
| `test_lora_sim.py` | The six checks P-002 §7 requires before the grid is run, plus two sanity tests |
| `run_p002.py` | Runs the 1,440 primary and 240 sensitivity runs and writes `runs.jsonl`, `summary.md` and `environment.json` |

```
python -m unittest discover -s connect/sim -v
python connect/sim/run_p002.py evidence/sim/P-002/<run folder> --workers 4
```

## Choices made in the code where the protocol was not specific
These choices were made before the grid was run and are recorded here so a reader can judge them.

- **Duty cycle:** a transmission may start at time *t* only if the airtime of the node's transmissions that started in (*t* − 1 h, *t*], plus its own, fits the budget. Otherwise it waits.
- **"Delayed by the duty-cycle limit"** counts transmissions that had to wait for the duty cycle, not for the node's own ongoing transmission. Transmissions still waiting when the simulation ends are counted as delayed and are also reported separately (`pending_at_end`).
- **No capture** (sensitivity run b): any overlapping packet that is itself above the receiver's sensitivity destroys the packet.
- **Lost packets** are counted per receiver: `collision_losses` (overlap) and `half_duplex_losses` (the receiver was transmitting). The protocol's outcome "packets lost to collisions" is `collision_losses`.
- **Flooding** de-duplicates on the original transmission, so a retry is a new transmission that is flooded again. The help point does not rebroadcast, and a household does not rebroadcast its own status.
- **Shadowing** is drawn once per pair of nodes. The same random generator, seeded with the run's seed, is used first for placement and shadowing, then for send times, and during the run for retry jitter and flooding delays.

## Development note
During development, one smoke run of eight configurations (seed 1, D1, n = 3.5, P1, SF7 and SF12, all four strategies) was looked at to find defects, before this code was frozen. The research log records this. No protocol parameter was changed because of it. The smoke run found one defect: transmissions still held by the duty cycle at the end were not counted. That defect is fixed.
