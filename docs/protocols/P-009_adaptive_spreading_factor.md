# Protocol P-009: Adaptive spreading factor per household

Version 1.0, registered 19 December 2026, before any code for this protocol was written and before any result was seen. Registration is the pushed commit that adds this file. Any change after registration is recorded as a dated amendment at the end; the original text is not edited.

## 1. Question
P-002 found that no single spreading factor (SF) suits a whole area:
- SF7 is fast and leaves room on the channel, but it does not reach households far from the help point;
- SF12 reaches further, but its long airtime fills the channel (35–45 % delivery).

P-005 found that relaying helps only at SF7. LR-001 lists adaptive SF as a candidate.

This protocol asks: if each household uses the lowest SF its own link to the help point allows, does delivery and the receipt ratio match or beat the best fixed SF for the area, without anyone knowing that best SF in advance?

## 2. Design
The P-002 channel model is reused unchanged, frozen at commit `1017055`. A new module extends it without editing it. Households, the help point, positions, shadowing, send times, retries (strategy A+R), power settings and duty cycles are as in P-002. No relays and no flooding are used.

### 2.1 SF choice
Household *h* uses the lowest SF in 7–12 for which its received power at the help point is at least the sensitivity at that SF plus a margin M. If no SF meets this, it uses SF12. Received power is taken from the P-002 link model, including the shadowing of that link. This assumes each household knows its link exactly; see §7.

### 2.2 Receiving
- **Help point:** it can receive all SFs at the same time, like a LoRaWAN gateway. It sends each receipt at the SF of the household the receipt is for.
- **Household:** it listens only on its own SF.
- **Collisions:** only transmissions on the same SF interfere with each other. Different SFs are treated as fully orthogonal. Within one SF, the P-002 capture rule (6 dB) and the half-duplex rule apply. A node that is transmitting on any SF cannot receive.
- **Duty cycle:** each node has one duty-cycle budget across all SFs, as in P-002.

### 2.3 Strategies
| Id | Description |
|---|---|
| SF7, SF9, SF12 | P-002 strategy A+R at that fixed SF (reproduced, not re-specified) |
| ASF3 | adaptive SF with margin M = 3 dB, with retries as A+R |
| ASF6 | adaptive SF with margin M = 6 dB, with retries as A+R |

### 2.4 Grid
- Densities D1 and D2.
- Path-loss exponent n ∈ {2.7, 3.5, 4.0}.
- Power settings P1 and P2.
- The five strategies above.
- Seeds 1–10.

This gives 2 × 3 × 2 × 5 × 10 = 600 runs. The 12 combinations of density, n and power are called *cells*.

## 3. Outcomes
- **Primary:**
  - delivery within 10 minutes;
  - receipt ratio.
- **Secondary:**
  - the share of households at each SF;
  - total airtime;
  - the help point's highest duty-cycle use;
  - collision losses;
  - the number of households with no link at SF12.

For each cell, the mean over 10 seeds is reported together with the minimum and maximum.

## 4. Interpretation rules, fixed in advance
For each cell, *best fixed* is the fixed SF with the highest mean delivery. A tie goes to the higher receipt ratio, and then to the lower SF.
1. **Matches.** An adaptive strategy matches the best fixed SF in a cell if its mean delivery and its mean receipt ratio are each at most 2 percentage points below the best fixed SF's.
2. **Beats.** An adaptive strategy beats the best fixed SF in a cell if it matches and, in addition, is at least 5 points above it in delivery or in receipt ratio.
3. **Verdict.** Adaptive SF "removes the need to choose an SF in advance" if ASF3 or ASF6 matches in all 12 cells. Otherwise, the verdict is the number of cells matched and beaten for each margin.

## 5. Checks before the grid is run
1. The fixed strategies give exactly the published P-002 results for 12 sampled runs (`evidence/sim/P-002/2026-12-19_run1`).
2. Every household's SF is the lowest that meets the rule in §2.1.
3. Two equal-power packets that overlap on different SFs are both received. On the same SF, both are lost.
4. A household does not receive a packet sent on another SF.
5. Every transmission's airtime equals `lora_airtime_s` at the sender's SF for that packet. For a receipt, this is the SF of the household it is for.
6. No node exceeds its duty cycle, and the same seed gives identical results.

## 6. Reporting
The following are published in `evidence/sim/P-009/` with SHA-256 hashes:
- raw per-run results;
- the summary;
- the code commit;
- the environment.

All runs are reported.

## 7. Known threats to validity
- All the threats listed for P-002 apply.
- **Perfect link knowledge.** Each household knows its exact link to the help point. Real adaptive data rate (as in LoRaWAN) estimates the link from measured SNR, with errors and delay. The margin M stands in for these errors.
- **Full orthogonality between SFs.** Different SFs are taken as fully orthogonal. Croce et al. (2018) and others report that this orthogonality is imperfect, so the model may overstate the gain. Those papers are cited here from LR-001's background and have not been re-read for this protocol.
- **Gateway-style help point.** The help point is assumed to have multi-SF reception, which a single SX1276 chip does not have.
- **Licensing.** The power scenarios carry the same open legal status as in P-002.

## Amendments
None.

## Correction notes
These notes do not change the method, the code or the results. The original text above is kept as registered.

### Correction note 1, 19 December 2026 (local integration review)
- **How "registered" should be read.** The opening paragraph says the protocol was registered "before any code for this protocol was written". The repository shows the order of the commits, not when the code was written. The protocol was committed in `a4e84f5` (20:54:25 UTC), the code in `720749a` (20:56:00 UTC, 95 s later) and the evidence in `6a119ad` (20:56:35 UTC), all on 19 December 2026 and in the same AI-assisted session. The order of protocol, code and run is documented. That the code was not drafted before the protocol commit cannot be shown, and the short gap makes it unlikely. This is not independent pre-registration (see [RESEARCH_DASHBOARD.md](../RESEARCH_DASHBOARD.md)).
