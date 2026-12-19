# LR-001: Literature review protocol

- **Status:** registered 19 December 2026, before the searches were run.
- **Type:** a scoping review (structured search, no meta-analysis). The reporting follows PRISMA-ScR where it applies ([Tricco et al. 2018](https://doi.org/10.7326/M18-0850)).
- **Requested by:** the project lead, to find research that gives ideas, knowledge or inspiration for PAI Connect.

## 1. Questions
Q1. What does research show about how people communicate in a crisis when mobile and internet networks are down?
Q2. How do LoRa and other low-power mesh and delay-tolerant networks behave in disaster settings, measured in the field or in simulation?
Q3. How do many senders share one radio channel, and what limits LoRa's capacity?
Q4. Which relay and rebroadcast strategies reduce load without losing delivery, and what prior art exists for P-005's "forward only if no receipt was overheard"?
Q5. How can authority and health messages be authenticated on links that carry a few hundred bytes, including post-quantum options?
Q6. What makes emergency messages and devices usable for older people and people with disabilities?

Each question includes work that contradicts PAI's current choices (capsule v1, LoRa at 869.4–869.65 MHz, selective relays, Ed25519 signatures, preset messages).

## 2. Sources
- The project lead's source register of 19 December 2026 (the DOIs in its section 14, and the standards and technologies in sections 8, 9 and 12).
- Crossref and OpenAlex, searched with the project's literature tools.
- arXiv, through the alphaXiv connector.
- General web search for conference papers, standards and grey literature.
- One step backward and forward on the citation graph from the two or three most relevant hits per question.

The register's university portals (DTU, AAU, AU and others) are not searched one by one: their publications are indexed in Crossref and OpenAlex. This is a limitation and is reported.

## 3. Search strings (starting set)
- Q1: "disaster" AND ("communication" OR "information seeking") AND ("network outage" OR "infrastructure failure" OR "blackout")
- Q2: ("LoRa" OR "LPWAN" OR "Meshtastic") AND ("mesh" OR "multi-hop") AND ("disaster" OR "emergency"); "delay-tolerant network" AND "disaster"
- Q3: "LoRa" AND ("scalability" OR "capture effect" OR "collision" OR "duty cycle")
- Q4: "broadcast storm"; "counter-based" OR "probabilistic flooding"; "Trickle"; "LoRa" AND "flooding"
- Q5: "broadcast authentication" AND ("TESLA" OR "low bandwidth"); "post-quantum" AND ("signature size" OR "constrained" OR "LoRa"); "emergency alert" AND ("spoofing" OR "authentication")
- Q6: "emergency alert" AND ("older adults" OR "disability" OR "accessibility"); "warning message" AND "comprehension"

Strings may be widened when a search returns too little. Every change is recorded in the review.

## 4. Inclusion and exclusion
Include: peer-reviewed papers, preprints (marked as such), standards and RFCs, and conference papers that report a measurement, a simulation with stated method, a formal analysis, or a systematic review. English, Danish, Swedish, Norwegian or German. Any year; work after 2015 is preferred for LoRa.

Exclude: marketing material, news, blog posts without data, papers that only propose an architecture without evaluation (unless they are the seminal source of an idea used by PAI), and papers that cannot be identified by a DOI, an RFC number or a stable archive address.

## 5. Checks per reference
- The DOI or address is resolved, and title, first author and year are compared with the record.
- Retraction and correction notices are checked in Crossref.
- Each reference is marked as read in full, read as abstract only, or not verified.

## 6. Output
`docs/literature/LR-001_review.md`: findings by question, with what each means for PAI's design and which assumption it challenges. Proposals are kept separate from findings.

## 7. Known limitations
- The review is written by the same party that designed PAI Connect, which can bias selection. Contradicting work is searched for explicitly to reduce this.
- Paywalled papers that cannot be read lawfully are marked "not read in full".
