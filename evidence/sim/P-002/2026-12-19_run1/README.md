# P-002 run 1, 19 December 2026

Protocol: [P-002](../../../../docs/protocols/P-002_simulated_radio_channel.md), version 1.0 with amendment 1. Code: commit `1017055` (frozen before this run; `connect/` clean, see `environment.json`). Linux, Python 3.13.18, 4 worker processes. Start 14:26:06 UTC, wall time 257 s, 1,680 runs (1,440 primary, 240 sensitivity), none failed.

**These are results of a model, not range figures for real radios.** See P-002 §10 for what the model leaves out.

| File | SHA-256 |
|---|---|
| `runs.jsonl` | `e29c18029a8c245c7cd4850e09f67d9bc56f505dec1022ed4549686c17178116` |
| `summary.md` | `7b6b6eb4bdac57f147ff3f91d67e1f93e7ff08df23a74752168d285b454c829f` |
| `environment.json` | `a8fafab6650f62e0942a17b45f2271b9c68e0022cd4831a25185a16f97a41311` |

`summary.md` has every combination (mean over 10 seeds with minimum and maximum) and the pre-registered comparisons. This README picks out results; it does not replace the tables.

## Pre-registered comparisons (P-002 §8), as generated
- D1 (village, 1 km), SF7: F+R better than A; F+R better than F.
- D1, SF9: A better than F; A+R better than A, F and F+R.
- D1, SF12: A and A+R each better than F and F+R.
- D2 (spread, 3 km), SF7: F+R better than A; F+R better than F.
- D2, SF9: mixed (no strategy better than another in every *n* and power).
- D2, SF12: A and A+R each better than F and F+R.

## What stands out (descriptive, within this model)
1. **Airtime, not distance, limited delivery at the slowest setting.** SF12 reaches furthest per link, yet it delivered the fewest messages within 10 minutes: 35–45 % direct and 12–22 % with flooding. With 100 messages in 10 minutes, each packet takes about 3.6 s, so the channel is overloaded. The fastest setting, SF7, delivered 87–100 % in the village, except direct sending with P1 at *n* = 4.0 (66–69 %).
2. **Retries helped direct sending at SF7 and SF9.** Direct with retries (A+R) reached 90–100 % in the village at SF7 and SF9, except SF7 with P1 at *n* = 4.0 (69 %).
3. **Flooding helped where direct links were missing, at a high cost.** In the spread area at SF7 with *n* = 4.0 and P1, 89 of 100 households had no direct link to the help point on average. Direct sending delivered 11 %, flooding with retries 88 %. Flooding used about 7,000 to 22,000 transmissions per run, against about 200 to 260 for direct sending.
4. **Receipts back to households were the weak point.** With flooding, receipts reached 2–78 % of households, and in most combinations below 50 %. Without capture (sensitivity run), flooded receipts reached almost no one (0–1 %).
5. **The help point was the bottleneck under a 1 % duty cycle.** With P1, receipts reached about 65 % of households at SF9 and 6–7 % at SF12, against 97–98 % and 22–25 % with P2 (10 %). Combinations flagged ⚑ in the summary had more than 5 % of transmissions held by the duty cycle. At SF12 with P2, the help point's own receipts also blocked its reception, because a node cannot receive while it transmits.
6. **Shadowing and capture changed the numbers but not the main pattern** at SF9 (sensitivity runs). The exception is the flooded receipts, which collapsed without capture.

## What this suggests for the design (proposals to test, not results)
- Start with a fast setting and send status once with retries. Use flooding only where a household gets no receipt.
- Let the help point acknowledge many messages in one transmission (a batch receipt). This needs a format change to capsule v1.
- Give help points more airtime or more channels: a higher duty cycle, several radios, or several help points. This links to the crisis profile proposed in the decision paper (pull request #18).
- Spread messages over time. A burst of 100 messages in 10 minutes is a worst case.

## Limits
These are the limits of P-002 §10: no terrain or buildings, synthetic uniform placement, a simplified collision model, one channel, one help point and perfect clocks. Protocol, code and analysis were all written by the same party, and there is no independent review. During development, a smoke run of eight configurations was looked at before the code was frozen; this deviation is recorded in the research log.

## Reproduce
```
git checkout 1017055
python connect/sim/run_p002.py OUTPUT_DIR --workers 4
```
`runs.jsonl` should match apart from the `run_time_s` field. CI re-runs a sample of 12 configurations on Linux, macOS and Windows and compares them with this file.
