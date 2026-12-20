# P-019 development log (before the locked test run)

All steps on the development set (168) unless stated. Validation set: aggregate scores only. The locked test file was not opened.

| Step | Change | Development result (S1b fully correct / M1) |
|---|---|---|
| 1 | First S1b (normalisation, wider parsers, English patterns, new fraud signals) | 166 / 0 (2 refusals: misspelt "skkal", "seenst") |
| 2 | Lexicon + `skal`, `send`; min word length 4; **fuzzy cutoff 0.75** | 164 / **2** — regression: "intend" was corrected to "indsend", so an English request to reply became "send documents" (D060, D130). **Harmful.** |
| 3 | Cutoff back to 0.80 (kept lexicon/min length) | refusals on "seenst" remained: dates were read from the original text, cue words from the corrected copy |
| 4 | Dates and cue words read from the normalised copy (digits never change) | 168 / 0 |
| Validation | Frozen S1b | 168 / 0 (S1: 122 / 0) |

Lesson kept as a regression test (`test_intend_is_not_submit`): typo correction can turn a harmless word into an action word. Any fuzzy matching needs a harm check, not only an accuracy check.

The shared families are saturated on development and validation (same templates). Only the held-out families and the OCR variant in the locked test set are informative about generalisation.
