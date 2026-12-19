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

## Business relay stations (protocol P-004)
`relay_sim.py` extends the P-002 model without changing it. It adds K business nodes that may have an extra link gain G, with four matched scenarios from hypothesis R4:
- **A:** citizens only.
- **B:** businesses only.
- **C:** both, but isolated from each other.
- **D:** businesses forward citizen capsules and receipts once.

`test_relay_sim.py` holds the checks in P-004 §5. One of them checks that scenario A reproduces the published P-002 runs. `run_p004.py` runs the 4,680-run grid.

The protocol leaves some choices open. The code makes these:
- Business nodes are placed after the households, with the same random generator. Household placement and shadowing between households are therefore identical across scenarios for a given seed.
- In scenario B the households are placed but stay silent.
- Unreachable households are counted over households only. In D, business nodes may be on the path; in A–C they may not.

## Selective relays and separate layer channels (protocol P-005)
`selective_sim.py` extends the P-004 model without changing it. Its scenarios are:
- **E:** a relay waits T_w = 30 s and forwards a status only if it has not overheard a receipt for that household. It forwards a receipt only for a household whose status it forwarded.
- **F:** as E, but the business layer's own traffic runs on a separate channel.
- **F90:** as F, with T_w = 90 s.

`test_selective_sim.py` holds the P-005 §5 checks. `run_p005.py` runs the 6,120-run grid. In F, the business traffic is switched off on the citizen channel by setting the P-004 module constant `BIZ_MESSAGES` to 0 for that run. The constant is restored afterwards, and a test checks that it is.
