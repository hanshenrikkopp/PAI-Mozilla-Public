# Research dashboard

One page with the state of PAI's research: questions, protocols, results, limits and next steps. Last updated **20 December 2026, evening** (`main` at `902dd82`, after [PR #36](https://github.com/hanshenrikkopp/PAI-Mozilla-Public/pull/36), which merged the former pull requests #29 to #34 and the work on P-016 to P-020). *Earlier versions: 19 December and 20 December 2026 (morning).* The [research log](RESEARCH_LOG.md) holds the dated detail; the [quality report](QA_REPORT_2026-12-19.md) holds the latest check.

**How to read the "Type" column.** *Synthetic*: hand-written test data. *Simulation*: a model on a computer, with no real radio, device or person. *Local model run*: a real language model on real hardware, on synthetic data. *Literature*: a review of published sources. **No physical experiment and no study with people has been carried out yet.**

**About "registered".** Each protocol was committed to this repository before its code and its run, by the same party that ran it, sometimes minutes before. The commits show the order of work. They are not independent, time-stamped registration. All tests are internal. Most code, tests and reviews were written with AI assistants under the project lead's direction ([AI_USE.md](AI_USE.md)).

## 1. Status at a glance

| | Status |
|---|---|
| Stage | Research preview. No prototype for users yet |
| Proposed fellowship deliverable | A standalone offline AI prototype covering accessibility, identity, data protection and alternative communication pathways, as in the letter of intent; research prototype versus long-term product in [FELLOWSHIP_SCOPE.md](FELLOWSHIP_SCOPE.md) (draft). Not awarded |
| Tests | `main` at `902dd82`: all 12 CI jobs pass (Linux, macOS, Windows; Python 3.10–3.13), 20 December. The unit-test count is 142 plus the 55 simulator tests run by `tools/reproduce_simulator.py`, so 197 in all; one job also runs the QR, sound and identity tests with pinned libraries, the P-016/P-019 re-runs and the JavaScript parity test. *Earlier counts (134 on the old `main`, 158 on a local review branch) were different baselines, not regressions* |
| Experiments | 13 protocols run, all on `main` (P-001 to P-005, P-007 to P-010, P-016, P-017, P-019, P-020); 1 user-study protocol drafted and not run (P-018); 3 literature reviews. P-014 and the P-021 draft are held back with PR #35. Number register: [protocols/REGISTER.md](protocols/REGISTER.md). *Correction 19 December: an earlier version said "8 protocols" while listing 7.* |
| Reproducible from this repository | all except the P-001 model output, which needs the original GPU and model; model-based systems of P-016 and P-019 are not yet run |
| Independent review | none yet. An AI cross-check by a second assistant re-ran the P-016/P-019 results and the v3.1 regeneration (20 December); that is not independent human review |
| Physical tests, user studies | none yet |

## 2. Research questions

From [RESEARCH_PLAN.md](RESEARCH_PLAN.md). Status as of today.

| ID | Question (short) | Evidence so far | Status |
|---|---|---|---|
| R1 | Does local assistance improve understanding of an official letter? | Rules baseline on 22 synthetic notices; one local model (P-001) did worse than the rules. Improved rules (P-016, P-019) gave no harmful instruction on 496 generated notices but failed on about half of the phrasings their author had not anticipated | open: needs local models on these sets, real (anonymised) letters and a study with people |
| R2 | Can a standalone prototype do the core tasks offline? | The rules assistant runs fully offline (tested with the network blocked); an offline browser demonstrator passes automated parity (262/262) and accessibility (axe-core, 0 violations) checks | partly: demonstrator only, not tried with users |
| R3 | Can wrong trust and missing receipts be made understandable? | Delivery states kept apart (demo, simulator); P-003 verifier: 0 of 300 false messages shown as verified; UI requirements U1–U16 drafted | logic only; nothing tested with users |
| R4 | Can voluntary business relays help without harming? | P-004: naive forwarding fails; P-005: selective relays meet the design goal at SF7 only; P-009/P-010: the help point's receipts, not the relays, become the limit | simulation only |
| R5 | Can people without speech, typing or digital skills use the core functions? | UI requirements drafted against WCAG 2.2 and EN 301 549; user-study protocol P-018 drafted | not started (needs ethics approval and participants) |
| R6 | Does open documentation allow independent reproduction? | Every simulation re-ran identically on 19 December; P-016, P-017, P-019 and P-020 re-ran identically on 20 December; CI on three operating systems | internal reproduction only |

## 3. Protocols, runs and results

| ID | Question | Type | Registered → run | Result | Main limit | Evidence |
|---|---|---|---|---|---|---|
| P-001 | Is a small local LLM better than the rules at explaining notices? | Local model run (gemma3:4b, GTX 980 Ti) on synthetic notices | e61acf5 → 19 Dec 11:55 UTC | **Negative.** Confidently wrong 6 vs 0 (development) and 2 vs 0 (challenge); fully correct 3 vs 11 and 3 vs 4 | one model, one prompt, 22 notices written by the same party | [evidence/llm](../evidence/llm/2026-12-19_gemma3-4b_P-001/) |
| P-002 | How do sending strategies perform on a simulated LoRa channel? | Simulation, 1,680 runs | ede6042 → 14:26 UTC | SF12 delivered least (12–45 %, airtime overload). SF7/SF9 direct sending with retries: 90–100 % in the village (one exception: 69 %). Flooding helps spread areas (11 % → 88 %) at 30–100 × the transmissions. Receipts and the help point's duty cycle are the bottleneck | no terrain, mobility or energy; path-loss model not calibrated | [evidence/sim/P-002](../evidence/sim/P-002/2026-12-19_run1/README.md) |
| P-003 | Are authority messages checked correctly against stored certificates? | Synthetic, 600 messages | d2eabb9 → 14:35 UTC | 0/300 false shown as verified; 300/300 genuine verified; certificate 120 B, revocation 81 B | attacks and verifier written by the same party; consistency check, not security evidence | [evidence/trust/P-003](../evidence/trust/P-003/2026-12-19_run1/README.md) |
| P-004 | Do businesses as relay stations help? | Simulation, 4,680 runs | 6dffd78 → 14:43 UTC | **Negative under the registered bar.** Up to +70 points delivery where households lack links, but receipts fell by up to 72 points and businesses' own delivery by up to 76 | the bar (improve in every cell) was strict | [evidence/sim/P-004](../evidence/sim/P-004/2026-12-19_run1/README.md) |
| P-005 | Do selective relays or a separate business channel fix P-004? | Simulation, 6,120 runs | 240e248 → 14:50 UTC | Forward-all: 0/24. Selective (E, F90) and separate channel (F): 7/24 each, all at SF7 (spread area SF7: 11 % → 80 %). At SF9/SF12 receipts still fell by up to 12 points | the two channels in F were not simulated together | [evidence/sim/P-005](../evidence/sim/P-005/2026-12-19_run1/README.md) |
| P-006 | 434 MHz and MeshCore-style roles | — | reserved | not started | | |
| P-007 | Can the signed capsule travel as a QR code? | Simulation with synthetic images, 15,360 decodes | b77a489 → 17:28 UTC | QR version 5–10 at level M (22.5–32.5 mm). **No setting met the robustness rule.** 0 false verifications | damage levels not calibrated; no phones or prints | [evidence/sim/P-007](../evidence/sim/P-007/2026-12-19_run1/README.md) |
| P-008 | Can the capsule travel as sound through broadcast audio coding? | Simulation, 4,320 decodes | 8fa6d70 → 17:34 UTC | One-frame messages: 3–5 s, through MP2 and AAC. Two-frame message fragile. 0 false verifications; one wrong decode caught by the signature | no HE-AAC (DAB+), radio, loudspeaker or microphone | [evidence/sim/P-008](../evidence/sim/P-008/2026-12-19_run1/README.md) |
| P-009 | Does an adaptive spreading factor per household remove the need to choose one? | Simulation, 600 runs | a4e84f5 → 720749a (95 s later) → 6a119ad | **No (registered verdict).** Matched the best fixed SF in 11 of 12 cells, beat it in 3. Where it failed, delivery rose but receipts fell: the help point spent its 1 % duty cycle on receipts | full SF orthogonality and perfect link knowledge assumed (optimistic) | [evidence/sim/P-009](../evidence/sim/P-009/2026-12-19_run1/README.md) |
| P-010 | Do collective signed receipts help, and does it scale to 1,000 households? | Simulation, 1,440 primary runs, 30 seeds, paired 95 % intervals | 9ee8543 → 911eea7 (64 s later) → 127c43c | Collective receipts helped in 16 of 24 comparisons (up to +48 points in receipts) and never cost delivery. **No strategy held at 1,000 households**: best 87.4 % delivered, 64.2 % confirmed. Delivered ≠ confirmed | power setting P1 only; same model assumptions as P-009; known in LoRaWAN literature (Van den Abeele 2017; Yapar 2019) | [evidence/sim/P-010](../evidence/sim/P-010/2026-12-19_run1/README.md) |
| P-014 | HF/NVIS between help points from public WSPR spots | Observational data analysis | — | **Held back** (PR #35): method, date and data rights are being checked | see [REGISTER.md](protocols/REGISTER.md) | not integrated |
| P-016 | Notice assistant v2: do improved rules avoid harmful instructions on a locked test set? | Rule systems on 160 generated notices (locked) | abbe47c → 418c531 (6 min later) → run 19 Dec 22:56 UTC | Misleading instructions: S0 18, S1 0. Fully correct: 58 vs 112, but S1 only 36 of 80 on held-out phrasings. 4 gold labels found wrong after the run (set v2 unchanged; corrected set v2.1: S1 116 of 160) | notices written by code from the same AI-assisted party; model systems (S2, S3, S4m) pending | [evidence/eval2](../evidence/eval2/README.md) |
| P-017 | Do several help points per 1,000 households remove the P-010 limit, and for whom? | Simulation, 1,080 runs | 4e2ad66 → 648891f (1 min) → d19cec8 | Dense area (D1), 4 help points: 99.8 % delivery, 98.9 % receipts. Scattered area (D3): 1 help point 19 %, 9 help points 94 %. H2b (equity gap shrinks) **not supported** because of a floor effect in the measure | each help point on its own channel (optimistic); ideal placement; no terrain | [evidence/sim/P-017](../evidence/sim/P-017/2026-12-20_run1/README.md) |
| P-018 | Can people with different access needs understand and act on a PAI answer? | **Draft user-study protocol, not run** | 56cc66f | none: no participant recruited | needs ethics review, consent and data protection first | [protocol](protocols/P-018_accessibility_multimodal.md) |
| P-019 | Are the notice rules robust to new phrasings, English, OCR noise and injected instructions? | Rule systems on 336 generated notices (locked v3; published as v3.1 with fictive numbers, identical scores) | e5ea145 → 2e58355 (6 min) → run 08:46 UTC | S1b: 252 of 336 fully correct, 0 harmful; held-out families 50 % (at the threshold); **more false scam alarms** (51 vs 34); on the P-016 set S1b = S1 (112 of 160). S0 followed injected instructions in 13 of 17 | same party wrote generator, families and candidate; wide family-cluster intervals (e.g. 56.9–92.8 %) | [evidence/eval3](../evidence/eval3/README.md) |
| P-020 | Shared channel, failed and false help points, uneven demand, 24 h to 7 days | Simulation, 1,440 runs, 20 seeds | 3d118cf → 719f9b3 (4 min) → dd1a646 | D1, 4 help points: one shared channel costs 0.8 points of delivery; receipts stay at 95 %; 50 % failed help points cost 4.4 points. **Sparse area (D2): 4 help points give 78–84 % delivery**, so "4 per 1,000 households" is not a general rule. One unauthenticated false help point captures on average 6–12 % of households (at most 17 %) | propagation, energy and failure rates are assumptions; no Danish measurement | [evidence/sim/P-020](../evidence/sim/P-020/2026-12-20_run1/README.md) |

Supporting work, not a protocol: an exploratory offline identity proof of concept (selective disclosure, signed status lists, Ed25519 and ML-DSA; a hybrid presentation is 2,756 B, 12 LoRa frames, against 336 B for Ed25519 alone; not audited, timings from a server, not a phone) in [evidence/trust/2026-12-20_offline_id_poc](../evidence/trust/2026-12-20_offline_id_poc/README.md); a compute budget model for the local-AI programme in [research/compute](../research/compute/README.md). Capsule format S1 (85 B signed, 133 B encrypted, 26 tests, published test vectors) in [connect/capsule](../connect/capsule/README.md); simulator v0.1–0.3 (55 tests) in [simulator/](../simulator/); demonstrator (15 tests) in [demo/](../demo/).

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
- P-009: adaptive SF did not remove the need to choose (registered verdict: no).
- P-010: no strategy held at 1,000 households with one help point.
- P-016: the improved rules were fully correct on fewer than half of the held-out phrasings; 4 gold labels in the locked set were wrong.
- P-017: the registered equity hypothesis H2b was not supported (the gap measure fails near the floor).
- P-019: the new candidate raised more false scam alarms than the old rules, and its gains did not carry over to the P-016 set.
- P-020: in the sparse area, four help points were not enough; a false help point captured up to 17 % of households.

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
| Run the local model and hybrid systems of P-016 and P-019 (S2, S3, S3b, S4m) on the project lead's PC | P-016/P-019 rule results generalise poorly | the project lead's PC; no new download needed for gemma3:4b |
| Independent notice set ([issue #7](https://github.com/hanshenrikkopp/PAI-Mozilla-Public/issues/7)) and further local models ([issue #6](https://github.com/hanshenrikkopp/PAI-Mozilla-Public/issues/6)) | R1: P-001 used sets written by the same party | other authors; GPU time |
| Accessibility review of the assistant's explanations ([issue #8](https://github.com/hanshenrikkopp/PAI-Mozilla-Public/issues/8)) | R5 | an accessibility expert |
| Bench test of QR and sound with real phones, an HE-AAC encoder and a radio | P-007/P-008 were synthetic | phones, a DAB+ or FM chain; no purchase made |
| P-006: 434 MHz licence-free channels and MeshCore-style roles | LR-002 | simulation first |
| Separate relay channel and k ≥ 2 acknowledgements before suppressing a relay (adaptive SF and batched receipts done in P-009/P-010) | P-002 and P-005 bottlenecks; LR-001 | simulation |
| More help points per 1,000 households, imperfect SF orthogonality, and terrain | P-010 found one help point is the limit at 1,000 households; P-009/P-010 assumed full orthogonality | simulation; open Danish terrain data |
| TESLA-style authentication with a post-quantum root signature | LR-001 | specification, then simulation |
| Digital identity and data protection research | named in the LOI; only an exploratory proof of concept so far (credentials, status lists, PQ sizes) | a registered protocol, recovery and revocation design, an independent cryptography review |
| Co-design and comprehension studies with older people and disabled people | R1, R3, R5 | ethics approval, consent procedure, partners |
| Independent reproduction and review | R6 | an outside reviewer |
