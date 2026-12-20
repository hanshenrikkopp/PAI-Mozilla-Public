# Protocol P-017: Several help points, and who is left out

Version 1.0, written 20 December 2026 on a **local, unpublished branch** (`local/connect-p017-2026-12-20`, based on PR #35 head `6c01be9`). Registration here means the local commit that adds this file. It was made before any code for this protocol was written and before any P-017 result was seen. A local commit is not an independent time stamp (see §9). Any later change is a dated amendment at the end; the original text is not edited.

The number P-017 was chosen because P-011 to P-013 and P-015 already have conflicting proposed meanings in project notes, P-014 is HF/WSPR (PR #35) and P-016 is the notice-assistant evaluation on the branch `local/research-2026-12-20`.

## 1. Question
P-010 (frozen code `911eea7`, evidence `127c43c` with corrections `ad524fe`, `9f8d84a`) found that no strategy kept both delivery and receipts at or above 80 % with 1,000 households and one help point. The best result was ASF3-C, D1, n = 3.5: 87.4 % delivery within 10 minutes and 64.2 % receipts. The bottleneck was the help point's 1 % duty cycle.

P-017 asks:
1. **Capacity.** Do several help points, each serving its own part of the area on its own channel, remove the capacity limit at 1,000 households?
2. **Equity.** How large is the difference between the mean delivery and the delivery to the households that are worst placed (farthest from their help point)? Does adding help points reduce that difference?
3. **Settlement type.** How do these answers differ between a dense town-like area, a village-like area and scattered rural settlement?

P-017 reuses the P-010 simulator unchanged. It does not repeat P-009 or P-010.

## 2. Model
- **Cells.** The square of side *S* is split into *H* equal square cells in a √H × √H grid, H ∈ {1, 4, 9}. Each cell has one help point at its centre and N/H households placed uniformly at random in that cell.
- Each cell is simulated as one P-010 `CollectiveSimulation` with its own density key (households N/H, side S/√H). Nothing in `lora_sim.py`, `adaptive_sf.py` or `collective_sim.py` is changed.
- **Channels.** Cells are assumed to use separate, non-interfering channels. There is no traffic, interference or relaying between cells. This is optimistic for interference. It is pessimistic in one way: a household near a cell edge cannot use the neighbouring help point even if that one is closer. With the cell layout and centred help points, each household's own help point is also its nearest one, except for ties on cell borders.
- **Seeds.** For H = 1 the cell seed is the run seed, so H = 1 must reproduce the P-010 run with the same density, n, N, strategy and seed. For H > 1 the seed of cell *c* (0-based, row-major) is `seed × 1000 + c`.
- **Stratification.** Exactly N/H households per cell is a stratified version of uniform placement. It removes the chance that one cell gets many more households than another. This makes H > 1 look slightly better than fully random placement would.
- Power P1 (14 dBm ERP, 1 % duty cycle), shadowing σ = 6 dB, capture 6 dB, A+R retries, no relays, as P-010.

## 3. Grid
### Grid A: capacity at 1,000 households (comparable with P-010)
- Areas D1 (S = 1 km, about 1,000 households per km², town-like) and D2 (S = 3 km, about 110 per km², village-like).
- n ∈ {3.5, 4.0}.
- N = 1,000. H ∈ {1, 4, 9}, so 1,000, 250 or 111 households per help point. 1,000/9 is not a whole number. The first `N mod H` cells (here cell 0) get one extra household, so cell 0 has 112 and the others 111.
- Strategies SF9-C and ASF3-C (the collective-receipt strategies from P-010).
- Seeds 1–30.
- 2 × 2 × 3 × 2 × 30 = 720 runs.

### Grid B: scattered settlement
- Area D3: S = 10 km, N = 300 (3 households per km²). This is a stylised scattered-settlement case, not a model of any real municipality.
- n ∈ {3.0, 3.5}. n = 3.0 is added as a less pessimistic case for open land. There is no measured Danish value behind either number.
- H ∈ {1, 4, 9} (300, 75 or 33–34 households per help point).
- Strategies SF9-C and ASF3-C. Seeds 1–30.
- 2 × 3 × 2 × 30 = 360 runs.

Total 1,080 runs.

### Prior calculation (made before any run)
With P1, the SX1276 SF12 sensitivity of −136 dBm and no shadowing, the median range is about 2.8 km at n = 3.5 and about 6.0 km at n = 3.0. In D3 with H = 1 the farthest corner is 7.1 km from the help point. With H = 9 it is 2.4 km. This calculation is the basis for H3 below.

## 4. Outcomes
Per run, pooled over all cells:
- **M1** mean delivery within 10 minutes over all N households;
- **M2** receipt ratio over all N households;
- **M3** delivery within 10 minutes among the 10 % of households farthest from their own help point (worst-placed decile, ties broken by household order);
- **M4** equity gap = M1 − M3;
- **M5** delivery within 60 minutes;
- **M6** the highest help-point duty-cycle use of any cell in the run;
- **M7** share of households with no link to their help point at their own SF (structural no-coverage), from the simulator's `no_link_at_own_sf`.

Per configuration (area, n, N, H, strategy) over 30 seeds:
- mean and 95 % t-interval (t = 2.045, 29 d.f.), as in P-010;
- 5th percentile and minimum over seeds of M1 (bad-case run).

Paired comparisons (same seed) between H = 4 and H = 1, and H = 9 and H = 1: mean difference with 95 % t-interval.

## 5. Hypotheses and decision rules
- **H1 (capacity).** In D1, n = 3.5, N = 1,000, ASF3-C, H = 4: the lower 95 % bounds of M1 and M2 are at least 95 % and 80 %. *Supported* if both hold; *not supported* otherwise.
- **H2 (equity gap).** In D2, n = 4.0, N = 1,000, ASF3-C, H = 1: the lower 95 % bound of M4 is at least 20 points. With H = 4, M4 is smaller: the paired difference M4(H=4) − M4(H=1) has an upper 95 % bound below 0. Each part is judged separately.
- **H3 (scattered settlement).** In D3, n = 3.5, ASF3-C: with H = 1 the upper 95 % bound of M1 is below 50 %; with H = 9 the lower 95 % bound of M1 is at least 80 %. Each part is judged separately.
- **H4 (descriptive).** The ranking of the three areas by M4 at H = 1 is reported without a test.

All other comparisons are exploratory. With many cells, some intervals will exclude zero by chance. They are reported without a verdict.

## 6. Reproduction checks
- **R1.** H = 1 runs must give the same `delivery_10min`, `delivery_60min` and `receipt_ratio` as the P-010 `runs.jsonl` for the same (density, n, N, strategy, seed). This is tested for all 240 matching runs (D1/D2 × n × 2 strategies × 30 seeds at N = 1,000). If any differs, the run is stopped and the cause recorded.
- **R2.** Two runs with the same configuration give byte-identical per-run records apart from run time.

## 7. Analysis plan
- Code is frozen in a commit before the full grid is run. The grid is run once. Results are written to `evidence/sim/P-017/<date>_run1/` with `runs.jsonl`, `summary.md`, `environment.json` (code hash, Python version, platform) and a SHA-256 list of the output files.
- Per-household data (cell, distance, delivered, receipt) is kept in a compressed file so M3 can be recomputed with another decile or another definition later.
- A deviation from this plan is reported as a deviation, with the reason.

## 8. Limitations known before the run
- **Channels.** Nine non-interfering channels do not exist in the 869.4–869.65 MHz sub-band used for the P1/P2 power levels in P-002; that sub-band holds one or two 125 kHz channels. H = 4 and H = 9 therefore need other sub-bands (with other power and duty-cycle limits) or channel reuse with interference. The same-channel case is **not** studied here and is recorded as pending. The regulatory status of these bands for PAI is open (see LR-002).
- **Backhaul.** How several help points share what they collect is not modelled.
- **Placement.** Help points at cell centres is ideal planning. Real help points sit where there is power and a building (Berlin's Leuchttürme, Ukraine's Points of Invincibility, LR-003).
- **Terrain and buildings.** Log-distance path loss with lognormal shadowing; no buildings, terrain or indoor loss. "Town", "village" and "scattered" differ only in density and area, not in propagation, apart from the n = 3.0 case.
- **No relays.** P-005-style relays could help edge households. Not studied here.
- This is a model. Its results are not range figures for real radios and are not evidence of a working PAI system.

## 9. Integrity
- Protocol, code, runs and write-up are by Claude (AI), on instruction from the project owner. No independent human has reviewed the protocol before the run.
- The protocol is registered in a local commit only. Its time order relative to the code can be checked from the commit graph, but a local commit can be rewritten, so this is weaker than a pushed commit or an external registry.
- The hypotheses were set with knowledge of P-010's results (which motivated them) but before any P-017 output.

## Amendments


### Amendment 1 (20 December 2026, before any code or run)
The prior calculation in §3 has an arithmetic error. With EIRP 16.15 dBm, 31.2 dB loss at 1 m and −136 dBm sensitivity, the median SF12 range is about 2.85 km at n = 3.5 (as stated), about 1.5 km at n = 4.0, and about **10.7 km** at n = 3.0 (not 6.0 km). So at n = 3.0 the whole D3 square is within median range even with H = 1, and only shadowing limits coverage. H3 concerns n = 3.5 only and is unchanged. The error was found by re-computing the numbers before writing the code.
