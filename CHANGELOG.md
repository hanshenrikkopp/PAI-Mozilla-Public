# Changelog

## Unreleased
- [RESEARCH_STANDARDS.md](RESEARCH_STANDARDS.md) and a README section on research integrity: the external sources PAI measures itself against, with versions and checksums, what is missing, and a closing check for every change. No result, data or code changes.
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
- Research-readiness quality report (19 December 2026), a one-page research dashboard, a fellowship-resources page, and `tools/reproduce_connect.py`, which re-runs the PAI Connect experiments against the published evidence (also in CI).
- README, reviewer tour, related work, threat model, security policy and AI-use statement brought up to date with the PAI Connect work; "pre-registered" replaced by a precise description of how protocols were registered.
- Protocol P-009 (adaptive spreading factor per household), run 1 with 600 runs: matches the best fixed SF in 11 of 12 cells but moves the bottleneck to the help point's receipts.
- Protocol P-010 (collective signed receipts and 100–1,000 households, 30 seeds with confidence intervals), run 1 with 1,440 runs: collective receipts raise receipts by up to 48 points; no strategy holds at 1,000 households with one help point.

- Local integration review of #29–#34: protocol register, draft fellowship scope (research prototype versus long-term product), dated correction notes on P-007 to P-010 (original text kept), P-009 and P-010 added to `tools/reproduce_connect.py`, related work on aggregated LoRaWAN acknowledgements, and README, dashboard and reviewer tour updated.
- Notice assistant evaluations P-016 (v2) and P-019 (v3) with locked generated test sets and harm measures; offline browser demonstrator; draft user-study protocol P-018.
- Protocols P-017 (several help points and equity) and P-020 (shared channel, failed and false help points, duration), run 1 each.
- Exploratory offline identity proof of concept and a compute budget model for the local-AI programme.
- `tools/reproduce_assistant.py`, `cryptography` pinned for the identity PoC, byte-exact notice sets on Windows, and new CI steps; data statement corrected.
- `tools/check_tables.py`: recomputes 25 of the 33 published result tables of nine experiments from the raw runs without project code, and requires the published numbers of runs, configurations, tables, rows and values. The self-test removes every table and one row of every table in turn; also in CI.
- `tools/check_exit_codes.py` and a planted failure in CI: the CI commands must fail on a damaged copy of the repository.
- `tools/reproduce_assistant.py` now also fails when a published file is no longer produced, and the JavaScript parity test when notices are missing.
- [docs/CHECKS.md](docs/CHECKS.md): which checks are automatic and what still needs people, measurements or external review.
- CI steps use bash on all systems, so a failing command in a multi-line step can no longer be hidden on Windows. Two notice-set tests now pass on Windows (line ends only; locked files unchanged).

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
