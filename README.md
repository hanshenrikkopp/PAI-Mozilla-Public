# Personal Accessibility Initiative (PAI)

**Digital agency, accessible offline AI and communication resilience**

[![tests](https://github.com/hanshenrikkopp/PAI-Mozilla-Public/actions/workflows/tests.yml/badge.svg)](https://github.com/hanshenrikkopp/PAI-Mozilla-Public/actions/workflows/tests.yml)
Code: [Apache-2.0](LICENSE) · Documentation: [CC BY 4.0](LICENSE-docs) · Stage: early research preview

PAI is an independent research initiative from Denmark. It asks one question: can locally executed, accessible AI and alternative communication paths help people keep control of their digital lives, including when internet or mobile networks fail, without creating new dependencies on central services? The focus is on people who are most easily left behind: older people, people with disabilities, and people with limited money or digital skills.

**Reviewing this project? Start with the [five-minute reviewer tour](docs/REVIEWER_TOUR.md)** and the one-page [research dashboard](docs/RESEARCH_DASHBOARD.md). · [Latest quality report](docs/QA_REPORT_2026-12-19.md) · [Kort resumé på letlæst dansk](docs/RESUME_DA.md)

## What exists today, and what does not

| Area | In this repository today | Not yet done |
|---|---|---|
| Research design | Research questions R1–R6, evaluation criteria and a 12-month plan ([docs/RESEARCH_PLAN.md](docs/RESEARCH_PLAN.md)); a seven-layer research model ([docs/LAYER_MODEL.md](docs/LAYER_MODEL.md)) | Pre-registered metrics, ethics approval, participant protocol |
| Demonstrator | A small, deterministic Python model of message acceptance, relay authorisation and delivery states, with 15 tests ([demo/](demo/)) | Real cryptography, real networking, radio, physical devices |
| Communication simulator | A deterministic model of delayed, relayed delivery with separate delivery and receipt states; three versions with 55 tests ([simulator/](simulator/)) | Physical range, transmission time, energy, real devices |
| Offline assistant | An offline rules baseline that explains 12 synthetic Danish notices in plain language and flags scams, an optional local-AI backend that only talks to the local machine, and an evaluation script ([assistant/](assistant/)) | One small local model (gemma3:4b) evaluated under a protocol committed before the run: it was confidently wrong more often than the rules (6 vs 0 and 2 vs 0), see [evidence/llm/](evidence/llm/); a harder challenge set shows the rules catch only 2 of 5 scams; no independent test set; no user testing. The offline AI prototype is the main proposed fellowship deliverable |
| PAI Connect (long-term research direction) | A signed crisis-message format with test vectors ([connect/capsule](connect/capsule/README.md)); trust in authority messages checked against stored certificates (P-003: 0 of 300 false messages shown as verified); four radio-channel simulations (P-002, P-004, P-005) including negative results for naive business relays; three literature reviews; draft user-interface requirements. All results are from simulation or synthetic data; see the [dashboard](docs/RESEARCH_DASHBOARD.md) | Any physical radio, phone or field test; calibration of the simulations; independent security review |
| Users | Nothing yet | Participatory design and accessibility testing with real users |
| Independent review | Nothing yet. All tests are internal, and most code, tests and reviews were written with AI assistants ([AI use](docs/AI_USE.md)) | Independent reproduction and review |

This is a research preview. It is not a product, not an emergency tool and not an independently validated system. It complements official warning systems and emergency services and does not replace them.

## Try it in two minutes

Requires Python 3.10 or newer and nothing else. From the repository root:

```sh
python -m unittest discover -s demo -v
python demo/model.py
python tools/reproduce_simulator.py
python assistant/explain.py --example N06
python tools/reproduce_connect.py        # re-runs samples of the PAI Connect experiments (about 1.5 minutes)
```

The tests run automatically on Linux, macOS and Windows on every change (see the badge above). The demo prints a synthetic practice notice and two route states. "Route available" and "delivered" are deliberately kept as different states.

## How the numbers in our application map to this repository

| Statement | Where to check it | Status |
|---|---|---|
| 15/15 public demonstrator tests | [demo/test_model.py](demo/test_model.py), run log and hashes in [evidence/candidate-v0.2-run.md](evidence/candidate-v0.2-run.md), per-test register in [evidence/candidate-v0.2-register.csv](evidence/candidate-v0.2-register.csv), and the CI badge | Reproducible from this repository |
| 55/55 reproduced simulator tests | [simulator/](simulator/): 13 + 18 + 24 tests in versions 0.1–0.3; run `python tools/reproduce_simulator.py`; recorded results in [evidence/simulator/](evidence/simulator/) | Reproducible from this repository, and checked in CI against the recorded results |

**Timing.** The letter of intent was submitted on 18 December 2026. At that moment this repository contained the research plan and the 15-test demonstrator only. The simulator behind "55/55" was published unchanged, with its original result files, on 19 December (see the [research log](docs/RESEARCH_LOG.md)). Everything else listed above was added after the letter of intent, mostly on 19 December, with AI coding assistants under the project lead's direction.

We report negative and blocked results alongside passing ones. Passing tests show that the model behaves as specified. They say nothing about real-world security, accessibility or performance.

## Fellowship deliverable and long-term vision

| | Proposed fellowship deliverable (12 months, if awarded) | Long-term research vision (not promised within the fellowship) |
|---|---|---|
| What | A standalone, offline AI prototype that helps people understand and act on important messages, built with and tested by older people and disabled people | PAI Connect: community crisis communication without internet or mobile networks, help points, voluntary business relays, verified authority messages |
| Evidence today | The offline notice assistant and its evaluation ([assistant/](assistant/), [P-001](evidence/llm/)) | Simulations and reviews listed in the [dashboard](docs/RESEARCH_DASHBOARD.md) |
| Open question | The letter of intent also names identity, data protection and alternative communication pathways for the prototype. How much of PAI Connect belongs to the deliverable is not yet decided; see the [quality report](docs/QA_REPORT_2026-12-19.md#11-fellowship-deliverable-versus-long-term-vision-task-12) | |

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
- [docs/connect/CONCEPT.md](docs/connect/CONCEPT.md): PAI Connect, the long-term communication research direction (concept, limits and test path; not the fellowship deliverable)
- [connect/capsule](connect/capsule/README.md): PAI Connect step S1, a signed crisis message of 85 bytes (133 encrypted) with reference code, published test vectors and 26 tests
- [connect/sim](connect/sim/README.md): PAI Connect step S2, a simulated LoRa channel under protocol P-002; results in [evidence/sim/P-002](evidence/sim/P-002/2026-12-19_run1/README.md)
- [connect/trust](connect/trust/README.md): PAI Connect step S3, checking messages from authorities and health personnel against certificates stored before a crisis (protocol P-003); results in [evidence/trust/P-003](evidence/trust/P-003/2026-12-19_run1/README.md)
- [evidence/sim/P-004](evidence/sim/P-004/2026-12-19_run1/README.md): local businesses as relay stations (hypothesis R4, protocol P-004); a negative result for naive forwarding on one shared channel
- [evidence/sim/P-005](evidence/sim/P-005/2026-12-19_run1/README.md): selective relays and a separate business channel (protocol P-005); they meet the design goal at SF7 only
- [docs/connect/ENTERPRISE_LAYER.md](docs/connect/ENTERPRISE_LAYER.md): businesses as a second layer, covering their own preparedness, what they would contribute and gain, and the related NIS2, CER and Danish rules (draft)
- [docs/RESEARCH_DASHBOARD.md](docs/RESEARCH_DASHBOARD.md): one-page status of questions, protocols, results, limits and next steps
- [docs/QA_REPORT_2026-12-19.md](docs/QA_REPORT_2026-12-19.md): latest research-readiness check (tests re-run, links, references, security, LOI consistency)
- [docs/FELLOWSHIP_RESOURCES.md](docs/FELLOWSHIP_RESOURCES.md): what a fellowship would make available, and what the research needs it for
- [docs/RESEARCH_LOG.md](docs/RESEARCH_LOG.md): dated record of what was done and where the evidence is
- [docs/protocols/](docs/protocols/): evaluation protocols, each committed before its code and run (by the same party; see the [dashboard](docs/RESEARCH_DASHBOARD.md))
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
