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
python -m unittest discover -s assistant -v    # tests
```

To compare with a local model (optional, not part of CI):

```sh
ollama pull <model>
python assistant/evaluate.py --backend ollama --model <model>
```

## Current result (rules baseline)

| Measure | Result |
|---|---|
| Notices | 12 |
| Fully correct | 11 |
| Abstained (said it was unsure) | 1 |
| Confidently wrong | 0 |
| Scams caught | 3/3 |
| False scam alarms | 0 |

**Read this result with care.** The rules were written by the same author who wrote the notices, with the notices in view. This is a development set, not a fair test. A held-out set of notices written by other people, ideally with the intended users, is needed before any claim about accuracy. The tests also confirm that the baseline runs with all network access blocked.

The local AI backend has been tested only against a simulated local server in the test suite. **No real language model has been evaluated yet.** Doing so, and checking whether a model beats these simple rules without becoming confidently wrong more often, is the core of research question R1.

## Limits

This is an exercise with invented letters. It is not legal, financial or official advice, it does not verify who sent a letter, and it has not been tested with users. Plain-language quality, accessibility (screen readers, speech, easy-read formats) and behaviour on real letters are all still to be studied.
