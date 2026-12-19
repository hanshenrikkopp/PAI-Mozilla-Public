# Businesses as a second layer: own preparedness and local relay stations

Status: **draft 0.1, 19 December 2026.** This draft is for discussion. It contains no legal advice. Each legal point below is marked as read in the source, taken from an AI legal assistant, or not yet checked.

## 1. The idea
The project lead proposes two parallel layers:
- a **citizen network**;
- a **business network**.

Smaller local businesses would keep their own crisis link for staff and operations. Voluntarily, they would also act as relay stations for their neighbourhood. The project lead's argument is that this serves the businesses' own interest and belongs in their preparedness planning. This is hypothesis R4 and layer 7 of the [layer model](../LAYER_MODEL.md). The demonstrator already models the separation rules (`demo/`): citizen-only, business-only, isolated, and authorised shared path.

## 2. What applies today

| Rule | What it says (as far as checked) | Who it covers | Source status |
|---|---|---|---|
| NIS2 Directive (EU) 2022/2555, Art. 21(2)(c) | Risk-management measures must include "business continuity, such as backup management and disaster recovery, and crisis management" | Essential and important entities in the sectors of Annexes I and II, mostly medium-sized and large | Wording read in a reproduction of the Official Journal (springlex.eu), not yet in EUR-Lex itself |
| NIS2 Art. 21(2)(j) | Includes "secured emergency communication systems within the entity", "where appropriate" | As above | As above |
| Danish NIS 2-loven, LOV nr. 434 af 06/05/2025 | Implements NIS2 in Denmark | As above | Title and number confirmed on Retsinformation; paragraphs, entry into force and supervisory authorities **not read** |
| Danish CER-loven, LOV nr. 433 af 06/05/2025, § 6 | Critical entities must take measures to respond to and recover from incidents, including crisis management and business continuity, and must keep a written resilience plan | Only entities that a minister has identified as critical (§ 3) | Quoted by LexBot from the law text; to be checked on Retsinformation |
| Beredskabsloven, LBK nr. 1741 af 19/12/2025, § 28 | A minister may order private businesses to assist in preparedness planning or tasks, after negotiation, with compensation for losses | Any business, but only by individual order | Quoted by LexBot; to be checked |
| Businesses outside NIS2 and CER | No general legal duty to plan for preparedness | Most small businesses | LexBot assessment, medium certainty |
| GDPR Art. 6(1)(d) and 9(2)(c) | Vital interests as a possible lawful basis for passing on crisis messages | Relay operators | LexBot interpretation, not checked; needs legal review |

**Reading of the table (interpretation, not law).**
- For entities covered by NIS2, a business-layer crisis link is a concrete way to meet Art. 21(2)(c) and (j). Art. 21(2)(j) names emergency communication *within the entity*. Serving the neighbourhood goes beyond any duty and would be voluntary.
- For most small businesses, everything would be voluntary. That makes their own benefit the deciding factor.

## 3. What a business would contribute
- **A site:** a roof, mast or high window. P-004 assumed an advantage of 0 or 10 dB from this; the real figure must be measured.
- **One radio node**, on the same licence-exempt limits as households unless a permit is granted.
- **Backup power** for the node.
- **A written, revocable consent** to relay eligible public-benefit traffic only. Relayed messages are signed capsules, and personal content is encrypted end to end, so the business cannot read it.
- **Strict separation from the business's own IT and data.** The node never connects to the company network.
- **Occasional exercises.**

Costs are not estimated here, because no prices have been checked. This is open work.

## 4. What a business would get (hypotheses to test, not findings)
- **Its own crisis link.** Staff, sites and key partners could reach each other when mobile and internet services fail. This is layer B in R4.
- **Documentation** that it can use for continuity planning, and, where NIS2 or CER applies, in its resilience documentation.
- **Local standing and goodwill** as part of the neighbourhood's preparedness.

Whether businesses value these benefits should be asked of them directly. That belongs in interviews (DCDB) and pilots, not in assumptions.

## 5. What the simulation already shows (P-004 and P-005, model only)
[P-004 run 1](../../evidence/sim/P-004/2026-12-19_run1/README.md):
- **Relays helped where needed.** Where households had no direct link to the help point, business relays raised delivery from 11 % to 80 %.
- **One shared channel hurt both layers.** When everything shared one channel:
  - the citizen burst cut the businesses' own delivery by up to 76 points;
  - forwarding everything cut citizens' receipts by up to 72 points.

These results give the design requirements:
1. **Separate channels for the two layers**, with a controlled bridge between them.
2. **Selective relaying.** A relay forwards only what the help point cannot hear.

[P-005 run 1](../../evidence/sim/P-005/2026-12-19_run1/README.md) tested both (model only):
- **Selective relaying worked at the fast setting (SF7).** It kept the gain in delivery and removed the receipt loss. It met the pre-registered design goal in 7 of 24 combinations, all at SF7.
- **At slower settings (SF9, SF12) it still cost receipts**, by up to 12 points.
- **A separate channel protects the businesses' own traffic.** This figure is taken from P-004 B; the two channels were not simulated together.

Design requirement 3 follows: relays should use a fast setting, or a channel of their own for forwarding. Adaptive settings are the next candidate to test.

## 6. Proposals that follow (for the decision paper, pull request #18)
- **Pilot permits.** Business relay stations in a local pilot could run under a test permit (frekvensloven § 13). The permit could cover a dedicated channel or higher power for fixed, well-placed stations.
- **Agreements, not orders.** Voluntary relay agreements between municipalities and local businesses, set up before any crisis. Beredskabsloven § 28 orders are a last resort, not the model.
- **Guidance.** Guidance for entities covered by NIS2 on how a separate emergency-communication layer can meet Art. 21(2)(j), and how it can serve the neighbourhood at the same time.

## Sources
- NIS2 Directive (EU) 2022/2555: [EUR-Lex](https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX:32022L2555). Art. 21 wording read via [springlex.eu](https://www.springlex.eu/en/packages/nis2/nis2-directive/article-21/) on 19 December 2026.
- NIS 2-loven, LOV nr. 434 af 06/05/2025: [Retsinformation](https://www.retsinformation.dk/eli/lta/2025/434). Title and number only.
- CER-loven, LOV nr. 433 af 06/05/2025: [Retsinformation](https://www.retsinformation.dk/eli/lta/2025/433).
- Beredskabsloven, LBK nr. 1741 af 19/12/2025: [Retsinformation](https://www.retsinformation.dk/eli/lta/2025/1741).
- LexBot answer of 19 December 2026 (an AI legal assistant, not a legal source). Its stated source certainty was medium.
