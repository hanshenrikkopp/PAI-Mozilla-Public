# What the automatic checks show, and what still needs people or measurements

Status: 22 December 2026. The checks run on every pull request and on `main`, in 12 jobs: Linux, macOS and Windows with Python 3.10 to 3.13. A green run means that the code and the published files agree with each other. It is not validation of PAI.

## Automated

| Question | Check | Runs on | What it does not show |
|---|---|---|---|
| Does the code pass its own tests? | `unittest` in `demo`, `assistant`, `connect/capsule`, `connect/sim`, `connect/trust` | all 12 jobs | That the tests cover every fault. Tests and code come from the same AI-assisted party |
| The same, with optional libraries | capsule against pyca/cryptography, QR, sound, identity proof of concept | one job (Linux, 3.13) | Behaviour on Windows and macOS |
| Do P-016 and P-019 give the published answers again? | `tools/reproduce_assistant.py` | all 12 jobs | Real letters. Systems that need a language model are not run |
| Do the radio simulations give the published runs again? | 12 runs of P-002 | all 12 jobs | The other runs |
| The same, larger sample | `tools/reproduce_connect.py`: every 20th run of P-002, P-004, P-005 and P-009, every 100th of P-010, all of P-003 | one job (Linux, 3.13) | P-007, P-008, P-017 and P-020 are not re-run in CI |
| Do the tables follow from the raw runs? | `tools/check_tables.py`: 36,720 runs, 9,826 values, fixed numbers of runs, configurations, tables, rows and values | all 12 jobs | 8 of the 33 tables, a few columns and the text around the tables are not recomputed (see below) |
| Do the simulator versions give the recorded results? | `tools/reproduce_simulator.py` (55 tests) | all 12 jobs | A real network |
| Are locked files unchanged? | SHA-256 of the demonstrator and the P-001 evidence; `LOCK.txt` in the `eval2` and `eval3` tests | all 12 jobs | That the content is right |
| Does the JavaScript demo agree with the Python rules? | `assistant/demo/test_parity.js`, 262 notices | one job (Linux, 3.13) | Accessibility or use by people |
| Does a fault make the job red? | a planted failure in every job, and `tools/check_exit_codes.py`: 18 damaged runs must fail, and each suite must contain its published number of tests | all 12 jobs | Kinds of fault that were not planted |

Tables that are counted but **not recomputed**: P-002 sensitivity runs; P-007 symbol sizes; P-008 airtime and rule 2; P-009 rules 1 and 2; P-010 rule 2; P-017 paired differences; P-020 duration. The columns for duty use, "Robust" and "Helps" are not recomputed either. A wrong value there would not be noticed.

The SHA-256 of the raw runs in `evidence/sim` is not checked in CI. If raw runs and tables were changed together, only the Git history would show it.

`python assistant/evaluate.py` prints scores and has no limit for pass or fail. Its output is compared with the record in the P-001 step.

## Not automated

| Question | What is needed | Kind | Status |
|---|---|---|---|
| Are protocol, method and conclusions sound? | Review by a researcher outside the project | human, external | not done |
| Were protocols fixed before the runs? | Registration with an external, dated service. Our own Git history is not independent proof | external | not done |
| Is the radio model right for Danish conditions? | Measurements with real radios, kept apart from calibration | empirical | not done |
| Is the model itself free of errors? | A separate implementation by someone else | external | not done |
| Does the capsule work as QR code or sound in a room? | Phones, prints, cameras, loudspeakers | empirical | not done |
| Do the notice rules work on real letters? | Letters and gold labels written by people who do not know the rules | human, external | not done |
| Do people understand the answers and act correctly? | User study with consent and ethical assessment (P-018 is a draft) | human | not done |
| Is it accessible? | Automatic and manual WCAG checks, and tests with people who use assistive technology | human | not done |
| Does it resist attack? | Security test and code review by an independent party | external | not done |
| Does P-001 give the same answers again? | The original model and GPU | empirical | not repeated |
| Are sources, licences and legal claims right? | Reading by people, and a lawyer for legal questions | human | partly done, no lawyer |

No result in this repository has been checked by measurement, by users or by an independent party.
