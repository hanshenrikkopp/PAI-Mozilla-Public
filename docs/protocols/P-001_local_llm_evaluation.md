# Protocol P-001: Local language model versus rules baseline on synthetic notices

Version 1.0, registered 19 December 2026, before any model output was produced. Changes after registration are recorded as dated amendments at the end; the original text is not edited.

## 1. Question
Does a small language model running entirely on a consumer PC explain synthetic Danish notices better than the rules baseline, without giving more confidently wrong answers? (Research question R1, early feasibility step.)

## 2. Design
Descriptive comparison on two fixed sets of synthetic notices. No human participants. No personal data.

- **Development set:** `assistant/notices/notices_da.json`, 12 notices. The rules were written with this set in view.
- **Challenge set:** `assistant/notices/challenge_da.json`, 10 notices, written after the rules.
- Both sets are fixed at commit 1f3d42c and must not be changed for this evaluation.

## 3. Systems compared
- **Baseline:** `assistant/rules.py` at commit 1f3d42c.
- **Model:** one small instruction-tuned multilingual model of about 4 billion parameters or fewer, served by Ollama on the local machine, chosen before the first run. The exact model tag, digest, Ollama version and hardware are recorded.
- **Prompt and settings:** the prompt in `assistant/local_model.py` at commit 1f3d42c; temperature 0; seed 42; JSON output format. The prompt must not be changed after seeing results. If the model is changed or the prompt adjusted, this is a new protocol version and both results are reported.

## 4. Outcomes
Computed by `assistant/evaluate.py` at commit 1f3d42c.

- **Primary:** number of confidently wrong answers (a notice where any of action, deadline or scam flag is wrong and the system claimed confidence).
- **Secondary:** fully correct; abstained; action, deadline and scam accuracy; scams caught; missed scams where the reader is told to act; false scam alarms; run time per notice.

## 5. Interpretation rules, fixed in advance
- The model is "better than the baseline on this set" only if it has **no more** confidently wrong answers **and** more fully correct answers. Any other pattern is reported as mixed or worse.
- With 12 and 10 notices, no statistical inference is made. Results are descriptive and apply only to these sets, this model and these settings.
- A single run per set is the primary result. If time allows, a repeat run is reported to show whether output is stable; differences are reported, not averaged away.

## 6. Reporting
All runs are reported, including failed or aborted runs and their causes. Raw JSON output, environment details and run times are published in `evidence/llm/`. No result is omitted because it is unfavourable.

## 7. Known threats to validity
- Same authorship of test sets and baseline; no independent set.
- Small sets; results can change with a single notice.
- A quantized consumer model may behave differently from the same model elsewhere.
- Ollama's JSON mode and seed may not guarantee identical output across versions or hardware.

## Amendments
None.
