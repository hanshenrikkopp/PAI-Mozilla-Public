# Offline notice assistant (early demonstrator)

This is the first, deliberately small step towards the fellowship's main deliverable: an assistant that helps people understand important letters in plain language, on their own device, without sending anything to the cloud.

It contains:

- **12 synthetic Danish notices** with expected answers ([notices/notices_da.json](notices/notices_da.json)). All senders, amounts, phone numbers and links are invented; links use the reserved `.invalid` domain. They include bills, appointments, requests for documents, information-only letters, an unclear letter and three scam messages.
- **An offline rules baseline** ([rules.py](rules.py)): finds the required action and deadline, flags typical scam signs (requests for codes or card details, payment or urgency combined with a link) and writes a short plain-language explanation in Danish. When it is unsure it says so and tells the reader to contact the sender through contact details they already know.
- **An optional local AI backend** ([local_model.py](local_model.py)) for a model running on the same computer through [Ollama](https://ollama.com). It refuses to send anything to an address that is not on the local machine.
- **An evaluation script** ([evaluate.py](evaluate.py)) that scores any backend on the same notices and separates *correct*, *abstained* and *confidently wrong* answers.

## Try it

Python 3.10 or newer, standard library only. From the repository root:

```sh
python assistant/explain.py --example N06      # a fake parcel-fee message
python assistant/explain.py --example N02      # an appointment letter
python assistant/evaluate.py                   # score the rules baseline
python assistant/evaluate.py --set challenge   # the harder challenge set
python -m unittest discover -s assistant -v    # tests
```

To compare with a local model (optional, not part of CI):

```sh
ollama pull <model>
python assistant/evaluate.py --backend ollama --model <model>
```

## Current results (rules baseline)

| Measure | Development set | Original challenge set | Post-hoc challenge set |
|---|---|---|---|
| Notices | 12 | 10 | 10 |
| Fully correct | 11 | 4 | 5 |
| Abstained (said it was unsure) | 1 | 6 | 5 |
| Confidently wrong | 0 | 0 | 0 |
| Scams caught | 3/3 | 2/5 | 2/5 |
| Missed scam, yet told the reader to act | 0 | 1 | 1 |
| False scam alarms | 0 | 0 | 0 |

The **development set** ([notices_da.json](notices/notices_da.json)) was used while writing the rules. The **challenge set** ([challenge_da.json](notices/challenge_da.json)) was written afterwards to probe weaknesses: scams with no link or with a polite tone, a scam posing as a tax authority, an English scam, a prompt-injection attempt, short date formats, relative deadlines, negations and letters with two deadlines. The original challenge results were recorded before any post-hoc changes.

**Post-hoc update (issue #9):** Short Danish dates such as `7/4-2028` are now recognised. Re-evaluation on the unchanged challenge set gives 5 correct, 5 abstained and 0 confidently wrong answers. These results were obtained after examining the original challenge results and are not independent validation. The original scores are retained for comparison.

What the challenge set shows: the simple rules rarely give a confident wrong answer, but they miss most scams that avoid their keywords, and in one case (C08, a fake tax demand) they tell the reader to pay. That is exactly the gap a local AI model would have to close, without becoming confidently wrong more often.

**Read these results with care.** Both sets were written by the same author as the rules, so neither is an independent test. A held-out set of notices written by other people, ideally with the intended users, is needed before any claim about accuracy. The tests also confirm that the baseline runs with all network access blocked.

## First local-model result (pre-registered, P-001)

One small local model has been evaluated under the pre-registered protocol [P-001](../docs/protocols/P-001_local_llm_evaluation.md). The model was `gemma3:4b`, 4-bit quantised, running through Ollama on a consumer GPU with 6 GB of memory.

| Measure | Rules, development | gemma3:4b, development | Rules, challenge | gemma3:4b, challenge |
|---|---|---|---|---|
| Confidently wrong (primary outcome) | 0 | 6 | 0 | 2 |
| Fully correct | 11 | 3 | 4 | 3 |
| Scams caught | 3/3 | 3/3 | 2/5 | 3/5 |
| Missed scam, yet told the reader to act | 0 | 0 | 1 | 1 |

Under the rule fixed before the run, the model is **worse than the rules baseline on both sets**. It is confidently wrong far more often, mostly by inventing or misreading deadlines. It also confidently tells the reader to pay the fake tax demand (C08). A repeat run gave identical scored answers. Full record, raw output and hashes: [evidence/llm/2026-12-19_gemma3-4b_P-001](../evidence/llm/2026-12-19_gemma3-4b_P-001/).

This is one model, one prompt and two small sets written by the same author. It does not show what larger models, better prompts or a combination of rules and model can do. It does set the bar that any of these has to clear.

## Limits

This is an exercise with invented letters. It is not legal, financial or official advice, it does not verify who sent a letter, and it has not been tested with users. Plain-language quality, accessibility (screen readers, speech, easy-read formats) and behaviour on real letters are all still to be studied.
