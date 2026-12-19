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

## Known limitations of the work recorded above
- All test sets and the rules baseline were written by the same party (the project lead working with an AI assistant). No set is independent.
- All tests are internal; no external review has taken place.
- See [AI_USE.md](AI_USE.md) for how AI tools were used.
