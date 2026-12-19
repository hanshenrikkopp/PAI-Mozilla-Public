# Protocol P-002: Delivering crisis capsules over a simulated LoRa channel

Version 1.0, registered 19 December 2026, before any simulator for this protocol was written and before any result was seen. Registration is the pushed commit that adds this file; its hash and time are recorded in [RESEARCH_LOG.md](../RESEARCH_LOG.md). Changes after registration are recorded as dated amendments at the end; the original text is not edited.

## 1. Question
When many households in an area send one short signed crisis message (*Er OK*, *Hjælp ønskes*, …) at about the same time, which simple forwarding strategy gets the most messages to a help point and receipts back, within the airtime limits of licence-exempt radio, and how much does the answer depend on assumptions about how far the radio reaches?

This is step S2 of the PAI Connect test path ([CONCEPT.md](../connect/CONCEPT.md) section 8) and concerns goals C1, C2 and C4.

## 2. Design
Deterministic discrete-event simulation. No human participants, no personal data, no real addresses or buildings. Nothing is transmitted.

- **Area:** a square of side *L*. Households are placed uniformly at random; one help point is at the centre.
- **Scenarios (density):** D1 = 100 households, *L* = 1 km (village); D2 = 100 households, *L* = 3 km (spread out).
- **Messages:** every household sends one status capsule (85 bytes, format v1, [connect/capsule](../../connect/capsule/README.md)) at a time drawn uniformly from the first 10 minutes. The help point answers each new capsule with a receipt (89 bytes). Simulated time: 60 minutes.
- **Relay header:** a 1-byte hop counter is added outside the signed capsule to every transmission (85 + 1 and 89 + 1 bytes). Capsule v1 has no unsigned field; this framing is a proposal tested here.
- **Seeds:** 1 to 10 for every combination. A seed fixes placement, shadowing, send times and random delays.

## 3. Radio model (parameters, not claims about real range)
- **Path loss:** log-distance, PL(*d*) = PL₀ + 10·*n*·log₁₀(*d* / 1 m) + *X*, with PL₀ = 20·log₁₀(4π / λ) at 869.5 MHz (31.2 dB) and *X* a normal shadowing term with standard deviation σ, drawn once per pair of nodes and the same in both directions.
- **Power and duty cycle (two scenarios):** P1 = 14 dBm ERP with 1 % duty cycle; P2 = 27 dBm ERP (500 mW) with 10 % duty cycle, the limit for 869.40–869.65 MHz in CEPT ERC/REC 70-03 Annex 1, band h1.7, as listed in CEPT EFIS. EIRP = ERP + 2.15 dB. Antenna gains 0 dBi. **These are scenario values. Their legal status in Denmark is not confirmed (see CONCEPT.md section 3), and they must be confirmed before any physical use.**
- **Duty cycle** is enforced per node over a sliding hour. A transmission that would exceed it waits until it is allowed.
- **Sensitivity:** S = −174 + 10·log₁₀(125 000) + NF + SNRmin(SF), with NF = 6 dB and SNRmin = −7.5, −10, −12.5, −15, −17.5, −20 dB for SF7 to SF12. These values are to be checked against the Semtech SX1276/77/78/79 datasheet before the run. If they differ, the datasheet values are used and recorded as an amendment before any result is seen.
- **Airtime:** `capsule.lora_airtime_s` (AN1200.13, 125 kHz, CR 4/5, preamble 8, explicit header, CRC on). Low data rate optimisation is enabled when a symbol lasts longer than 16 ms.
- **Collisions:** one channel and one spreading factor per scenario. A packet is received if its power is at or above the sensitivity and, during the whole packet, every overlapping packet at that receiver is at least 6 dB weaker (capture). A node that is transmitting cannot receive (half duplex).

## 4. Strategies compared
- **S-A Direct:** the household sends to the help point once.
- **S-A+R Direct with retries:** as S-A. If no receipt arrives within 60 s, the household resends up to two times, waiting 60 s and then 120 s (plus a random 0–10 s).
- **S-F Flooding:** every node rebroadcasts each capsule it has not seen before once, after a random delay of 0 to 2 airtimes, while the hop counter is below 3. Receipts are flooded the same way.
- **S-F+R Flooding with retries:** S-F plus the retry rule of S-A+R.

A help point that receives a capsule again (a retry or a flooded copy) sends a receipt again at most once per minute per message. It does not reject it as a replay.

## 5. Grid
Primary grid: 4 strategies × 2 densities × path-loss exponent *n* ∈ {2.7, 3.5, 4.0} × power scenario {P1, P2} × SF ∈ {7, 9, 12} × 10 seeds = 1,440 runs, with σ = 6 dB and capture at 6 dB.

Sensitivity runs at *n* = 3.5, SF9, P1, both densities, all strategies and seeds: (a) σ = 0 dB and σ = 10 dB; (b) no capture. That makes 240 runs.

## 6. Outcomes
- **Primary:** delivery ratio. This is the share of the 100 status capsules received by the help point within 10 minutes of being sent.
- **Secondary:**
  - delivery within 60 minutes;
  - receipt ratio, which is the share of households that receive a receipt within 60 minutes;
  - median and 95th-percentile delivery delay;
  - total airtime;
  - the highest duty-cycle use of any node;
  - the share of transmissions delayed by the duty-cycle limit;
  - the number of packets lost to collisions;
  - the number of households that cannot reach the help point at all under the link model.

For each combination, outcomes are reported as the mean over the 10 seeds together with the minimum and maximum.

## 7. Checks that must pass before the grid is run
The simulator is accepted for the grid only when these unit tests pass. They are written after this protocol, and they are run without the grid:
1. Two nodes, σ = 0. The link succeeds exactly when the computed received power is at or above the sensitivity.
2. The airtime of each transmission equals `lora_airtime_s` for its size.
3. No node ever exceeds its duty cycle over any one-hour window.
4. Two equal-power packets that overlap at a receiver are both lost. With a 6 dB difference, the stronger one is received.
5. A node does not receive while it transmits.
6. The same seed gives byte-identical results twice.

The simulator's code is frozen at a commit, recorded in the research log, before the grid is run. If an error is found after results are seen, it is fixed, both runs are reported, and the difference is explained.

## 8. Interpretation rules, fixed in advance
- Results describe this model only. They are not range figures, and they must not be presented as what radios will do in Danish towns.
- A strategy is called **better on delivery** than another only if its mean delivery ratio is at least 5 percentage points higher in **every** combination of *n* and power at the given density and SF. Otherwise the comparison is reported as mixed.
- No statistical tests. With 10 seeds the spread across seeds is shown, not a p-value.
- Every strategy that hits the duty-cycle limit for more than 5 % of its transmissions is flagged. For that combination, airtime, not distance, is the limiting factor.
- If a result depends on σ or on capture (section 5), that dependence is reported next to the main result.

## 9. Reporting
- All runs are reported, including failed runs and their causes.
- Raw per-run results (JSON), the grid definition, the code commit, the Python version and the run time are published in `evidence/sim/P-002/` with SHA-256 hashes.
- No combination is left out because it is unfavourable.

## 10. Known threats to validity
- The log-distance model with random shadowing ignores terrain, buildings, antenna height and placement indoors. Real range can be much shorter or longer.
- Placement is uniform and synthetic. Real neighbourhoods cluster, and help points are not always central.
- The collision model is simplified. It ignores partial-overlap effects, imperfect orthogonality between spreading factors and interference from other users of the band.
- Clocks are perfect, and the only failures are failures of the radio links.
- One help point only. Several help points, and links between them, are later work.
- The protocol, simulator and analysis are written by the same party (the project lead working with an AI assistant). There is no independent review.
- Out of scope, with separate protocols planned:
  - Wi-Fi multi-hop between owners' routers on open Danish building data;
  - the shortwave (HF) bridge between help points, starting with WSPRnet data;
  - the trust simulation for authority messages (S3).

## Amendments

### Amendment 1, 19 December 2026, before any simulator code or result existed
The datasheet check in section 3 has been done. The source is the Semtech SX1276/77/78/79 datasheet, Rev. 7 (May 2020), read from a copy hosted by SparkFun (cdn.sparkfun.com/assets/7/7/3/2/2/SX1276_Datasheet.pdf), not from semtech.com.

- **SNR limits.** Table 14, "LoRa Demodulator SNR", gives −7.5, −10, −12.5, −15, −17.5 and −20 dB for SF7 to SF12. These match section 3.
- **Sensitivity.** The datasheet's measured sensitivity, RFS_L125_HF for band 1 at 125 kHz, is −123, −126, −129, −132, −133 and −136 dBm for SF7 to SF12. This differs from the formula in section 3 by 0.5 to 1.5 dB. The formula gives −124.5, −127, −129.5, −132, −134.5 and −137 dBm.

As section 3 requires, the simulation therefore uses the datasheet values. For the spreading factors in the grid these are −123 dBm (SF7), −129 dBm (SF9) and −136 dBm (SF12).
