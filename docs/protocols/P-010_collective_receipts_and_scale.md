# Protocol P-010: Collective receipts, and scaling from 100 to 1,000 households

Version 1.0, registered 19 December 2026, before any code for this protocol was written and before any result was seen. Registration is the pushed commit that adds this file. Any change after registration is recorded as a dated amendment at the end; the original text is not edited.

## 1. Question
P-002 and P-009 found that the help point's receipts are the bottleneck. With adaptive SF, the help point used its whole 1 % duty cycle on receipts, and the receipt ratio fell even when delivery rose. All runs so far had 100 households and 10 seeds.

This protocol asks three questions:
1. Does a **collective receipt**, one signed packet that acknowledges many households, raise the receipt ratio without lowering delivery?
2. How do delivery and receipts change from 100 to 300 and to 1,000 households in the same areas?
3. Are the differences found clear of seed-to-seed variation? This is tested with 30 seeds and paired 95 % confidence intervals.

## 2. Design
The P-009 simulator (adaptive SF, frozen at `720749a`) and the P-002 model under it are reused unchanged. A new module extends them. There are no relays and no flooding. Retries follow A+R.

### 2.1 Collective receipt
- When the help point receives a household's status, it does not answer at once. It puts the household on a pending list for that household's SF.
- 10 s after the first entry joins a list, the help point sends one collective receipt for that list. If the list reaches 42 entries first, it sends at once.
- The receipt names each household by a 4-byte message reference.
- Size: 85 bytes (capsule v1 receipt framing: 20-byte header, 1-byte count, 64-byte signature) + 4 bytes per entry + 1 hop byte. At most 42 entries, so at most 254 bytes.
- It is sent at the SF of its list.
- A household that hears a collective receipt naming it counts as having received a receipt, and stops retrying.
- The P-002 rule of at most one receipt per household per minute still applies. A household already acknowledged in the last 60 s is not added again.

This is a proposed format. The size formula is an assumption for this protocol and has not been implemented in the capsule code.

### 2.2 Strategies
| Id | SF | Receipts |
|---|---|---|
| SF9 | fixed SF9 | one per household (as P-002) |
| ASF3 | adaptive, margin 3 dB (as P-009) | one per household |
| SF9-C | fixed SF9 | collective |
| ASF3-C | adaptive, margin 3 dB | collective |

SF9 is used because it was the best fixed SF in most P-009 cells with power P1 and n ≥ 3.5.

### 2.3 Grid
- Densities: D1 (1 km square) and D2 (3 km square).
- Path-loss exponent n ∈ {3.5, 4.0}.
- Power P1 only (14 dBm, 1 % duty cycle), where the help point was the bottleneck.
- Households N ∈ {100, 300, 1,000} in the same squares. Each household sends one status within the first 10 minutes, as before.
- The four strategies above.
- Seeds 1–30.

This gives 2 × 2 × 3 × 4 × 30 = 1,440 runs. A *cell* is one combination of density, n and N, so there are 12 cells.

## 3. Outcomes
- **Primary:**
  - delivery within 10 minutes;
  - receipt ratio.
- **Secondary:**
  - the help point's highest duty-cycle use;
  - transmissions still pending at the end;
  - total airtime;
  - the number of collective receipts and their mean number of entries.

For each cell and strategy, the following are reported:
- the mean;
- a 95 % confidence interval, the t-interval over 30 seeds with 29 degrees of freedom (t = 2.045);
- the minimum and maximum.

## 4. Interpretation rules, fixed in advance
Comparisons are paired by seed. The same seed gives the same positions, shadowing and send times across the four strategies. The difference for each seed is computed, and a 95 % t-interval of the mean difference is formed.
1. **Collective receipts help** in a cell, for a base strategy (SF9 or ASF3), if both hold:
   - the mean receipt ratio of the collective version is at least 5 points higher, and the lower end of the 95 % interval of the difference is above 0;
   - the mean delivery is at most 2 points lower.
2. **Holds at N.** A strategy holds at a given N in a given density and n if both its mean delivery and its mean receipt ratio are at least 80 %. For each strategy, the largest N at which it holds is reported.
3. Every interval is reported. None is hidden for being wide.

## 5. Checks before the grid is run
1. SF9 and ASF3 at N = 100 reproduce the published P-009 runs exactly, for 12 sampled runs.
2. A collective receipt never has more than 42 entries or more than 255 bytes. Its airtime equals `lora_airtime_s` for its size at its SF.
3. Every household named in a collective receipt had a status delivered to the help point before the receipt was sent.
4. A household counts a receipt only if it is named in one and the receipt is on its own SF.
5. No node exceeds its duty cycle, and the same seed gives identical results.

## 6. Reporting
The following are published in `evidence/sim/P-010/` with SHA-256 hashes:
- raw per-run results;
- the summary with all intervals;
- the code commit;
- the environment.

All runs are reported.

## 7. Known threats to validity
- All the threats in P-002 and P-009 apply.
- **One send window.** Larger N is placed in the same squares and the same 10-minute send window. This is a worst-case burst, not a typical day.
- **Untested receipt format.** The collective receipt is proposed and has not been tested. A lost collective receipt hits many households at once. The model treats that loss like any other packet loss.
- **Power P1 only.** Results at P2 may differ.
- **Partial 5,000-household test.** N = 5,000 is left out of the grid because the simulator's run time grows steeply with N. An exploratory run may be made later, labelled as such.

## Amendments
None.

## Correction notes
These notes do not change the method, the code or the results. The original text above is kept as registered.

### Correction note 1, 19 December 2026 (local integration review)
- **How "registered" should be read.** The opening paragraph says the protocol was registered "before any code for this protocol was written". The repository shows the order of the commits, not when the code was written. The protocol was committed in `9ee8543` (20:57:17 UTC), the code in `911eea7` (20:58:21 UTC, 64 s later) and the evidence in `127c43c` (21:04:34 UTC), all on 19 December 2026 and in the same AI-assisted session. The order of protocol, code and run is documented. That the code was not drafted before the protocol commit cannot be shown, and the short gap makes it unlikely. This is not independent pre-registration (see [RESEARCH_DASHBOARD.md](../RESEARCH_DASHBOARD.md)).
- **§2.2, reason for SF9.** The text says SF9 was the best fixed SF "in most P-009 cells with power P1 and n ≥ 3.5". In P-009 it was best in 2 of those 4 cells (SF7 was best in D1, n = 3.5, and SF12 in D2, n = 4.0). SF9 remains a valid comparison base; the stated reason is overstated.
- **§2.1, prior art.** Aggregated acknowledgements for LoRaWAN were proposed before this protocol, for example by Yapar, Tuğcu and Ermiş (2019, [doi:10.23919/FRUCT48121.2019.8981533](https://doi.org/10.23919/FRUCT48121.2019.8981533)). The collective receipt is an application of a known idea to PAI's setting, not a new mechanism. See [RELATED_WORK.md](../RELATED_WORK.md).
