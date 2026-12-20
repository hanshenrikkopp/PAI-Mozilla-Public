# Fellowship scope: research prototype and long-term product

Draft, 19 December 2026. **Not yet approved by the project lead.** It aligns the repository with the letter of intent (LOI) submitted to the Mozilla Foundation on 18 December 2026. Nothing here is funded or promised; the fellowship has not been awarded.

## Why this page exists
The LOI describes one 12-month project. Its Q2 milestone reads: "Develop a standalone offline AI prototype addressing accessibility, identity, data protection and alternative communication pathways. Extend the simulation and testing environment." Its summary names "alternative communication pathways" as "a central research objective". Earlier pages in this repository said that PAI Connect, the communication work, was *not* the fellowship deliverable. That was narrower than the LOI. This page replaces that boundary with a clearer one: a **research prototype** within the fellowship, and a **long-term product** that is not promised.

## The distinction
- **Research prototype (fellowship, if awarded):** one offline, accessible tool that people can try on ordinary devices, built and tested with older people and disabled people. It covers each of the four LOI areas at the level needed to test a research question. It is not a product, not an emergency service and not a network.
- **Long-term product (not promised):** a maintained system that communities, help points and businesses could rely on in a real crisis: a working local network, help points, business relays and verified authority messages at scale. It needs physical tests, legal clearance, partners, independent security review and funding beyond the fellowship.

## The four LOI areas

| LOI area | In this repository today | Research prototype (12 months, proposed) | Long-term product (not promised) |
|---|---|---|---|
| **Accessible offline AI** | Offline rules assistant for 12 synthetic notices and a challenge set; one local model (P-001) did worse than the rules | Explains official notices offline in plain Danish, with honest uncertainty, tested with the people it is for (R1, R2, R5); a local model only where it beats the rules on an independent notice set | Maintained assistant on many devices and languages |
| **Identity** | Signed message format with keys and certificates stored before a crisis (S1, P-003): checks *who sent a message*. **No work yet on a person's own digital identity** (LOI: "secure digital identity") | Device keys created and kept on the person's own device; checking that a notice or message really comes from an authority or a known contact, shown in three honest states (verified, not verifiable, rejected) | Key recovery, revocation at scale, links to national identity schemes (if ever), independent cryptographic review |
| **Data protection** | Local processing only (the assistant talks only to the local machine); health messages encrypted in the capsule format; threat model | Nothing leaves the device unless the person chooses; a data-protection impact assessment and consent procedure before any study with people | Formal audits, retention rules for help points and businesses |
| **Alternative communication pathways** | Simulations of a LoRa channel, relays and receipts (P-002, P-004, P-005, P-009, P-010); the signed message as QR code and as sound (P-007, P-008); help-point page in a browser (U17, untested) | The prototype can *receive and check* a signed message offline by at least one path that needs no network (for example QR on paper or a local help-point page), and shows "delivered" and "confirmed" separately; bench tests with ordinary phones | Working household-to-help-point radio network, business relays, HF links between help points, measured in the field |

## What this changes elsewhere
- [CONCEPT.md](connect/CONCEPT.md) and [LAYER_MODEL.md](LAYER_MODEL.md) point here instead of saying that PAI Connect is outside the fellowship.
- The [research plan](RESEARCH_PLAN.md) already matches the LOI (offline prototype in Sep–Nov 2027; controlled device and connectivity experiments in Dec 2027–Feb 2028). It is unchanged.

## Open points for the project lead
1. Approve or change this boundary.
2. Decide whether the prototype's communication path is QR, a help-point page, sound, or more than one.
3. Decide whether "identity" in the prototype means only checking senders (as above) or also a person's own identity, which has no research artefact yet.

*Addition, 20 December 2026:* an exploratory proof of concept for a person's own offline credentials now exists ([evidence/trust/2026-12-20_offline_id_poc](../evidence/trust/2026-12-20_offline_id_poc/README.md)): selective disclosure of claims, signed revocation status lists and the sizes of Ed25519, ML-DSA and hybrid presentations over LoRa. It is not a registered protocol, not audited and not a design decision; the "Identity" row and question 3 above are otherwise unchanged and still need the project lead's decision.
