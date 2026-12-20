# P-020 run 1 (20 December 2026)

Protocol: `docs/protocols/P-020_shared_channel_failures_duration.md` (commit e088c4e) and Amendment 1 (phone "saver" profile, added before the grid run). Code frozen at 63afb05. Run on the AI assistant's container (Python 3.13, 4 workers), 1,440 runs in 529.5 s. A simulation with stated assumptions; nothing here is a measurement of radio hardware, terrain or energy use.

Files: `runs.jsonl` (one record per run), `summary.md` (tables and hypothesis verdicts), `false_help_point.json` (H5 per seed), `endurance.json` (Monte Carlo duration model), `environment.json` (versions, code hashes), `SHA256SUMS`.

## Checks
- R1: H = 1, one channel reproduced P-010 exactly for seeds 1–5 (test in `connect/sim/test_shared_sim.py`).
- R2: same configuration twice: identical.
- R3: D1, H = 4, Hch, F = 0, uniform gives M1 99.7 % / M2 99.1 % against P-017's 99.8 % / 98.9 % (different association and placement). Difference < 1 point, below the 10-point investigation threshold.

## Verdicts (pre-registered rules, §6)
- H1 supported: one shared channel costs 0.8 points of delivery [0.6, 0.9] in D1, H = 4.
- H2 not supported: receipts on one channel stay at 95.2 % [94.7, 95.7] in D1, H = 4. The P-017 result for D1 survives a shared channel.
- H3 supported: 50 % failed help points cost 4.4 points [3.8, 5.0] in D1, H = 4, 1ch.
- H4 not supported: a hot spot did not lower delivery in D2, H = 9, Hch (receipts fell 5.7 points, exploratory).
- H5 (descriptive): one unauthenticated false help point captures on average 12 % (max 17 %) of households at H = 4 and 6 % (max 9 %) at H = 9.

## Exploratory findings that matter more than the hypotheses
- In the sparse area D2 (3 km square, n = 4.0), 4 help points are not enough: 78–84 % delivery and 26–34 % receipts at F = 0; 40 % delivery and 5 % of households without any link at F = 0.5. Help points run at the 1 % duty-cycle ceiling. "4 per 1,000 households" is therefore a property of the dense area D1, not a general rule.
- D2 with H = 9 reaches 99.5 % delivery at F = 0 but drops to 74–79 % at F = 0.5.
- The duration estimate is dominated by the assumed phone power draw: with "active" use (0.5–2 W) almost no phone runs at 72 h; with "saver" use and a power bank 88.6 % run at 7 days. These are assumptions to be measured.
