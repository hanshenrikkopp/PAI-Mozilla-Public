# Protocol P-005: Selective business relays and separate channels for the two layers

Version 1.0, registered 19 December 2026, before any code for this protocol was written and before any result was seen. Registration is the pushed commit that adds this file. Any change after registration is recorded as a dated amendment at the end; the original text is not edited.

## 1. Question
P-004 found two problems when business relays forward everything on one shared channel:
- it overloads the channel, and citizens' receipts suffer;
- the two layers degrade each other.

This protocol asks two questions:
1. Does **selective relaying** keep the gains where households lack direct links without harming the cells where links already work?
2. Does putting the **business layer's own traffic on a separate channel** remove the harm between the two layers?

## 2. Design
The P-002 channel model and the P-004 extension are reused unchanged. Their code is frozen at commits `1017055` and `b858a6c` and is not edited; a new module extends them. Households, the help point, business nodes, the gain G and all radio parameters are as in P-004.

### 2.1 Selective relay rule
A business node that hears a citizen status capsule for the first time does not forward it at once. It waits T_w seconds, and forwards it once only if it has not overheard a receipt for that household during the wait. A business node forwards a receipt only if it earlier forwarded that household's status, and at most once per receipt. Forwarding stops at hop 3, as before.

### 2.2 Scenarios
| Scenario | Relays | Business own traffic |
|---|---|---|
| A | none | none (as in P-002 and P-004) |
| D | forward everything (as in P-004) | same channel |
| E | selective, T_w = 30 s | same channel |
| F | selective, T_w = 30 s | **separate channel**: the business layer's own traffic is not on the citizen channel |
| F90 | selective, T_w = 90 s (sensitivity run) | separate channel |

The separate channel is a modelling assumption. It stands for a second licence-exempt sub-band, or a channel granted by permit, with its own duty-cycle budget. In F and F90, the business layer's own delivery is taken to equal scenario B of P-004, which has the same placement and the same seeds. This assumes the two radios on a business site do not interfere with each other.

### 2.3 Grid
- Densities D1 and D2.
- Path-loss exponent n ∈ {2.7, 3.5, 4.0}.
- Power settings P1 and P2.
- Spreading factor SF ∈ {7, 9, 12}.
- Number of business nodes K ∈ {3, 6} and gain G ∈ {0, 10} dB.
- Seeds 1 to 10.

Scenario A runs 360 times. Scenarios D, E, F and F90 each run 1,440 times. In total there are 6,120 runs.

## 3. Outcomes
- **Primary:**
  - citizen delivery within 10 minutes;
  - citizen receipt ratio.
- **Secondary:**
  - business own-traffic delivery: in E, measured on the shared channel; in F, taken from B on the separate channel;
  - the relays' highest duty-cycle use;
  - the number of forwarded capsules;
  - the total number of transmissions.

## 4. Interpretation rules, fixed in advance
The P-004 bar required improvement in every cell. That bar cannot be met where A is already close to 100 %. This protocol therefore uses two rules, applied per combination of density, SF, K and G:
- **Do no harm.** In every cell (every n and power), the mean in the scenario is at most 2 percentage points below A, for both delivery and receipts.
- **Help where needed.** In every cell where A's mean delivery is below 80 %, delivery is at least 5 percentage points above A. If no cell has A below 80 %, this rule is reported as "not applicable".

A scenario **meets the design goal** for a combination only if it satisfies both rules for that combination. Results are reported for all combinations, including those that fail.

## 5. Checks before the grid is run
1. Scenarios A and D reproduce the published P-004 runs exactly, for 12 sampled runs each.
2. In E and F, a relay never forwards a status after it has overheard a receipt for that household before its wait ended.
3. In E and F, a relay forwards a receipt only for a household whose status it forwarded.
4. In F, no business node transmits its own traffic on the citizen channel.
5. No node exceeds its duty cycle, and the same seed gives byte-identical results.

## 6. Reporting
Raw per-run results, the summary, the code commit and the environment are published in `evidence/sim/P-005/` with SHA-256 hashes. All runs are reported.

## 7. Known threats to validity
- All the threats listed for P-002 and P-004 apply.
- The separate channel is assumed, not specified. Its legal basis is open (see the decision paper and ENTERPRISE_LAYER.md).
- The relay's T_w is a design parameter. Two values bracket its effect but do not optimise it.
- Only relays that are business nodes are tested. Households do not relay.

## Amendments
None.
