# P-010 run 1, 19 December 2026

- **Protocol:** [P-010](../../../../docs/protocols/P-010_collective_receipts_and_scale.md) v1.0, registered in commit `9ee8543`.
- **Code:** commit `911eea7`, frozen before this run. The `connect/` folder was clean.
- **Environment:** Linux, Python 3.13.18, standard library only, 4 worker processes.
- **Run:** started 20:58:25 UTC and took 333 s. All 1,440 runs completed.

**These are results of a model, not coverage figures.** All the assumptions of P-002 and P-009 apply. The collective receipt is a proposed format that has not been implemented in the capsule code. Power is P1 only.

| File | SHA-256 |
|---|---|
| `runs.jsonl` | `5db8ada8648b9c6b5cc036e511278ee0b7e8edfc0a8d28f08d6c241c82fca582` |
| `summary.md` | `a10e2ea6b80c699f6a1b8a770380c24de0d5d6382b258f87b4b96e69e3d155cd` |
| `environment.json` | `088709c246445fa6f85fee7fc84d257d203f9df590f186cd5b92f9097944a56a` |

## Pre-registered verdicts (P-010 §4)

**Rule 1: collective receipts.** Collective receipts help in 16 of 24 comparisons (12 cells × 2 base strategies).
- With fixed SF9, they helped in 10 of 12 cells. The largest gain was +48.2 points in receipts (95 % interval +46.7 to +49.7), in D1, n = 3.5, 300 households.
- With adaptive SF (ASF3), they helped in 6 of 12 cells. The largest gain was +46.4 points (+44.6 to +48.2), in D1, n = 3.5, 1,000 households.
- They lowered delivery by more than 2 points in no cell. Delivery rose by up to 5.1 points, because fewer receipts left more airtime.
- They did not help:
  - where receipts were already near 100 %;
  - in most cells of the spread area with the steepest path loss (D2, n = 4.0), where most households have no link at all. The exception is SF9 with 1,000 households, where receipts rose by 8.3 points;
  - in several adaptive-SF cells, as described under the interpretation below.

**Rule 2: largest N that holds** (mean delivery and receipts both at least 80 %).
| Density | n | SF9 | ASF3 | SF9-C | ASF3-C |
|---|---|---|---|---|---|
| D1 | 3.5 | none | 100 | 100 | **300** |
| D1 | 4.0 | none | none | 100 | 100 |
| D2 | 3.5 | none | none | none | none |
| D2 | 4.0 | none | none | none | none |

**No strategy holds at 1,000 households.** The best result at 1,000 was ASF3-C in D1, n = 3.5: 87.4 % delivery [86.9, 87.9] and 64.2 % receipts [62.5, 65.9].

## Reading the results (interpretation, not pre-registered)
- **Collective receipts are the largest single gain found so far.** With SF9 in the village at 300 households, receipts rose from 18.7 % to 66.9 %. With adaptive SF, they rose from 68.7 % to 98.5 %. The help point's duty-cycle use fell from 1.00 % to 0.36 %.
- **Adaptive SF splits each receipt list by SF.** Households are spread over six SFs, so each list fills slowly. The mean list held only 1.1–2.8 entries in the cells where ASF3-C did not help, and the help point was still at its 1 % limit. A receipt that serves several SFs at once, or a longer gathering window, are candidates for the next protocol.
- **At 1,000 households the channel itself fails at fixed SF9.** Delivery is about 30 %, so receipts cannot be the only cause. Adaptive SF raised delivery to 78–88 % because it spreads traffic across SFs, but receipts stayed at 12–64 %.
  - One help point at 1 % duty cycle cannot serve 1,000 households in a 10-minute burst under this model.
  - More help points, more channels or higher-duty-cycle receipts are needed. This links to the business relay layer in P-004 and P-005.
- **Where links are missing, no receipt scheme helps.** In the spread area with the steepest path loss (D2, n = 4.0), delivery is 18–36 % whatever is done with receipts. There, relays (P-005) are the relevant measure, not receipts.
- **Confidence intervals are narrow, at about ±1 point.** With 30 seeds the main differences are far clear of seed-to-seed variation. The intervals cover the randomness of the model only, not its structural assumptions.
