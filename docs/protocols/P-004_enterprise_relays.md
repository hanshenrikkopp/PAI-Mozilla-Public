# Protocol P-004: Local businesses as voluntary relay stations (citizen and enterprise layers)

Version 1.0, registered 19 December 2026, before any code for this protocol was written and before any result was seen. Registration is the pushed commit that adds this file. Any later change is recorded as a dated amendment at the end. The original text is not edited.

## 1. Question
This protocol tests research hypothesis R4 ([RESEARCH_PLAN.md](../RESEARCH_PLAN.md)) in simulation. The layer model is described in [LAYER_MODEL.md](../LAYER_MODEL.md), layer 7. The question is whether a few local businesses that voluntarily run a fixed relay station increase the share of citizens' crisis messages that reach a help point, and the share of receipts that come back. The protocol also asks what this costs the businesses' own traffic.

The project lead raised this as an answer to the bottleneck that P-002 found: receipts, and the airtime of a single help point.

## 2. Design
The simulation and parameters of P-002 are reused unchanged unless this section says otherwise. The P-002 code is frozen at commit `1017055` and is not edited. A new module extends it.

### 2.1 Matched scenarios (as in R4)
- **A — citizens only.** Households and a help point, as in P-002.
- **B — businesses only.** K business nodes and their own traffic. There are no households.
- **C — coexistence, isolated.** A and B in the same area on the same channel. Businesses do not forward citizen traffic, but their own transmissions share the airtime.
- **D — authorised support.** As C, but business nodes forward citizen status capsules and receipts. This is limited to eligible public-benefit traffic: signed capsules, forwarded as opaque bytes, so encrypted content stays unreadable to the relay. It is not a mesh: households do not forward anything, and each relay forwards a given capsule only once.

### 2.2 Nodes and traffic
- **Households:** 100. They use strategy A+R from P-002 (direct sending with up to two retries), the best direct strategy there.
- **Business nodes:** K ∈ {3, 6}, placed uniformly at random in the area.
- **Help point:** one, at the centre.
- **Business advantage:** G ∈ {0, 10} dB of extra link gain per business endpoint. This is a modelling assumption that stands for a roof or mast antenna and a better antenna. G = 0 means the business is no better placed than a household.
- **Business power:** business nodes are assumed to stay powered for the whole hour. A power failure shared by all of them (common-mode failure) is out of scope and is named as a limit.
- **Business own traffic:** each business node sends 3 messages of 86 bytes, at random times in the first 10 minutes. They go to one fixed other business node, its "head office". Receipts are not used for business traffic.
- **Forwarding in D:** a business node that receives a citizen status capsule or a receipt it has not forwarded before forwards it once. It waits a random 0 to 2 airtimes first. Forwarding stops at hop count 3. In D, every transmission by a business node, its own or forwarded, counts against its duty cycle.

### 2.3 Grid
- **Densities:** D1 and D2 (P-002).
- **Path-loss exponent:** n ∈ {2.7, 3.5, 4.0}.
- **Power:** P1 and P2.
- **Spreading factor:** SF ∈ {7, 9, 12}.
- **Seeds:** 1–10.
- **Shadowing:** σ = 6 dB. **Capture:** 6 dB.

Scenario A has no K or G: 2 × 3 × 2 × 3 × 10 = 360 runs. Scenarios B, C and D each add K × G: 360 × 4 = 1,440 runs per scenario. In total that is 360 + 3 × 1,440 = 4,680 runs.

## 3. Outcomes
- **Primary:** citizen delivery ratio within 10 minutes (as in P-002) and citizen receipt ratio within 60 minutes. Each is compared for D against A.
- **Secondary:**
  - D against C, which separates the effect of forwarding from the effect of extra airtime use;
  - business own-traffic delivery in B, C and D;
  - the highest duty-cycle use of any business node, and the share of business transmissions delayed by the duty cycle;
  - total transmissions.

Outcomes are reported per combination as the mean over 10 seeds, with the minimum and maximum.

## 4. Interpretation rules, fixed in advance
- Business relays **improve** citizen delivery (or receipts) at a given density, SF, K and G only if the mean in D is at least 5 percentage points higher than in A for every n and power. Otherwise the result is reported as mixed or as no improvement.
- Support **costs** businesses if their own-traffic delivery in D is at least 5 percentage points lower than in C, for any n and power. The size of the cost is reported.
- Results describe this model only. They are not coverage figures, and they do not show that any business would take part.

## 5. Checks before the grid is run
1. With K = 0, scenario A reproduces the P-002 published results for A+R exactly. Twelve sampled runs from `evidence/sim/P-002/2026-12-19_run1/runs.jsonl` are compared field by field. Fields that P-004 adds are ignored.
2. In C, no business node ever transmits a citizen capsule.
3. In D, a business node forwards each capsule at most once, and never beyond hop 3.
4. The G dB gain is applied once per business endpoint of a link, and nowhere else.
5. No node exceeds its duty cycle.
6. The same seed gives byte-identical results.

## 6. Reporting
- Raw per-run results, the summary, the code commit and the environment are published in `evidence/sim/P-004/` with SHA-256 hashes.
- All runs are reported.

## 7. Known threats to validity
- All the threats listed for P-002 also apply here.
- G is an assumption, not a measurement. Real gain from height depends on terrain and buildings. Two values bracket the effect but do not estimate it.
- Business sites are placed at random. Real businesses cluster in town centres and industrial areas.
- Businesses are assumed to stay powered and willing to take part. Both need study: power through a common-mode failure analysis, and willingness through interviews (DCDB) and pilots.
- Legal status: the business nodes use the same licence-exempt limits as households, scenario P1 or P2. Higher power or dedicated channels would need permits. This is one of the proposals in the decision paper (pull request #18).

## Amendments
None.
