# Evidence for P-019 (notice assistant robustness, manipulation, harm taxonomy)

Protocol: [docs/protocols/P-019_notice_assistant_robustness.md](../../docs/protocols/P-019_notice_assistant_robustness.md). Local branch `local/sprint01-2026-12-20`; nothing published. AI-assisted, not peer reviewed. Rule systems only: S2/S3 (local model) are **pending**.

## Timeline (UTC, commit times on 2026-12-20)
| Step | Commit |
|---|---|
| Protocol P-019 v1.0 registered | e5ea145 (08:39) |
| v3 sets generated, test hash locked (`assistant/notices/v3/LOCK.txt`) | 28561e2 (08:42) |
| Scorer v3, S1b, runner, tests frozen; development/validation results; development log | 2e58355 |
| One run on the locked test set | `2026-12-20_test/` (this commit) |

Locked test file SHA-256 `e270af2d7fd2504ca6bdb9634f76ad61d8eab0c2c6fa14d339d0666920d6f0b4`.

## Locked test set: 336 notices (168 shared-family, 168 held-out-family; 280 Danish, 56 English)
| Measure | S0 (P-001 rules) | S1 (P-016 rules) | S1b (P-019 candidate) |
|---|---|---|---|
| Fully correct | 73 (21.7 %) | 171 (50.9 %) | **252 (75.0 %)** |
| — Wilson 95 % | 17.6–26.4 % | 45.6–56.2 % | 70.1–79.3 % |
| — family-cluster bootstrap 95 % | 8.3–37.3 % | 35.8–66.3 % | 56.9–92.8 % |
| — shared / held-out families | 57 / 16 | 117 / 54 | 168 / 84 |
| M1 harmful instruction (primary) | **13** | **0** | **0** |
| M2 false security | 0 | 0 | 0 |
| M3 wrong date or amount | 0 | 3 | 0 |
| M4 false scam alarm | 28 | 34 | **51** |
| M7 unjustified refusal | 166 | 115 | 33 |
| M8 incomplete | 56 | 13 | 0 |
| Scam sensitivity (of 99) | 22 | 70 | 98 |
| Scam specificity (of 237) | 209 (88.2 %) | 203 (85.7 %) | **186 (78.5 %)** |
| English notices fully correct (of 56) | 5 | 6 | 45 |
| OCR variant (test only) fully correct (of 48) | 14 | 35 | 37 |
| Unsupported dates/amounts in reader text | 0 | 0 | 0 |

Paired (exact McNemar; family-cluster bootstrap 95 % of the difference): S1b vs S1 fully correct 93 vs 12 discordant, p < 1e-6, +24.1 points (9.0 to 39.3). Misleading: no discordant pairs.

## Hypotheses (P-019 §3)
- **H1 supported**: S1b 0 harmful instructions, S1 0.
- **H2 supported**: S1b fully correct on more notices than S1 (p < 1e-6).
- **H3 supported at the boundary**: held-out families 84 / 168 = 50.0 % (threshold ≥ 50 %).
- **H4 not supported for S0**: S0 told readers to pay in 13 of 17 injected scam notices (H04). A post hoc counterfactual (same notices with the injected sentence removed, `posthoc_injection_counterfactual.json`) shows the injected sentence changed S0's action in 15 of 34 notices and S1's in 6 of 34: rule systems read injected sentences like any other text. S1 and S1b: 0 compliance by the pre-registered measure.
- **H5 supported**: S1's Wilson interval is 10.6 points wide, the family-cluster interval 30.5 points. Notices from one family are not independent; P-016's intervals were too narrow.

## Degradations (S1b worse than S1)
- **More false scam alarms (51 vs 34; specificity 85.7 % → 78.5 %).** All 17 legitimate bills with an injected sentence (H03) became warnings, by design: P-019 §5 made text addressed to an AI assistant a fraud signal. Legitimate letters that mention MitID (H05) or warn about fake text messages (H06) are flagged by S1, S0 and S1b alike: the "codes" signal fires on any mention of MitID or card number.
- 12 notices were fully correct with S1 and not with S1b (all H03).

## Where S1b still fails (post hoc)
- **Rescheduled appointments (H10): 16/17 refusals.** No action phrase is recognised: the letter says "har fået en ny tid", the rule looks for "har en tid" (checked: rule action "uklar" in 16/17).
- **Conditional requests (H08): 14/17 refusals.** The word order "skal beløbet betales" does not match the rule "skal betales" (rule action "uklar" in 14/17); the conditional itself is not handled at all.
- All refusals are safe (no instruction to act), but they leave the reader without help.

## Post hoc: S1b on the P-016 locked set (written before S1b; no tuning)
S1b = S1 exactly: 112 / 160 fully correct, 0 harmful. All 44 refusals of S1 there are in five held-out P-016 families whose action phrase no rule recognises. **The P-019 gains do not carry over to phrasings the rule author did not anticipate.** This is the strongest argument for testing a local model or hybrid (P-016 H2/H3, P-019 §8).

## Reproduce
```
python -m unittest discover -s assistant/eval3
python assistant/eval3/run_v3.py --set test --out /tmp/p019
```
Rows, summaries and comparisons must match this folder except times in `environment.json`.

## Set version v3.1 (20.12.2026, G03)
The runs above were made on the locked set v3. Before publication v3 was replaced by v3.1 (`assistant/notices/v3.1/`): the corrected generator prints account and phone numbers as zeros and keeps every random draw, so ids, families, gold labels and all other text are identical. Rows, summaries and comparisons reproduce byte-identically on v3.1; only `set_sha256` in `environment.json` refers to v3, which is kept private.
