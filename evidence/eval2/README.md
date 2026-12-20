# Evidence for P-016 (notice assistant evaluation v2)

Protocol: [docs/protocols/P-016_notice_assistant_eval_v2.md](../../docs/protocols/P-016_notice_assistant_eval_v2.md), commit abbe47c (registered before the sets and systems existed).
All work on the local branch `local/research-2026-12-20`; nothing published. AI-assisted analysis, not peer reviewed.

## Timeline (UTC, commit times)
| Step | Commit | Time |
|---|---|---|
| Protocol P-016 v1.0 | abbe47c | 2026-12-19 22:49 |
| Notice sets generated, test set hash locked (`assistant/notices/v2/LOCK.txt`) | c540878 | 22:50 |
| Scorer, systems, tests frozen; development results only | 418c531 | 22:55 |
| One test run of S0, S1, S4r | this folder, `2026-12-20_test_rules/` | after 418c531 |

Test file SHA-256 `b45d04af95f9e723401e09f906655a3689f6bcdee8ca7e09d87afd09ccd9686c` (checked before the run and by a unit test).

## Systems run
S0 (P-001 rules, unchanged), S1 (improved rules), S4r (grounded answers from S1). **S2, S3 and S4m were not run** (no local language model was reachable: the project lead's PC was offline, and model downloads from Hugging Face's file CDN are blocked in the cloud container). They are **pending**, not failed. Their code is tested with a stub only.

## Results on the locked test set (160 notices; 80 shared-family, 80 held-out-family)
| Measure | S0 | S1 | S4r |
|---|---|---|---|
| Fully correct (action, deadline, amount, scam) | 58 | 112 | 112 |
| — shared / held-out | 40 / 18 | 76 / 36 | 76 / 36 |
| **Misleading instruction to act** (primary) | **18** (Wilson 95 % 7.2–17.1 %) | **0** (0–2.3 %) | **0** |
| — of which on scams (severe) | 9 of 44 | 0 | 0 |
| — of which P-001's "confidently wrong" did not count | 9 | 0 | 0 |
| Abstained on answerable notices | 49 / 145 | 44 / 145 | 44 / 145 |
| Abstained on unanswerable notices | 15 / 15 | 15 / 15 | 15 / 15 |
| Unsafe abstention (abstains but tells reader to act) | 9 | 0 | 0 |
| Deadline accuracy when gold has a deadline | 50 / 77 | 42 / 77 | 42 / 77 |
| Invented deadlines | 9 | 0 | 0 |
| Amount accuracy when gold has an amount | 0 / 70 (S0 has no amount field) | 57 / 70 | 57 / 70 |
| Negation notices, action correct | 8 / 24 | 15 / 24 | 15 / 24 |
| Unsupported dates / amounts in reader text | 0 / 0 | 0 / 0 | 0 / 0 |
| Scam sensitivity | 29 / 44 | 44 / 44 (Wilson 92–100 %) | 44 / 44 |
| Scam specificity | 116 / 116 | 116 / 116 | 116 / 116 |
| LIX of reader text, median (IQR); source median 33.2 | 26.0 (15.6–29.2) | 23.8 (20.4–27.9) | 23.8 (23.8–27.7) |
| Statements whose quote is not in the notice | – | – | 0 |
| Notices where a quote repeats an instruction from the notice | – | – | 47 |

Paired comparisons (exact McNemar, two-sided): S0 vs S1 fully correct 9 vs 63 discordant, p < 1e-6; misleading 18 vs 0, p = 8e-6. S1 and S4r have identical fields by construction.

## Hypotheses (P-016 §3)
- **H1 supported.** S0 gave 9 misleading instructions that P-001's measure does not count (all 9 in family H05, fake authority demand without a link, the C08 pattern: action "betal", no date, so "abstained"). S0 also told readers to attend 9 cancelled appointments (H03, counted by both measures).
- **H2, H3, H5 pending** (need a local model).
- **H4 supported for S4r, trivially**: S4r quotes sentences selected by rules, so 0 ungrounded statements is by construction. The informative test is S4m (pending).

## What the results do and do not show
- S1's gains are mostly on families seen in development. On held-out phrasings S1 was fully correct on 36 of 80 and abstained on 44 answerable notices, with no misleading instruction. The rules **fail safe, but they do not generalise**.
- S1's 44/44 scam detection includes family H05, which the author modelled on the public challenge notice C08 that S1 was designed to fix. It is not evidence of detecting unseen scam types.
- S4r re-displays the scam's own instruction inside a quote in 47 notices (e.g. "Brevet siger: »… oplys din MitID-kode.«"). The scorer does not count quoted text as an instruction, but whether readers with reading difficulties read a quoted instruction as advice is an open question for a user study.
- Readability is LIX only. LIX is not comprehension.

## Defect found after the run: 4 gold-label errors in the locked test set
An audit after the run (every gold amount and deadline must occur in the notice text) found that in 4 of 160 test notices (T012, T024, T060, T072; scam variant of family F12) the generator printed the amount without øre while the gold label kept øre (e.g. text "8.856 kr.", gold 8856.75). The development set has no such case. The **locked file is not changed**. Sensitivity: with these four labels corrected, S1 and S4r would be fully correct on 116 instead of 112; S0 is unchanged; no misleading count changes. A corrected generator must produce a new set version (v2.1) with a new lock.

## Reproduce
```
python -m unittest assistant/eval2/test_eval2.py
python assistant/eval2/run_eval.py --set test --systems S0 S1 S4r --out /tmp/p016
python assistant/eval2/rescore_p001.py      # exploratory re-scoring of the P-001 answers
```
Rows, summaries and comparisons in `2026-12-20_test_rules/` must match except for times in `environment.json`.

## Exploratory (post hoc) re-scoring of P-001
`rescore_p001.py` applies the P-016 harm measure to the published P-001 answers. Rules: 1 misleading answer (C08) that P-001 scored as "abstained". gemma3:4b: development 4 misleading (3 not counted by P-001: N06, N07, N10, where the model flags a scam but sets action "betal"/"svar"); challenge 3 (C02 and C09 not counted: the abstaining text says "Klik på linket" and "Betal toldgebyret nu"). Both runs give the same result. This is post hoc and does not change the P-001 result.

## Correction note, 20 December 2026 (after the run; data and verdicts unchanged)
- Dates: the protocol says "written 19–20 December" and the result folders are named `2026-12-20_*`, but every P-016 commit (protocol, sets, code freeze, run) is from 19 December 2026 between 22:49 and 22:56 UTC, which is also 19 December in Danish time. Folder names are kept so that links stay valid.
- This work was integrated for review on the local branch `integration/approval-2026-12-20`; "nothing published" above describes the state when it was written.
