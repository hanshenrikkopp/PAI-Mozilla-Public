# Protocol P-020: Help points on a shared channel, failed and false help points, uneven demand, and 24 h / 72 h / 7 days

Version 1.0, written 20 December 2026 (UTC) on the local branch `local/sprint01-connect-2026-12-20` (based on `local/connect-p017-2026-12-20`, head c932384), **before** any code for this protocol exists and before any P-020 result is seen. Registration is the local commit that adds this file; a local commit is not an independent time stamp. Later changes are dated amendments.

Number: P-020 has never been used or proposed (checked over all branches and project notes on 20.12.2026).

Written by an AI assistant (Claude) for the project lead. Not peer reviewed. A model, not evidence of a working PAI system.

## 1. Why
P-017 found that 4 help points per 1,000 households gave 99.8 % delivery and 98.9 % receipts in a town-like area (D1, n = 3.5), **assuming each help point has its own non-interfering channel**. P-017 §8 recorded that the 869.40–869.65 MHz sub-band holds one or two 125 kHz channels, so the same-channel case was pending. P-017 also placed help points ideally, never let one fail, assumed uniform demand and simulated one hour.

## 2. Questions
1. **Shared channel.** How much of the P-017 gain survives when all help points and households share one channel, or two channels in a reuse pattern?
2. **Failures.** How do results change when 25 % or 50 % of the help points are out of service?
3. **Uneven demand.** How do results change when half of the households are concentrated in one hot spot?
4. **False help points.** What share of households would send to, and accept receipts from, a false help point if association and receipts are not authenticated?
5. **Duration.** With stated energy assumptions, what share of help points and household devices is still running after 24 h, 72 h and 7 days of a power and network outage, and what delivery does that imply?

## 3. Model
### 3.1 Radio and protocol (unchanged)
The P-010 collective-receipt simulator (`collective_sim.py`, frozen at 911eea7, on top of P-009 and P-002) is reused through subclassing, without editing frozen files. Power P1 (14 dBm ERP, 1 % duty cycle per node, including help points), shadowing σ = 6 dB, capture 6 dB, A+R retries, strategy ASF3-C (adaptive SF with 3 dB margin, collective receipts), status window 10 min, simulation 60 min.

### 3.2 New: several help points in one simulation (`shared_sim.py`)
- H help points are nodes 0 … H−1 at the centres of a √H × √H grid of cells; households are nodes H … H+N−1.
- **Association.** Each household associates with the working help point it receives strongest (path loss + its own shadowing draw), and picks its SF against that help point. A failed help point neither transmits nor receives.
- **Channels.** `1ch`: all nodes on one channel. `2ch`: help points alternate between two channels in a checkerboard pattern (row + column parity); households use their help point's channel. `Hch`: each help point has its own channel (comparable to P-017's assumption, but with association by signal strength rather than cell). Transmissions interfere only on the same channel and the same SF, as in P-009.
- **Help points** receive all SFs on their channel (gateway-style, as in P-009) and keep separate collective-receipt batches. A help point counts a household as delivered only if that household associated with it; a status heard by another help point is not counted (no backhaul between help points is assumed; P-017 §8).
- **Uneven demand.** `uniform`: households uniform over the square. `hotspot`: half uniform, half uniform in a disc of radius S/6 around a point drawn uniformly in the central half of the square.
- **Failures.** A share F ∈ {0, 0.25, 0.5} of help points (rounded to whole help points, at least one left) is drawn at random per seed and is out of service from t = 0.

### 3.3 False help point (association analysis, no event simulation)
One false help point is placed uniformly at random in the square, with the same power as a real one. Per household we compute whether its strongest received help point is the false one (with σ = 6 dB shadowing). Without authenticated association those households send to it (lost messages) and, if receipts are not verified, accept its receipts (false assurance). With signed beacons and receipts (as tested for messages in P-003) both shares are 0 by construction; the remaining effect is the loss of airtime, which is not modelled.

### 3.4 Duration (energy and availability model, `endurance.py`)
Monte Carlo (10,000 draws, seed 2020) over stated assumptions; nothing here is measured:
- Help point load 3–8 W (uniform). Energy set-ups: E1 battery 100 Wh; E2 battery 1,280 Wh (12 V 100 Ah); E3 = E2 plus 100 W solar panel giving 10–60 Wh per day (Danish winter, uniform). Usable share of battery 80–95 %.
- Independent failure of a running help point (hardware, damage, theft) at 1–5 % per day (uniform).
- Household device: phone 12–20 Wh, crisis use 0.5–2 W average, optional 10,000 mAh power bank (≈ 37 Wh, 80 % usable).
- Grid power and public networks are out for the whole period.
Output: share of help points and of household devices still running at 24 h, 72 h and 7 days. Delivery at each time is estimated as (share of devices running) × (simulated delivery at the nearest failure level F), reported as a range, not a point.

## 4. Grid
- Areas D1 (S = 1 km, n = 3.5) and D2 (S = 3 km, n = 4.0), N = 1,000; H ∈ {4, 9}; channel plans {1ch, 2ch, Hch}; F ∈ {0, 0.25, 0.5}; demand {uniform, hotspot}; seeds 1–20.
- 2 × 2 × 3 × 3 × 2 × 20 = 1,440 runs.

## 5. Outcomes
Per run: M1 delivery within 10 min (all N households), M2 receipts, M3 delivery among the 10 % of households farthest from their associated help point, M5 delivery within 60 min, M6 highest help-point duty-cycle use, M7 share without a link to any working help point at their SF, collisions. Per configuration: mean and 95 % t-interval over 20 seeds (t = 2.093, 19 d.f.); 5th percentile and minimum over seeds.

## 6. Hypotheses (decision rules fixed in advance)
- **H1 (shared channel costs capacity).** D1, H = 4, uniform, F = 0: M1 with `1ch` is lower than with `Hch`; the paired difference (same seed) has an upper 95 % bound below 0.
- **H2 (P-017 result does not hold on one channel).** D1, H = 4, uniform, F = 0, `1ch`: the lower 95 % bound of M2 (receipts) is below 80 %.
- **H3 (failures).** D1, H = 4, `1ch`, uniform: M1 at F = 0.5 is lower than at F = 0 (paired upper bound below 0).
- **H4 (hot spot).** D2, H = 9, `Hch`, F = 0: M1 with hotspot is lower than uniform (unpaired; Welch interval upper bound below 0).
- **H5 (false help point, descriptive).** Report the mean and 95th percentile over seeds of the share of households whose strongest help point is the false one, for H = 4 and 9 in D1 and D2.

Everything else exploratory.

## 7. Checks
- **R1.** With H = 1, one channel, F = 0, uniform, the shared simulator must reproduce P-010 exactly for the same seed (D1, n = 3.5, N = 1,000, ASF3-C), because then it is the same simulation. Tested for seeds 1–5 before the grid.
- **R2.** Same configuration twice gives identical records apart from run time.
- **R3.** `Hch` results are compared with P-017 (same area, n, H): not expected to be identical (different association and household placement), but differences larger than 10 points in M1 are investigated before interpretation.

## 8. Limitations known before the run
- No terrain, buildings or indoor loss; log-distance model with lognormal shadowing; n is not measured in Denmark.
- Duty cycle 1 % for help points as in P1; other sub-bands have other rules (not studied). Regulatory status open.
- No backhaul between help points; no relays.
- One false help point, same power; a stronger attacker is worse. Jamming is not modelled.
- Energy figures are assumptions with ranges, not measurements; no specific product is implied.
- Seeds 1–20 (P-017 used 30) to keep run time within the sprint; intervals are correspondingly wider.

## Amendments

### Amendment 1 (20 December 2026, before the grid run; after a trial of `endurance.py`)
A trial of the energy model showed that with 0.5–2 W average phone use no phone without a power bank runs for 72 h, so household devices, not help points, decide the 72 h and 7-day results. 0.5–2 W describes active use. A second device profile "saver" (0.05–0.3 W average: phone mostly in standby, radio dongle on) is added as an assumption, and both profiles are reported. Nothing else changes.
