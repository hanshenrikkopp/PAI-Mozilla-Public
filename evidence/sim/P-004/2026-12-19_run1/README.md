# P-004 run 1, 19 December 2026

- **Protocol:** [P-004](../../../../docs/protocols/P-004_enterprise_relays.md) v1.0, which tests hypothesis R4.
- **Code:** commit `b858a6c`, frozen before this run; the `connect/` folder was clean.
- **Environment:** Linux, Python 3.13.18, 4 worker processes.
- **Run:** started 14:43:48 UTC and took 32 s. All 4,680 runs completed; none failed.

**These are results of a model, not coverage figures.** The business advantage G is an assumption, not a measurement.

| File | SHA-256 |
|---|---|
| `runs.jsonl` | `81832707ca99702b05395237967775c843d2a9475fd54c3338c66dd73e55e09f` |
| `summary.md` | `acec6c8cd813e91d1a8b9856ff485e298102fb2278a6f924526dcbd961bab0ec` |
| `environment.json` | `36cd9bc1b1576b941348bffe6b2b2e3c7db4c3fb96c1f11c45592a5dd277fd78` |

## Pre-registered verdicts (P-004 §4)
The pre-registered bar was that D must beat A by at least 5 percentage points in every combination of *n* and power. **No combination of density, SF, K and G met that bar**, either for delivery or for receipts. In every combination, forwarding cost the businesses' own traffic at least 5 percentage points in some cell (D against C). The verdicts per combination are in `summary.md`.

## What lies behind the verdict (descriptive, 144 cells of density × SF × K × G × n × power)
1. **Relays helped a lot where households lacked direct links.** Delivery rose by at least 5 points in 26 cells, by up to 70 points. One example is the spread area at SF7 with *n* = 4.0, P1, six businesses and G = 10 dB: delivery went from 11 % to 80 %.
2. **Where direct links already worked, forwarding everything overloaded the channel.** Receipts fell by at least 5 points in 100 of 144 cells, by up to 72 points. One example is the village at SF9 with P2: receipts went from 97 % to 32 %. Relays forward every capsule they hear, including those the help point has already received.
3. **Sharing one channel hurt the businesses even without forwarding.** In C, the businesses' own delivery was up to 76 points lower than in B, because the citizen burst used the same airtime. Forwarding (D) cost them up to a further 54 points.

## What this means for the design (proposals to test, not results)
- Relays should be **selective**. Possible rules: forward only for households the help point cannot hear; forward only when no receipt has been overheard; or forward receipts only.
- The **two layers should use separate channels**, with a controlled bridge between them. This is the citizen network and business network of R4 and the layer model. On a single shared channel, each layer degrades the other.
- Both should be tested under a new pre-registered protocol (P-005) before any claim is made.

## Limits
The limits of P-002 §10 and P-004 §7 apply here too:
- G is assumed, not measured.
- Placement is random.
- All business nodes are assumed powered and willing to take part.
- There is one channel and one help point.
- The protocol, the code and the analysis were written by the same party.

## Reproduce
```
git checkout b858a6c
python connect/sim/run_p004.py OUTPUT_DIR --workers 4
```
