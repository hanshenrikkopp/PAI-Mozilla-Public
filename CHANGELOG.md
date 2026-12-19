# Changelog

## Unreleased
- PAI Connect step S1: compact signed capsule format version 1 (`connect/capsule/`), reference primitives in plain Python checked against published test vectors and pyca/cryptography, 26 tests, capsule test vectors, and a CI step.
- PAI Connect step S2: pre-registered protocol P-002, a deterministic LoRa channel simulator with the six required checks, and run 1 (1,680 runs) with published results; CI re-runs a sample.
- PAI Connect step S3: pre-registered protocol P-003, role certificates (120 bytes) and revocations (81 bytes), a verifier, and run 1 on 600 generated messages.
- Hypothesis R4 in simulation: pre-registered protocol P-004 (business relay stations, scenarios A–D), run 1 with 4,680 runs; naive forwarding on one shared channel did not meet the bar.
- Protocol P-005 (selective relays and a separate business channel), run 1 with 6,120 runs; selective relaying met the pre-registered design goal in 7 of 24 combinations, all at SF7.
- Literature review LR-001 (registered protocol and review) on crisis communication without networks, LoRa capacity, relaying, authenticated alerts, post-quantum options and older adults.
- Mapping LR-002 (registered protocol and mapping) of communication pathways without internet or mobile networks, with a recommended combination and next tests.
- Draft user-interface requirements U1–U16 for PAI Connect, tied to goals C1–C5 and accessibility standards.
- Review LR-003 of existing technologies and solutions from neighbouring fields, with a source verification status file.
- Protocol P-007 (signed capsule as a QR code, test T1 software part), Base45 (RFC 9285) and run 1 with 15,360 decode attempts: all messages fit in QR version 5–10 at level M, no setting met the pre-registered robustness rule, and there were 0 false verifications.
- Protocol P-008 (signed capsule as data over sound through broadcast audio coding, test T2), with amendment 1 and run 1 of 4,320 decode attempts: single-frame messages survive MP2 and AAC at broadcast bit rates, the two-frame authority bundle is fragile, and there were 0 false verifications.

## 0.3 (19 December 2026)
- Open licences: Apache-2.0 for code, CC BY 4.0 for documentation.
- Communication simulator versions 0.1–0.3 published (55 tests), with a script that reproduces the recorded results exactly; checked in CI on Linux, macOS and Windows.
- Offline notice assistant: rules baseline, optional local-model backend restricted to the local machine, evaluation on a development set and a harder challenge set.
- Public threat model, related work, roadmap, reviewer tour, plain-language Danish summary.
- Contribution guide, code of conduct, security policy, citation file and issue templates.
- Research log, pre-registered evaluation protocol P-001, data statement and AI-use statement.
- First local language model evaluation under P-001 (gemma3:4b): worse than the rules baseline on both sets; all runs, raw output and hashes in `evidence/llm/`.

## 0.2 (17 December 2026)
- Public research preview: research plan, layered research model and a synthetic demonstrator with 15 tests.
