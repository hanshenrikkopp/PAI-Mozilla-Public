# Personal Accessibility Initiative (PAI)

**Digital agency, accessible offline AI and communication resilience**

[![tests](https://github.com/hanshenrikkopp/PAI-Mozilla-Public/actions/workflows/tests.yml/badge.svg)](https://github.com/hanshenrikkopp/PAI-Mozilla-Public/actions/workflows/tests.yml)
Code: [Apache-2.0](LICENSE) · Documentation: [CC BY 4.0](LICENSE-docs) · Stage: early research preview

PAI is an independent research initiative from Denmark. It asks one question: can locally executed, accessible AI and alternative communication paths help people keep control of their digital lives, including when internet or mobile networks fail, without creating new dependencies on central services? The focus is on people who are most easily left behind: older people, people with disabilities, and people with limited money or digital skills.

**Reviewing this project? Start with the [five-minute reviewer tour](docs/REVIEWER_TOUR.md)** and the one-page [research dashboard](docs/RESEARCH_DASHBOARD.md). · [Latest quality report](docs/QA_REPORT_2026-12-19.md) · [Kort resumé på letlæst dansk](docs/RESUME_DA.md)

## Research checkpoint — 1 January 2027

PAI is developing a personal digital safety and preparedness approach for everyday life and disrupted connectivity. The research priorities remain digital self-determination, universal accessibility and privacy: help people understand important information, make their own decisions and stay in contact where a working communication path is available. AI supports rather than replaces human judgment or authenticates information by itself.

Three complementary questions guide the next stage:

- Can accessible, local-first assistance help people identify uncertainty and take appropriate next steps, with or without internet access?
- Can bounded safety checks, explicit human control and carefully evaluated adaptation support that assistance without introducing unacceptable new risks?
- Can alternative communication paths preserve contact during disruptions using existing equipment where feasible, with a clear distinction between transmission, technical receipt and a human response?

The existing public notice-assistant and simulated communication results remain the evidence base for this repository. Further internal development tests have identified both promising directions and unresolved safety limitations. They are not independent validation or evidence of readiness for real personal data, an emergency deployment or physical network coverage. Future work will compare simple deterministic baselines with local AI, test failure and recovery, and evaluate accessibility and outcomes with affected communities when ethical and feasible. No new experimental data, implementation details or private project materials are released in this checkpoint.

Related work includes [CaMeL (2025)](https://arxiv.org/abs/2503.18813) on agent security, [AgentDojo (2024)](https://arxiv.org/abs/2406.13352) on adversarial evaluation, and [Briar](https://www.briarproject.org/how-it-works/) on decentralised communication. These demonstrate that individual research directions have precedents; PAI makes no claim to being the first or to having proven superiority.

## Research checkpoint — 29 December 2026

The published work remains an early research preview. The current public evidence and results are unchanged. Work continues on methodological verification, reproducibility and prototype planning. Results from internal research will be admitted to the public repository only after evidence, scope and rights checks. No independent expert review, physical radio validation or study with people is documented.

## What exists today, and what does not

| Area | In this repository today | Not yet done |
|---|---|---|
| Research design | Research questions R1–R6, evaluation criteria and a 12-month plan ([docs/RESEARCH_PLAN.md](docs/RESEARCH_PLAN.md)); a seven-layer research model ([docs/LAYER_MODEL.md](docs/LAYER_MODEL.md)) | Ethics approval and a run of the participant protocol (a draft user-study protocol, [P-018](docs/protocols/P-018_accessibility_multimodal.md), exists; no participant has been recruited) |
| Demonstrator | A small, deterministic Python model of message acceptance, relay authorisation and delivery states, with 15 tests ([demo/](demo/)) | Real cryptography, real networking, radio, physical devices |
| Communication simulator | A deterministic model of delayed, relayed delivery with separate delivery and receipt states; three versions with 55 tests ([simulator/](simulator/)) | Physical range, transmission time, energy, real devices |
| Offline assistant | An offline rules baseline that explains 12 synthetic Danish notices in plain language and flags scams, an optional local-AI backend that only talks to the local machine, and an evaluation script ([assistant/](assistant/)) | One small local model (gemma3:4b) evaluated under a protocol committed before the run: it was confidently wrong more often than the rules (6 vs 0 and 2 vs 0), see [evidence/llm/](evidence/llm/). Two larger rule evaluations on generated notice sets ([P-016](evidence/eval2/README.md), [P-019](evidence/eval3/README.md)): improved rules gave 0 harmful instructions, but were fully correct on only about half of the phrasings their author had not seen, and raised more false scam alarms. Model-based systems are written but not yet run. An offline browser demonstrator ([assistant/demo](assistant/demo/README.md)) has passed automated checks only. No independent or real notice set; no user testing. The offline AI prototype is the main proposed fellowship deliverable |
| PAI Connect (long-term research direction) | A signed crisis-message format with test vectors ([connect/capsule](connect/capsule/README.md)); trust in authority messages checked against stored certificates (P-003: 0 of 300 false messages shown as verified); seven radio-channel simulations (P-002, P-004, P-005, P-009, P-010, P-017, P-020) including negative results for naive business relays, a capacity limit at 1,000 households with one help point, and how several help points, a shared channel and failed or false help points change that; the message as a QR code (P-007) and as sound through broadcast audio coding (P-008); an exploratory proof of concept for offline identity credentials with post-quantum signatures ([evidence/trust](evidence/trust/2026-12-20_offline_id_poc/README.md)); three literature reviews; draft user-interface requirements. All results are from simulation or synthetic data; see the [dashboard](docs/RESEARCH_DASHBOARD.md) | Any physical radio, phone or field test; calibration of the simulations; independent security review |
| Users | Nothing yet | Participatory design and accessibility testing with real users |
| Independent review | Nothing yet. All tests are internal, and most code, tests and reviews were written with AI assistants ([AI use](docs/AI_USE.md)) | Independent reproduction and review |

This is a research preview. It is not a product, not an emergency tool and not an independently validated system. It complements official warning systems and emergency services and does not replace them.

## Research integrity

> **Trust must be the result of critical verification — never a prerequisite for it.**
> Tillid skal være resultatet af kritisk efterprøvning – aldrig en forudsætning for den.

PAI measures its research against the Danish Code of Conduct for Research Integrity (2026), the ERA Living Guidelines on generative AI in research (October 2026), and NASA's standard and handbook for models and simulations (7009B). PAI uses them voluntarily. It is not certified, approved by or affiliated with any of the organisations behind them, and does not claim full compliance. No result has been independently validated.

[RESEARCH_STANDARDS.md](RESEARCH_STANDARDS.md) lists the versions, what PAI does today, what is missing, and the closing check that every change gets.

## Try it in two minutes

Requires Python 3.10 or newer and nothing else. From the repository root:

```sh
python -m unittest discover -s demo -v
python demo/model.py
python tools/reproduce_simulator.py
python assistant/explain.py --example N06
python tools/reproduce_connect.py        # re-runs samples of the PAI Connect experiments (about 2 minutes)
python tools/reproduce_assistant.py      # re-runs the notice-assistant evaluations P-016 and P-019 (seconds)
python tools/check_tables.py             # recomputes the published simulation tables from the raw runs (seconds)
```

The tests run automatically on Linux, macOS and Windows on every change (see the badge above). [docs/CHECKS.md](docs/CHECKS.md) lists what they show and what still needs people, measurements or external review. The demo prints a synthetic practice notice and two route states. "Route available" and "delivered" are deliberately kept as different states.

## How the numbers in our application map to this repository

| Statement | Where to check it | Status |
|---|---|---|
| 15/15 public demonstrator tests | [demo/test_model.py](demo/test_model.py), run log and hashes in [evidence/candidate-v0.2-run.md](evidence/candidate-v0.2-run.md), per-test register in [evidence/candidate-v0.2-register.csv](evidence/candidate-v0.2-register.csv), and the CI badge | Reproducible from this repository |
| 55/55 reproduced simulator tests | [simulator/](simulator/): 13 + 18 + 24 tests in versions 0.1–0.3; run `python tools/reproduce_simulator.py`; recorded results in [evidence/simulator/](evidence/simulator/) | Reproducible from this repository, and checked in CI against the recorded results |

**Timing.** The letter of intent was submitted on 18 December 2026. At that moment this repository contained the research plan and the 15-test demonstrator only. The simulator behind "55/55" was published unchanged, with its original result files, on 19 December (see the [research log](docs/RESEARCH_LOG.md)). Everything else listed above was added after the letter of intent, mostly on 19 December, with AI coding assistants under the project lead's direction.

We report negative and blocked results alongside passing ones. Passing tests show that the model behaves as specified. They say nothing about real-world security, accessibility or performance.

## Fellowship deliverable and long-term vision

The letter of intent describes one 12-month project: a standalone offline AI prototype addressing accessibility, identity, data protection and alternative communication pathways. [docs/FELLOWSHIP_SCOPE.md](docs/FELLOWSHIP_SCOPE.md) splits each of these four areas into what exists today, what a **research prototype** within the fellowship would cover, and what a **long-term product** would need (not promised). That page is a draft and not yet approved by the project lead.

*Correction, 19 December 2026:* earlier versions of this section said that PAI Connect as a whole was outside the proposed deliverable. That was narrower than the letter of intent, which names alternative communication pathways as a central research objective. The full PAI Connect network (help points, business relays, radio at scale) remains a long-term direction; only receiving and checking a signed message offline by a no-network path belongs to the research prototype.

**Delivered is not confirmed.** In every PAI Connect simulation, "delivered" (the help point received a household's status) and "confirmed" (the household received a receipt) are measured separately. At 1,000 households (P-010) at most about 73 % of delivered households also got a receipt. With four help points per 1,000 households the gap closes in the dense model area (P-017, P-020), but not in the sparse one, and only under the model's assumptions.

## Repository map

- [docs/RESEARCH_RATIONALE.md](docs/RESEARCH_RATIONALE.md): background and research rationale
- [docs/RESEARCH_PLAN.md](docs/RESEARCH_PLAN.md): research questions, evaluation criteria and proposed milestones
- [docs/LAYER_MODEL.md](docs/LAYER_MODEL.md): people-first layered research model
- [docs/RELATED_WORK.md](docs/RELATED_WORK.md): existing work PAI builds on and compares against
- [docs/literature/LR-001_review.md](docs/literature/LR-001_review.md): structured literature review for PAI Connect (protocol LR-001)
- [docs/literature/LR-002_pathways.md](docs/literature/LR-002_pathways.md): mapping of communication pathways when the internet and mobile networks are down (protocol LR-002)
- [docs/literature/LR-003_solutions.md](docs/literature/LR-003_solutions.md): existing technologies and solutions from neighbouring fields that PAI can reuse or learn from (protocol LR-003)
- [docs/connect/UI_REQUIREMENTS.md](docs/connect/UI_REQUIREMENTS.md): draft user-interface requirements for PAI Connect (untested)
- [docs/THREAT_MODEL.md](docs/THREAT_MODEL.md): what the preview protects against, and what it does not
- [docs/connect/CONCEPT.md](docs/connect/CONCEPT.md): PAI Connect, the long-term communication research direction (concept, limits and test path; see [FELLOWSHIP_SCOPE.md](docs/FELLOWSHIP_SCOPE.md) for what belongs to the research prototype)
- [connect/capsule](connect/capsule/README.md): PAI Connect step S1, a signed crisis message of 85 bytes (133 encrypted) with reference code, published test vectors and 26 tests
- [connect/sim](connect/sim/README.md): PAI Connect step S2, a simulated LoRa channel under protocol P-002; results in [evidence/sim/P-002](evidence/sim/P-002/2026-12-19_run1/README.md)
- [connect/trust](connect/trust/README.md): PAI Connect step S3, checking messages from authorities and health personnel against certificates stored before a crisis (protocol P-003); results in [evidence/trust/P-003](evidence/trust/P-003/2026-12-19_run1/README.md)
- [evidence/sim/P-004](evidence/sim/P-004/2026-12-19_run1/README.md): local businesses as relay stations (hypothesis R4, protocol P-004); a negative result for naive forwarding on one shared channel
- [evidence/sim/P-005](evidence/sim/P-005/2026-12-19_run1/README.md): selective relays and a separate business channel (protocol P-005); they meet the design goal at SF7 only
- [evidence/sim/P-007](evidence/sim/P-007/2026-12-19_run1/README.md): the signed capsule as a QR code (protocol P-007); all messages fit in a small QR code, no damaged image gave a false message, and robustness still needs a test with real phones
- [evidence/sim/P-008](evidence/sim/P-008/2026-12-19_run1/README.md): the signed capsule as data over sound through broadcast audio coding (protocol P-008); one-frame messages survive MP2 and AAC, and the signature check caught a spurious decode
- [evidence/sim/P-009](evidence/sim/P-009/2026-12-19_run1/README.md): adaptive spreading factor per household (protocol P-009); matches the best fixed setting in 11 of 12 cells but moves the bottleneck to the help point's receipts
- [evidence/sim/P-010](evidence/sim/P-010/2026-12-19_run1/README.md): collective signed receipts and 100–1,000 households, 30 seeds with confidence intervals (protocol P-010); receipts improve by up to 48 points, but no strategy holds at 1,000 households with one help point
- [evidence/sim/P-017](evidence/sim/P-017/2026-12-20_run1/README.md): several help points per 1,000 households and the worst-placed households (protocol P-017); four help points remove the P-010 limit in the dense area if each has its own channel
- [evidence/sim/P-020](evidence/sim/P-020/2026-12-20_run1/README.md): help points on one shared channel, failed and false help points, uneven demand and 24 h to 7 days (protocol P-020); the dense-area result survives, the sparse area needs more help points
- [evidence/trust/2026-12-20_offline_id_poc](evidence/trust/2026-12-20_offline_id_poc/README.md): exploratory offline identity proof of concept (selective disclosure, status lists, hybrid Ed25519 + ML-DSA sizes over LoRa); not audited, not a protocol proposal
- [evidence/eval2](evidence/eval2/README.md) and [evidence/eval3](evidence/eval3/README.md): notice-assistant evaluations P-016 and P-019 on generated notice sets, with harm measures and locked test sets
- [assistant/demo](assistant/demo/README.md): offline browser demonstrator of the rule-based notice assistant (automated parity and accessibility checks only; not tried with users)
- [research/compute](research/compute/README.md): a compute budget model for the local-AI evaluation programme (a model, not a benchmark) and a benchmark script for the project lead's PC (not yet run)
- [docs/connect/ENTERPRISE_LAYER.md](docs/connect/ENTERPRISE_LAYER.md): businesses as a second layer, covering their own preparedness, what they would contribute and gain, and the related NIS2, CER and Danish rules (draft)
- [docs/RESEARCH_DASHBOARD.md](docs/RESEARCH_DASHBOARD.md): one-page status of questions, protocols, results, limits and next steps
- [docs/QA_REPORT_2026-12-19.md](docs/QA_REPORT_2026-12-19.md): latest research-readiness check (tests re-run, links, references, security, LOI consistency)
- [docs/FELLOWSHIP_RESOURCES.md](docs/FELLOWSHIP_RESOURCES.md): what a fellowship would make available, and what the research needs it for
- [docs/RESEARCH_LOG.md](docs/RESEARCH_LOG.md): dated record of what was done and where the evidence is
- [docs/protocols/](docs/protocols/): evaluation protocols, each committed before its code and run (by the same party; see the [dashboard](docs/RESEARCH_DASHBOARD.md)); [REGISTER.md](docs/protocols/REGISTER.md) lists every number, its commits and its status
- [docs/FELLOWSHIP_SCOPE.md](docs/FELLOWSHIP_SCOPE.md): research prototype versus long-term product, per area of the letter of intent (draft)
- [docs/DATA_STATEMENT.md](docs/DATA_STATEMENT.md) and [docs/AI_USE.md](docs/AI_USE.md): data and AI-use statements
- [ROADMAP.md](ROADMAP.md): planned work by quarter
- [CHANGELOG.md](CHANGELOG.md): what changed, version by version
- [demo/](demo/): synthetic demonstrator and tests
- [simulator/](simulator/): communication simulator, versions 0.1–0.3
- [assistant/](assistant/): offline notice assistant (rules baseline, optional local model, evaluation)
- [evidence/](evidence/): test run records
- [tools/](tools/): scripts that re-run the simulator and the PAI Connect experiments against the published evidence

## Working in the open

- Contributions and questions are welcome. See [CONTRIBUTING.md](CONTRIBUTING.md) and the [Code of Conduct](CODE_OF_CONDUCT.md).
- Security issues: see [SECURITY.md](SECURITY.md).
- Citing this work: see [CITATION.cff](CITATION.cff).

## Licensing and scope

Source code is licensed under the [Apache License 2.0](LICENSE). Documentation, research texts and evidence records (`docs/`, `evidence/` and Markdown files) are licensed under [Creative Commons Attribution 4.0 International](LICENSE-docs). Pre-existing PAI work that is not in this repository is not covered by these licences.

## Status and provenance

PAI is led by Hans-Henrik Julius Kopp as an independent research and development initiative. It has no external funding and no formal partnerships at this time. AI-assisted development and editing tools are used under the initiative's direction; see [docs/AI_USE.md](docs/AI_USE.md). All reported tests are internal and have not been independently peer reviewed.
