# P-005 run 1, 19 December 2026

- **Protocol:** [P-005](../../../../docs/protocols/P-005_selective_relays_separate_layers.md) v1.0, registered in commit `240e248` (14:49 UTC).
- **Code:** commit `2895222` (14:50:45 UTC), frozen before this run; the `connect/` folder was clean.
- **Environment:** Linux, Python 3.13.18, 4 worker processes.
- **Run:** started 14:50:47 UTC and took 70 s. All 6,120 runs completed; none failed.

**These are results of a model, not coverage figures.** The business advantage G is an assumption, not a measurement. For scenarios F and F90, the businesses' own delivery is taken from P-004 scenario B (a separate channel); the two channels were not simulated together.

| File | SHA-256 |
|---|---|
| `runs.jsonl` | `df0ff91652d672acb61830753743e87e052dd57813a7cd66eee7c57defec84bb` |
| `summary.md` | `089699b70964bed805385a844dabaeab14954cb4b5bc05412eb6008a36eb0963` |
| `environment.json` | `81963acc5266cc3eb1f53e719dfc336a0cc6227672d309480177410ad833bba8` |

## Pre-registered verdicts (P-005 §4)
A scenario meets the design goal for a combination of density, SF, K and G only if it does no harm (at most 2 points below A in every cell, for delivery and receipts) and helps where needed (at least 5 points above A in every cell where A delivers below 80 %).

| Scenario | Combinations that meet the design goal (of 24) |
|---|---|
| D: forward everything, shared channel (as P-004) | 0 |
| E: selective, wait 30 s, shared channel | 7 |
| F: selective, wait 30 s, separate business channel | 7 |
| F90: selective, wait 90 s, separate business channel | 7 |

All seven passing combinations for E, F and F90 are at **SF7**: all four combinations of K and G in the village (D1), and three of four in the spread area (D2). The exception is D2, SF7, K = 3, G = 0. There, selective relaying did no harm, but in the cell with *n* = 4.0 and P1 it raised delivery only from 11 % to 15 %, which is below the 5-point bar.

**No combination at SF9 or SF12 met the design goal.**
- At SF9, E, F and F90 failed "do no harm" in every combination. The harm was to receipts: up to 12 points below A (D2, K = 6, G = 10 dB, *n* = 3.5, P1: 64 % → 52 %). At the same time they raised delivery a lot in the spread area, for example from 20 % to 74–78 % (D2, K = 6, G = 10 dB, *n* = 4.0, P1).
- At SF12, the channel is already saturated without relays (A delivers 26–43 %). Selective relaying could not help and lowered receipts by up to 10 points.

## What lies behind the verdict (descriptive)
1. **Selective relaying removed most of the receipt loss from P-004.** In the village at SF7 with six businesses and G = 10 dB, receipts in D fell to 29–40 % where A had 99–100 %. With E they stayed at 100 %.
2. **The gain in delivery was kept.** In the spread area at SF7 with *n* = 4.0, P1, six businesses and G = 10 dB, delivery rose from 11 % (A) to 80 % (D, E and F alike), and receipts rose from 11 % to 64–66 %.
3. **A separate business channel protected the businesses' own traffic.** On the shared channel, their own delivery was often far lower (for example 52 % in E against 57 % in F in the cell above, and 70 % against 98 % at D1, SF9, K = 3, G = 0, *n* = 2.7, P1). Because F takes this figure from P-004 B, it shows what a separate channel allows, not a joint simulation.
4. **Waiting longer (F90) changed little** compared with F: 277 of 288 cell means for delivery and receipts differed by at most 3 points, and none by more than 5.
5. **D1 and D2 gave identical results in many cells with *n* = 2.7** (851 of 1,020 matched runs). This follows from the model: D2 is D1 scaled by 3 with the same random draws, so every path loss shifts by the same amount. When every link is still above sensitivity, the capture decisions, which depend only on differences in received power, are unchanged.

## What this means for the design (proposals to test, not results)
- Relays plus selective forwarding are viable **with a fast setting (SF7)**. With slower settings, the extra airtime costs receipts.
- Two candidate fixes for SF9 and SF12: adaptive SF (households near a relay use SF7), and forwarding on a separate relay channel so that relayed traffic does not compete with direct traffic.
- The help point's capacity and batched receipts remain the bottleneck from P-002. They need their own protocol.

## Limits
The limits of P-002 §10, P-004 §7 and P-005 §7 apply here too:
- G is assumed, not measured.
- Placement is random.
- All business nodes are assumed powered and willing to take part.
- There is one help point.
- In F and F90 the two channels were not simulated together.
- The protocol, the code and the analysis were written by the same party.

## Reproduce
```
git checkout 2895222
python connect/sim/run_p005.py OUTPUT_DIR --workers 4
```
