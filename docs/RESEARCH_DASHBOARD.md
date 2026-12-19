# Research dashboard

One page with the state of PAI's research: questions, protocols, results, limits and next steps. Last updated **19 December 2026** (`main` at `a0f48e7`, plus open pull requests #29 and #30). The [research log](RESEARCH_LOG.md) holds the dated detail; the [quality report](QA_REPORT_2026-12-19.md) holds the latest check.

**How to read the "Type" column.** *Synthetic*: hand-written test data. *Simulation*: a model on a computer, with no real radio, device or person. *Local model run*: a real language model on real hardware, on synthetic data. *Literature*: a review of published sources. **No physical experiment and no study with people has been carried out yet.**

**About "registered".** Each protocol was committed to this repository before its code and its run, by the same party that ran it, sometimes minutes before. The commits show the order of work. They are not independent, time-stamped registration. All tests are internal. Most code, tests and reviews were written with AI assistants under the project lead's direction ([AI_USE.md](AI_USE.md)).

## 1. Status at a glance

| | Status |
|---|---|
| Stage | Research preview. No prototype for users yet |
| Proposed fellowship deliverable | A standalone offline AI prototype (see the [README](../README.md#fellowship-deliverable-and-long-term-vision)). Not awarded |
| Tests on `main` | 134/134 pass on Linux, macOS and Windows (CI); re-run independently of CI on 19 December |
| Published experiments | 8 protocols run (P-001 to P-005 on `main`, P-007 and P-008 in open PRs); 3 literature reviews |
| Reproducible from this repository | all except the P-001 model output, which needs the original GPU and model |
| Independent review | none yet |
| Physical tests, user studies | none yet |

## 2. Research questions

From [RESEARCH_PLAN.md](RESEARCH_PLAN.md). Status as of today.

| ID | Question (short) | Evidence so far | Status |
|---|---|---|---|
| R1 | Does local assistance improve understanding of an official letter? | Rules baseline on 22 synthetic notices; one local model (P-001) did worse than the rules | open: needs better models and a study with people |
| R2 | Can a standalone prototype do the core tasks offline? | The rules assistant runs fully offline (tested with the network blocked) | partly: no prototype yet |
| R3 | Can wrong trust and missing receipts be made understandable? | Delivery states kept apart (demo, simulator); P-003 verifier: 0 of 300 false messages shown as verified; UI requirements U1–U16 drafted | logic only; nothing tested with users |
| R4 | Can voluntary business relays help without harming? | P-004: naive forwarding fails; P-005: selective relays meet the design goal at SF7 only | simulation only |
| R5 | Can people without speech, typing or digital skills use the core functions? | UI requirements drafted against WCAG 2.2 and EN 301 549 | not started (needs ethics approval and participants) |
| R6 | Does open documentation allow independent reproduction? | Every simulation re-ran identically on 19 December; CI on three operating systems | internal reproduction only |

## 3. Protocols, runs and results

| ID | Question | Type | Registered → run | Result | Main limit | Evidence |
|---|---|---|---|---|---|---|
| P-001 | Is a small local LLM better than the rules at explaining notices? | Local model run (gemma3:4b, GTX 980 Ti) on synthetic notices | e61acf5 → 19 Dec 11:55 UTC | **Negative.** Confidently wrong 6 vs 0 (development) and 2 vs 0 (challenge); fully correct 3 vs 11 and 3 vs 4 | one model, one prompt, 22 notices written by the same party | [evidence/llm](../evidence/llm/2026-12-19_gemma3-4b_P-001/) |
| P-002 | How do sending strategies perform on a simulated LoRa channel? | Simulation, 1,680 runs | ede6042 → 14:26 UTC | SF12 delivered least (12–45 %, airtime overload). SF7/SF9 direct sending with retries: 90–100 % in the village (one exception: 69 %). Flooding helps spread areas (11 % → 88 %) at 30–100 × the transmissions. Receipts and the help point's duty cycle are the bottleneck | no terrain, mobility or energy; path-loss model not calibrated | [evidence/sim/P-002](../evidence/sim/P-002/2026-12-19_run1/README.md) |
| P-003 | Are authority messages checked correctly against stored certificates? | Synthetic, 600 messages | d2eabb9 → 14:35 UTC | 0/300 false shown as verified; 300/300 genuine verified; certificate 120 B, revocation 81 B | attacks and verifier written by the same party; consistency check, not security evidence | [evidence/trust/P-003](../evidence/trust/P-003/2026-12-19_run1/README.md) |
| P-004 | Do businesses as relay stations help? | Simulation, 4,680 runs | 6dffd78 → 14:43 UTC | **Negative under the registered bar.** Up to +70 points delivery where households lack links, but receipts fell by up to 72 points and businesses' own delivery by up to 76 | the bar (improve in every cell) was strict | [evidence/sim/P-004](../evidence/sim/P-004/2026-12-19_run1/README.md) |
| P-005 | Do selective relays or a separate business channel fix P-004? | Simulation, 6,120 runs | 240e248 → 14:50 UTC | Forward-all: 0/24. Selective (E, F90) and separate channel (F): 7/24 each, all at SF7 (spread area SF7: 11 % → 80 %). At SF9/SF12 receipts still fell by up to 12 points | the two channels in F were not simulated together | [evidence/sim/P-005](../evidence/sim/P-005/2026-12-19_run1/README.md) |
| P-006 | 434 MHz and MeshCore-style roles | — | reserved | not started | | |
| P-007 | Can the signed capsule travel as a QR code? | Simulation with synthetic images, 15,360 decodes | b77a489 → 17:28 UTC | QR version 5–10 at level M (22.5–32.5 mm). **No setting met the robustness rule.** 0 false verifications | damage levels not calibrated; no phones or prints | [PR #29](https://github.com/hanshenrikkopp/PAI-Mozilla-Public/pull/29) (not merged) |
| P-008 | Can the capsule travel as sound through broadcast audio coding? | Simulation, 4,320 decodes | 8fa6d70 → 17:34 UTC | One-frame messages: 3–5 s, through MP2 and AAC. Two-frame message fragile. 0 false verifications; one wrong decode caught by the signature | no HE-AAC (DAB+), radio, loudspeaker or microphone | [PR #30](https://github.com/hanshenrikkopp/PAI-Mozilla-Public/pull/30) (not merged) |

Supporting work: capsule format S1 (85 B signed, 133 B encrypted, 26 tests, published test vectors) in [connect/capsule](../connect/capsule/README.md); simulator v0.1–0.3 (55 tests) in [simulator/](../simulator/); demonstrator (15 tests) in [demo/](../demo/).

## 4. Literature reviews

| ID | Question | Result | Limit |
|---|---|---|---|
| [LR-001](literature/LR-001_review.md) | Crisis communication without networks, LoRa capacity, relaying, authenticated alerts, older adults | 30 references checked, 22 read in full. P-005's selective relay is a known principle (Ni et al. 1999; Trickle, RFC 6206). TESLA-style hash chains give a post-quantum path. A valid signature does not by itself create trust | carried out by an AI assistant; no human expert check |
| [LR-002](literature/LR-002_pathways.md) | Communication pathways without internet or mobile networks | Seven pathway groups mapped, with Danish rules. Neighbour-to-neighbour two-way contact is the gap | legal readings need legal review; one legal status open (QA report R3) |
| [LR-003](literature/LR-003_solutions.md) | Existing solutions to reuse or learn from | 20 technologies and 11 solutions. Berlin's Katastrophenschutz-Leuchttürme already tested a two-level help-point model | as LR-001 |

## 5. Negative and blocked results (kept on purpose)

- P-001: the local model was worse than simple rules.
- Challenge set: the rules caught 2 of 5 scams and told the reader to pay in one fake tax demand (C08).
- P-004: forwarding everything on one shared channel harmed receipts and businesses' own traffic.
- P-005: selective relaying failed "do no harm" at SF9 and SF12.
- P-007: no QR setting met the robustness rule.
- P-008: the two-frame message was fragile; the modem returned wrong data once.

## 6. Limitations that apply to everything

- No physical radio, device, print or microphone has been tested.
- No person has used anything. Accessibility claims are requirements, not findings.
- All test sets, attacks and checks were written by the same party, mostly with AI assistants.
- Simulation parameters come from datasheets and literature and are not calibrated against measurements.
- Energy, power and mobility are left out by the project lead's priority.
- Legal readings are not reviewed by a lawyer.

## 7. Next research steps

Proposed, not started. Each needs its own registered protocol.

| Step | Why | Needs |
|---|---|---|
| Independent notice set ([issue #7](https://github.com/hanshenrikkopp/PAI-Mozilla-Public/issues/7)) and further local models ([issue #6](https://github.com/hanshenrikkopp/PAI-Mozilla-Public/issues/6)) | R1: P-001 used sets written by the same party | other authors; GPU time |
| Accessibility review of the assistant's explanations ([issue #8](https://github.com/hanshenrikkopp/PAI-Mozilla-Public/issues/8)) | R5 | an accessibility expert |
| Bench test of QR and sound with real phones, an HE-AAC encoder and a radio | P-007/P-008 were synthetic | phones, a DAB+ or FM chain; no purchase made |
| P-006: 434 MHz licence-free channels and MeshCore-style roles | LR-002 | simulation first |
| Adaptive spreading factor, separate relay channel, batched receipts, k ≥ 2 acknowledgements before suppressing a relay | P-002 and P-005 bottlenecks; LR-001 | simulation |
| Scale (≥ 1,000 nodes) and terrain | P-002 to P-005 used small synthetic areas | more compute; open Danish terrain data |
| TESLA-style authentication with a post-quantum root signature | LR-001 | specification, then simulation |
| Digital identity and data protection research | named in the LOI; no artefact yet | design work |
| Co-design and comprehension studies with older people and disabled people | R1, R3, R5 | ethics approval, consent procedure, partners |
| Independent reproduction and review | R6 | an outside reviewer |
