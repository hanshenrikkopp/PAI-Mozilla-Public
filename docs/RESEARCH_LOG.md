# Research log

A dated record of what was done in this repository, why, and where the evidence is. Entries are added, not rewritten; corrections are made as new entries. Times are UTC unless stated. Commit hashes refer to this repository.

Status labels: **[done]** carried out and verified as stated; **[planned]** decided but not yet carried out; **[deviation]** a departure from an earlier plan, with the reason.

## 2026-12-17: Research preview 0.2
- **[done]** Published the research plan, layered research model and a synthetic demonstrator with 15 tests (commits e138619 to b871302). Run record and hashes: `evidence/candidate-v0.2-run.md`.

## 2026-12-18: Letter of intent
- **[done]** Mozilla Fellowship 2027/2028 letter of intent submitted; receipt from the Mozilla Foundation dated 18 December 2026. The LOI cites this repository, "55/55 reproduced simulator tests" and "15/15 public demonstrator tests". The receipt is kept privately; it is not part of this repository.

## 2026-12-19: Review against the letter of intent
- **[done]** Reviewed the repository as an external reviewer would (commit b871302). Findings: no licence; the simulator behind "55/55" was not public; no AI-related code although an offline AI prototype is the main proposed deliverable. Re-ran the 15 demonstrator tests (15/15, Python 3.13.18, Linux); hashes of `demo/model.py` and `demo/test_model.py` matched the run record.
- **[done]** Licences added: Apache-2.0 for code, CC BY 4.0 for documentation (PR #1, merge e201826). Decision by the project lead.
- **[done]** README restructured around what exists and what does not; a table maps each number in the letter of intent to files in the repository (PR #1).
- **[done]** CI added: tests on Linux, macOS and Windows, Python 3.10–3.13 (PR #1).
- **[done]** Connect Simulator versions 0.1–0.3 published unchanged from the private research folder after a file review for personal data, credentials and machine paths (PR #2, merge 920cd44). Test counts 13 + 18 + 24 = 55. The original result files (written in December 2026 during development) are published unchanged in `evidence/simulator/`; `tools/reproduce_simulator.py` requires byte-identical JSON results. Reproduced on Linux before publication and in CI on all three operating systems.
- **[done]** Offline notice assistant added (PR #3, merge 8662065): a rules baseline, an optional local-model backend restricted to loopback, an evaluation script, and a development set of 12 synthetic notices. The rules were written with the development set in view.
- **[done]** Public threat model (PR #4, merge d051281).
- **[done]** Challenge set of 10 synthetic notices written after the rules and evaluated without changing the rules (PR #5, merge 1f3d42c). Result: 4 correct, 6 abstained, 0 confidently wrong; 2/5 scams caught; one missed scam (C08) where the reader is told to pay.
- **[done]** Public issues #6–#10 opened for open work.
- **[planned]** Evaluation of a real local language model under the pre-registered protocol [P-001](protocols/P-001_local_llm_evaluation.md), on the project lead's own computer. The protocol was committed before any model output was seen.
- **[done]** P-001 merged to main at 11:48 (PR #14, merge e61acf5), before any model output existed.
- **[done]** P-001 run 1, 11:55–11:58, on the project lead's computer (GTX 980 Ti 6 GB, Windows, Python 3.12.10, Ollama 0.40.24). Model `gemma3:4b`, Q4_K_M, digest `68ceab7e…38df7`, chosen before the first run. Code at e61acf5; `assistant/` byte-identical to 1f3d42c. All four runs exited 0. Result under §5: the model is worse than the rules baseline on both sets. It gave 6 and 2 confidently wrong answers against 0 and 0, and 3 and 3 fully correct against 11 and 4. Record: [evidence/llm/2026-12-19_gemma3-4b_P-001](../evidence/llm/2026-12-19_gemma3-4b_P-001/).
- **[done]** P-001 run 2 (repeat, model only), 11:58–12:00. Same outcome on all 22 notices, and the scored fields are identical. The unscored free text differs for N06 and C07.
- **[done]** Rules results cross-checked independently on Linux (Python 3.13.18, fresh clone at e61acf5): the JSON is identical to the files from the Windows run. Summaries recounted from the per-notice rows. Nvidia-smi process table removed before publication (unrelated desktop applications); no other evidence file edited.
- **[deviation]** None from P-001. The run used commit e61acf5 instead of 1f3d42c, but the evaluated code is byte-identical. The hardware differs from an earlier internal plan (GTX 1070), but P-001 only required the hardware to be recorded.

- **[done]** PAI Connect concept 0.1 written ([connect/CONCEPT.md](connect/CONCEPT.md)). Scope: the project lead's five goals (C1–C5) turned into draft requirements, Danish radio limits, message-size and airtime calculations, the trust model for messages from authorities, open-source candidates and a test path. Regulatory figures were read from the primary sources on 19 December. The 869.40–869.65 MHz limit is confirmed at CEPT level but not yet in the Danish order. Licences of the candidate projects are not yet verified. Airtime figures are calculated with Semtech's AN1200.13 formula, not measured.
- **[planned]** Next steps: S1 compact capsule format with test vectors, S2 pre-registered protocol P-002 for a simulated radio channel, S3 trust simulation.
- **[done]** S1 draft: capsule format version 1 specified and implemented in [connect/capsule](../connect/capsule/README.md), with 26 tests (standard library only, about 2 seconds) and six deterministic capsule test vectors. Primitives (Ed25519, X25519, ChaCha20-Poly1305, HKDF-SHA-256) written in plain Python from the RFCs and checked against 40 published test vectors copied from `cryptography_vectors` 51.0.1 (Apache-2.0 OR BSD-3-Clause), and against pyca/cryptography 51.0.1 on random inputs (one CI job installs it). Results on Linux, Python 3.13.18: 26/26 with the cross-check and 25/25 plus one skip without it. Sizes: 85 bytes signed, 133 bytes signed and encrypted.
- **[deviation]** The concept draft counted 145 bytes for an encrypted capsule. The nonce is now derived from the per-message ephemeral key instead of sent, which gives 133 bytes. Reason and risk are stated in the capsule README.
- **[done]** One defect found by the tests before publication: the replay memory was pruned only after the age check, so an expired capsule left old entries in memory. Fixed by pruning first; the test that found it is kept.
- **[planned]** The reference primitives are slow and not constant-time and are for specification and tests only; a device must use an audited library. Open questions recorded in the README: metadata in clear text, clock source, persistent replay memory, post-quantum signatures, signed traffic on amateur bands.
- **[done]** Protocol [P-002](protocols/P-002_simulated_radio_channel.md) registered at 14:22 UTC (commit ede6042, pushed to branch `claude/connect-p002`) before any simulator code for it existed. Amendment 1 at 14:22 UTC (commit 50470c9), also before any code: the receiver sensitivities are taken from the SX1276 datasheet, Rev. 7, because they differ by 0.5–1.5 dB from the formula in the protocol, as §3 required.
- **[deviation]** During development of the simulator, one smoke run was looked at before the code was frozen, to find defects. It covered eight configurations: seed 1, D1, n = 3.5, P1, SF7 and SF12, all four strategies. It showed one defect: transmissions still held by the duty cycle at the end were not counted. That was fixed. No protocol parameter was changed. P-002 did not foresee a smoke run, so this is recorded as a deviation.
- **[done]** Simulator, the six checks required by P-002 §7 (all pass) and the grid runner were frozen at commit 1017055 at 14:25 UTC, before the grid was run.
- **[done]** P-002 run 1, 14:26–14:30 UTC, Linux, Python 3.13.18. There were 1,680 runs (1,440 primary and 240 sensitivity) and none failed. Record: [evidence/sim/P-002/2026-12-19_run1](../evidence/sim/P-002/2026-12-19_run1/README.md). All results below are from the model.
  - The slowest spreading factor (SF12) delivered the fewest messages: 12–45 % within 10 minutes. The channel was overloaded by airtime.
  - At SF7 and SF9, direct sending with retries reached 90–100 % in the village, except SF7 with P1 at n = 4.0 (69 %).
  - In the spread area with the weakest links, flooding with retries reached 88 %, against 11 % for direct sending, at roughly 30–100 times the number of transmissions.
  - Receipts and the help point's 1 % duty cycle were the main bottleneck.
  - Pre-registered comparisons as generated: flooding with retries was better at SF7, direct sending was better at SF12, and SF9 was mixed in the spread area.
- **[planned]** Design proposals that follow from the run, to be tested under a new protocol: batch receipts, more airtime or channels for help points, and flooding used only as a fallback.
- **[done]** Protocol [P-003](protocols/P-003_trust_in_authority_messages.md) registered at 14:33 UTC (commit d2eabb9), before any code for it existed.
- **[done]** P-003 amendment 1 at 14:33 UTC (commit 5ab7b9a), also before any code. It sets the expected result "not verified" for random byte changes (M3, M4) and fixes the certificate rules of the corpus.
- **[done]** Verifier and corpus generator frozen at commit 4ad350c (14:35 UTC). The section 5 checks pass.
- **[done]** P-003 run 1 at 14:35 UTC, Linux, Python 3.13.18, 600 messages. Record: [evidence/trust/P-003/2026-12-19_run1](../evidence/trust/P-003/2026-12-19_run1/README.md).
  - 0 of 300 false messages were shown as verified.
  - 300 of 300 genuine messages were shown as verified.
  - 600 of 600 results were as specified.
  - This is a consistency check of the logic against its own specification. The same party wrote attacks and verifier, so it is not evidence of security beyond the listed attacks.
  - Sizes: certificate 120 bytes, revocation 81 bytes. Both fit one LoRa packet.
- **[deviation]** After run 1, CI failed one of the section 5 checks on several jobs, Linux and Windows among them (seen on Python 3.10 and 3.11). The test harness ran `unittest` discovery on the capsule folder from inside another discovery, and those versions refused the folder as not importable. The check now imports the capsule tests directly. The verifier, the corpus and the results are unchanged. On the local Linux machine (Python 3.13.18) the check had passed before the run.
- **[done]** The project lead proposed two parallel layers, a citizen network and a business network. In that proposal, local businesses act as voluntary relay stations, which is also in the businesses' own preparedness interest. This is hypothesis R4 and layer 7, which were already in the research plan.
- **[done]** Protocol [P-004](protocols/P-004_enterprise_relays.md) registered at 14:42 UTC (commit 6dffd78), before any code for it existed. The code was frozen at commit b858a6c at 14:43 UTC. The section 5 checks pass, including an exact reproduction of P-002.
- **[done]** P-004 run 1 at 14:43 UTC: 4,680 runs on Linux, Python 3.13.18. Record: [evidence/sim/P-004/2026-12-19_run1](../evidence/sim/P-004/2026-12-19_run1/README.md).
  - Pre-registered verdict: no combination met the bar of improvement in every cell. Every combination cost the businesses' own traffic.
  - Relays raised delivery by up to 70 points where households lacked direct links.
  - Forwarding everything cut receipts by at least 5 points in 100 of 144 cells, by up to 72 points.
  - Sharing one channel cut the businesses' own delivery by up to 76 points, even without forwarding.
- **[done]** Protocol [P-005](protocols/P-005_selective_relays_separate_layers.md) registered at 14:49 UTC (commit 240e248), before any code for it existed. It tests selective relaying (E, F90) and a separate business channel (F) against direct sending (A) and forwarding everything (D). The code was frozen at commit 2895222 at 14:50 UTC. The section 5 checks pass.
- **[lesson]** The P-004 bar (improve in every cell) could not be met where direct sending already delivered close to 100 %. P-005 therefore uses two rules fixed in advance: do no harm in every cell, and help where A delivers below 80 %. The P-004 verdict stands as it was registered.
- **[done]** P-005 run 1 at 14:50 UTC: 6,120 runs on Linux, Python 3.13.18. Record: [evidence/sim/P-005/2026-12-19_run1](../evidence/sim/P-005/2026-12-19_run1/README.md).
  - Pre-registered verdicts: D met the design goal in 0 of 24 combinations; E, F and F90 each met it in 7 of 24, all at SF7.
  - Selective relaying kept the delivery gain (spread area, SF7: 11 % to 80 %) and removed the receipt loss seen in P-004 at SF7.
  - At SF9 and SF12, selective relaying still cut receipts by up to 12 points, so it failed "do no harm".
  - Business own delivery in F comes from P-004 scenario B; the two channels were not simulated together.
- **[planned]** Next protocol candidates: adaptive SF, a separate relay channel, batched receipts and help-point capacity.
- **[done]** Literature review protocol [LR-001](literature/LR-001_protocol.md) registered (commit b5d4a2d) before the searches, at the project lead's request.
- **[done]** [LR-001 review](literature/LR-001_review.md): 30 references checked, 22 read in full. Main lessons: P-005's selective relay belongs to the counter-based suppression and Trickle family (Ni et al. 1999; RFC 6206), which is now cited; a post-quantum path for authority messages exists through TESLA-style hash chains with a rarely sent root signature (as in Galileo OSNMA); a valid signature does not by itself create trust; P-002 to P-005 ignore energy and mobility.
- **[done]** Mapping protocol [LR-002](literature/LR-002_protocol.md) registered (commit d2faf9b) before the mapping, at the project lead's request. Energy, power and mobility are out of scope by his priority.
- **[done]** [LR-002 mapping](literature/LR-002_pathways.md) of seven pathway groups, with a recommended combination and next tests. Main points:
  - Danish authorities already have three one-way pathways: sirens, S!RENEN and DR/TV 2 emergency messages (BEK 975/2020 as amended by BEK 1343/2025).
  - BEK 499/2026 Bilag 5 punkt 15 allows licence-free data at up to 500 mW on three channels near 434 MHz.
  - The 869.4–869.65 MHz band that Meshtastic uses in Europe is not named in BEK 499/2026 Bilag 5. Its Danish status is still open.
  - iOS 26 supports Wi-Fi Aware, so phone-to-phone links across platforms are now possible.
  - Pixel satellite SOS works in Denmark. Apple's does not. Galileo EWSS has no start date.
  - The Reticulum reference implementation's licence restricts use, so it is not open source in the usual sense.
- **[lesson]** Retsinformation's PDF addresses (`/eli/lta/<year>/<no>/pdf`) can be read by the fetch tool, although the HTML pages cannot. Earlier notes that legal texts were unreachable should be revisited.
- **[done]** Draft [UI requirements](connect/UI_REQUIREMENTS.md) U1–U16, tied to C1–C5, WCAG 2.2, EN 301 549, the easy-to-read rules and the register's accessibility section. The design direction comes from eight AI-generated concept images that the project lead shared. They are recorded as illustrations only, not as evidence of user testing. No requirement has been tested with users.
- **[decision]** Project name fixed by the project lead on 19 December 2026: PAI stands for *Personal Accessibility Initiative*. The repository already used this name throughout; the Danish summary and the reviewer tour now spell it out. Internal material that says "Personal AI" (the source register and the concept images; other internal files not checked) is outside this repository and is to be corrected by the project lead.
- **[done]** Protocol [LR-003](literature/LR-003_protocol.md) registered (commit 6c63829) before the searches, at the project lead's request for a broad, cross-disciplinary search for existing solutions.
- **[done]** [LR-003 review](literature/LR-003_solutions.md): 20 technologies from the register (licence, maturity, older-user suitability, what to reuse, contradictions) and 11 solutions from neighbouring fields. Main lessons:
  - Berlin's Katastrophenschutz-Leuchttürme already tested a two-level help-point model in which citizens use a local Wi-Fi page in any browser.
  - Ukraine's Points of Invincibility show that a help point needs two monitored backhauls.
  - The Protective Action Decision Model supports showing confirmation from several sources.
  - Meshtastic trusts the first key it sees and accepts unsigned packets by default, so PAI must verify capsules itself.
  - Apple's Multipeer Connectivity stops in the background.
- **[done]** Research APIs tested: OpenAlex, Crossref, Europe PMC, E-utilities, arXiv and GitHub search work; eleven others were blocked by the environment's network policy until the project lead allowed them the same day (all now answer; Semantic Scholar is rate-limited without a key), and two need keys. Link status is recorded in [SOURCE_STATUS.md](literature/SOURCE_STATUS.md).
- **[done]** Draft [ENTERPRISE_LAYER.md](connect/ENTERPRISE_LAYER.md) written. It covers what businesses would contribute and what they would get, and how NIS2 Art. 21(2)(c) and (j), the Danish NIS 2-loven and CER-loven, and beredskabsloven § 28 relate to business relay stations. Source status per rule:
  - NIS2 wording: read in a reproduction of the Official Journal.
  - NIS 2-loven: title and number only.
  - CER-loven § 6, beredskabsloven § 28 and the GDPR assessment: from LexBot, not yet checked on Retsinformation.
  - Costs: not estimated.
- **[done]** Draft decision paper (Danish) for politicians and authorities on citizens' crisis communication: [policy/BESLUTNINGSOPLAEG_KRISEKOMMUNIKATION.md](policy/BESLUTNINGSOPLAEG_KRISEKOMMUNIKATION.md). It separates current law, what can be permitted today, and proposed changes (F1–F6). Sources were read on 19 December. A legal review is still needed before the paper is sent anywhere.
- **[registered]** Protocol [P-007](protocols/P-007_capsule_as_qr.md): the signed capsule as a QR code (test T1 from LR-002, software part). It measures QR size for four PAI messages with binary and Base45 encoding, and verified-read rates under blur, noise, occlusion and low resolution at four error-correction levels (15,360 decode attempts with zxing-cpp). Registered before any code was written. The bench part with real phones comes later.
- **[done]** P-007 run 1 ([evidence](../evidence/sim/P-007/2026-12-19_run1/README.md)), with code frozen in `ecc8205` and 15,360 decode attempts.
  - All PAI messages fit in QR version 5–10 at level M, which is 22.5–32.5 mm wide printed at 0.5 mm per module. Binary and Base45 gave the same size.
  - No setting met the pre-registered robustness rule. Noise at σ = 80 per pixel defeated every setting, and 4–8 % occlusion fell below 95 %.
  - **0 false verifications.** Damaged symbols were read exactly or not at all.
  - The damage levels were not calibrated. The bench test with phones is needed.
- **[registered]** Protocol [P-008](protocols/P-008_capsule_over_sound.md): the signed capsule as data over sound (ggwave) through broadcast audio coding (MP2 as in DAB, AAC-LC as a stand-in for DAB+, Opus) with added noise; 4,320 decode attempts. Registered before any code was written. During setup, ggwave was seen to cut input longer than 140 bytes without an error; the protocol adds a guard and splits M3 in two.
- **[done]** P-008 amendment 1, made before the grid was run: ggwave's Normal protocol does not decode the first half of M3, even on clean audio. A 0.5 s sender pre-roll was added, and check 1 now records the failure.
- **[done]** P-008 run 1 ([evidence](../evidence/sim/P-008/2026-12-19_run1/README.md)), with code frozen in `8f3bbbf` and 4,320 decode attempts.
  - Single-frame messages (status capsules and revocation) took 3–5 s with Fastest and came through MP2 and AAC at broadcast bit rates.
  - The two-frame authority bundle failed at MP2-96, MP2-64 and AAC-32.
  - **0 false verifications.** One decode returned a spurious payload, and the signature check caught it.
  - HE-AAC (DAB+), a real radio and a microphone path are not yet tested.

## Known limitations of the work recorded above
- All test sets and the rules baseline were written by the same party (the project lead working with an AI assistant). No set is independent.
- All tests are internal; no external review has taken place.
- See [AI_USE.md](AI_USE.md) for how AI tools were used.
