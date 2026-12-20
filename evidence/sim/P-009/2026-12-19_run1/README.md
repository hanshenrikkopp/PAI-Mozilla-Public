# P-009 run 1, 19 December 2026

- **Protocol:** [P-009](../../../../docs/protocols/P-009_adaptive_spreading_factor.md) v1.0, registered in commit `a4e84f5`.
- **Code:** commit `720749a`, frozen before this run; the `connect/` folder was clean.
- **Environment:** Linux, Python 3.13.18, standard library only; 4 worker processes.
- **Run:** all 600 runs completed in 3 s.

**These are results of a model, not range figures for real radios.** Each household knows its exact link, different SFs are treated as fully orthogonal, and the help point is assumed to receive all SFs at once (P-009 §7).

| File | SHA-256 |
|---|---|
| `runs.jsonl` | `df9d45c224a7526bfde40e8cb7fe6adf8f2f7fdda0273bdb033a210bb6c50cb6` |
| `summary.md` | `1eb8990e5e2bbe9c813d76afa637c99260414a1714a962dc5b60cce9f8100053` |
| `environment.json` | `cee447ffd9eca1c8f7693cf3f09181b2ceb1abbae94a86f1650629c427d70bed` |

## Pre-registered verdicts (P-009 §4)
- **ASF3** (margin 3 dB) matches the best fixed SF in 11 of 12 cells and beats it in 3.
- **ASF6** (margin 6 dB) matches in 10 of 12 cells and beats it in 2.
- **Rule 3:** adaptive SF does **not** remove the need to choose an SF in advance, because no margin matched in all 12 cells.

**Where adaptive SF helps most.** In the spread area (D2) with the steepest path loss (n = 4.0):
- at P2, ASF3 raised delivery by 15.9 points and receipts by 13.9 points over the best fixed SF;
- at P1, it raised delivery by 7.4 points and receipts by 16.4 points.

**Where it failed.** In D2, n = 3.5, P1:
- ASF3 raised delivery from 79.3 % to 94.6 %, but it lowered receipts from 64.5 % to 53.2 %;
- ASF6 did the same but more strongly: receipts fell to 34.6 %.

In D1, n = 4.0, P1, ASF6 lowered receipts by 11.1 points.

## Reading the results (interpretation, not pre-registered)
**The failure is at the help point, not on the channel.** In every cell where adaptive SF failed, the help point reached its full 1 % duty cycle at P1. It must send each receipt at the household's own SF, so receipts to distant households (SF10–12) use up its hourly budget. Transmissions still waiting at the end rose from 33 (SF9) to 108 (ASF3) and 138 (ASF6). A larger margin puts more households on high SFs, which makes this worse.

So adaptive SF moves the bottleneck from the channel to the help point's receipts. This repeats, more sharply, the P-002 finding that receipts and the help point's duty cycle are the limit.

The next candidates follow from this:
1. Fewer, collective receipts, for example one signed receipt listing many households.
2. More help-point airtime, for example from a second help point or a channel with a higher duty cycle.

Both should be tested in a protocol registered in advance. None of this has been tested on real radios.

## Correction notes, 19 December 2026 (after the run; data and verdicts unchanged)
The text above is kept as first published. These notes correct or qualify it.
- **Verdicts re-computed.** ASF3 11 of 12 matched and 3 beaten, ASF6 10 and 2, verdict "no": all confirmed from `runs.jsonl` with independent code.
- **Delivered is not the same as confirmed.** Delivery counts households whose status reached the help point within 10 minutes; the receipt ratio counts households that received a receipt within the 60-minute simulation. Both are shares of all households. In every run of P-009 and P-010, every delivery happened within 10 minutes (`delivery_60min` equals `delivery_10min`), so the different windows did not change any result. The receipt ratio was never above delivery.
- **Hashes.** `runs.jsonl` contains the wall-clock time of each run (`run_time_s`), so a re-run is not byte-identical. `summary.md` is byte-identical on re-run (checked with Python 3.11, 3.12 and 3.13 on Linux), and every other field of every run is equal. `tools/reproduce_connect.py` now re-runs a sample of this protocol.
- **Prior art.** The finding that the gateway's duty cycle limits acknowledgements, and so the delivery of confirmed messages, is known from LoRaWAN simulation ([Van den Abeele et al. 2017](https://doi.org/10.1109/JIOT.2017.2768498), arXiv:1705.05899). That study also found that choosing each device's lowest workable spreading factor works best, and that more gateways help but do not remove the limit. Unlike this model, it counts transmissions on other spreading factors as interference. See [RELATED_WORK.md](../../../../docs/RELATED_WORK.md).
- **Independence.** These checks were made by an AI assistant in the same kind of environment as the original run. They are internal, not independent validation.
