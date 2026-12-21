# P-017 run 1: several help points and the worst-placed households

Protocol: [P-017](../../../../docs/protocols/P-017_multiple_help_points_equity.md) v1.0 (`bf7f997`) with amendment 1 (`5edaf66`), both committed before any code. Code frozen in `bbbcbff` before the run. One run of the full grid: 1,080 runs, 213 s on 4 cores, Python 3.13. Local branch only, not pushed.

**R1 passed:** all 240 H = 1 runs at N = 1,000 gave exactly the same delivery and receipt values as P-010 run 1. R2 (determinism) is covered by `test_multi_help.py`.

## Hypotheses (as registered, §5)
| | Result | Verdict |
|---|---|---|
| H1: D1, n = 3.5, N = 1,000, ASF3-C, H = 4 reaches ≥ 95 % delivery and ≥ 80 % receipts (lower bounds) | 99.8 % [99.7, 99.8] and 98.9 % [98.7, 99.1] | **Supported** |
| H2a: D2, n = 4.0, ASF3-C, H = 1: equity gap ≥ 20 points | 23.2 [22.6, 23.8] | **Supported** |
| H2b: the gap is smaller with H = 4 than with H = 1 | change +13.3 [11.6, 15.0] points | **Not supported** |
| H3a: D3, n = 3.5, ASF3-C, H = 1: delivery < 50 % | 18.9 % [18.0, 19.8] | **Supported** |
| H3b: same with H = 9: delivery ≥ 80 % | 94.2 % [93.7, 94.7] | **Supported** |
| H4 (descriptive): gap at H = 1, ASF3-C | D2 n=3.5 28.7; D2 n=4.0 23.2; D3 n=3.5 18.2; D1 n=4.0 15.6; D3 n=3.0 14.0; D1 n=3.5 4.9 | – |

## Main observations
- **Capacity.** With one help point per 250 households (H = 4), the P-010 capacity problem disappears in this model in D1 and D2 at n = 3.5: ASF3-C delivery 99.7–99.8 %, receipts 98.9 %. The help point's duty-cycle use falls from 0.75–1.00 % to 0.27–0.87 %.
- **Equity.** At H = 1 the farthest 10 % of households got clearly less than the mean in every area. The worst case was D2, n = 3.5, ASF3-C: mean 78.9 %, farthest decile 50.2 %.
- **Why H2b failed.** In D2, n = 4.0 with H = 1, almost nobody far away was reached (farthest decile 0.5 %) and the mean was also low (23.7 %), so the gap was bounded by the low mean. H = 4 raised the farthest decile to 41.4 % and the mean to 77.9 %, so the gap *grew*. The worst-placed households were better off, but the gap measure says the opposite. This is a property of a difference measure near the floor. It was not foreseen in the protocol. **Post-hoc lesson:** the worst-decile level (M3) should be the primary equity measure, with the gap as secondary. Any future protocol should say so in advance.
- **Scattered settlement.** In D3 (3 households per km², 10 km square) at n = 3.5, one help point reached 18.9 % of households, and 67.8 % had no link at their own SF. Nine help points (one per 11 km²) reached 94.2 %, but the farthest decile still got only 80.3 %. At n = 3.0 one help point reached 91.1 %. The result in scattered settlement depends on the path-loss assumption far more than in the town-like case, and there is no measured Danish value for it.
- **Fixed SF9.** SF9-C needs more help points than ASF3-C for the same result, and at D2 n = 4.0 and D3 n = 3.5 coverage, not capacity, limits it (24–52 % no link at H = 4).
- **Delivery within 60 minutes equals delivery within 10 minutes** in every run, as already found for P-010 in the 19.12 review. M5 carries no extra information in this model.

## Comparison with earlier research (not a replication)
- **Bor et al. 2016** ([doi:10.1145/2988287.2989163](https://doi.org/10.1145/2988287.2989163)) found that a single LoRa sink with fixed settings supports far fewer nodes than many deployments need, and that dynamic parameter choice and/or several sinks make LoRa scale (abstract; the full text was read on 19.12 for LR-001 and could not be fetched again on 20.12). P-017 points the same way: adaptive SF (ASF3) and more help points each help, and together they remove the limit in this model. The numbers are not comparable: Bor et al. model periodic sensor traffic in a dense smart-city area, while PAI sends one status per household in a 10-minute window, and P-017 gives each help point its own channel.
- **Álvarez et al. 2018** ([doi:10.1145/3264844.3264845](https://doi.org/10.1145/3264844.3264845)) is a field test of a smartphone delay-tolerant network, not of LoRa. Its average multicast reached about 22 % of the network in 60 minutes (LR-001). It is relevant as a warning: field results with real people were far below simple model expectations, and indoor movement changed connectivity. P-017 has no such field data.

## Limitations
See protocol §8. Most important: separate, non-interfering channels for each help point (nine such channels do not exist in the 869.4–869.65 MHz sub-band); ideal placement at cell centres; stratified household counts; no terrain, buildings or indoor loss; no relays; no backhaul between help points. All code and analysis are by an AI assistant. No independent human review has been done.

This is a model. Its results are not range figures for real radios and are not evidence of a working PAI system.

## Files
| File | Content |
|---|---|
| `runs.jsonl` | One record per run (1,080), including per-cell delivery and receipts |
| `households.csv.gz` | One row per household per run: cell, distance to its help point, delivered (10/60 min), receipt, no link, SF |
| `summary.md` | Tables, paired differences against H = 1, hypothesis verdicts |
| `environment.json` | Python, platform, commit, SHA-256 of all simulator files, R1 result |
| `SHA256SUMS` | Hashes of the three data files |

Reproduce: `git checkout bbbcbff && python connect/sim/run_p017.py /tmp/p017_check --workers 4`, then compare `SHA256SUMS` (runs.jsonl differs only in `run_time_s`).

**Erratum, 21 December 2026.** "Local branch only, not pushed" was true when this record was written. The run was published on `main` with PR #36 on 20 December 2026. The record above is otherwise unchanged.
