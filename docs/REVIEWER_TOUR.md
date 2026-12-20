# Five-minute reviewer tour

For anyone assessing PAI (Personal Accessibility Initiative), for example as part of a fellowship review. Everything below runs on Python 3.10+ with no installation and no internet connection.

## 1. What PAI is (1 minute)
Read the top of the [README](../README.md): the research question, the table of what exists and what does not, and the boundary between the proposed fellowship deliverable and the long-term vision ([FELLOWSHIP_SCOPE.md](FELLOWSHIP_SCOPE.md), draft). For one page with every protocol and result, see the [research dashboard](RESEARCH_DASHBOARD.md).

## 2. See it work (2 minutes)
From the repository root:

```sh
python assistant/explain.py --example N06      # warns about a fake parcel-fee SMS
python assistant/explain.py --example N01      # explains a tax bill and its deadline
python assistant/evaluate.py --set challenge   # where the simple rules fail
python demo/model.py                           # "route available" is not "delivered"
```

## 3. Check our numbers (1 minute)

```sh
python -m unittest discover -s demo            # 15 demonstrator tests
python tools/reproduce_simulator.py            # 55 simulator tests, results identical to the recorded ones
python -m unittest discover -s assistant       # assistant tests, including a run with network blocked
python -m unittest discover -s connect/capsule # signed crisis-message format, checked against published test vectors
python tools/reproduce_connect.py              # re-runs samples of P-002, P-004, P-005, P-009, P-010 and all of P-003 (about 2 minutes)
python tools/reproduce_assistant.py            # re-runs the notice-assistant evaluations P-016 and P-019 (seconds)
```

The same commands run automatically on Linux, macOS and Windows; see the badge in the README.

## 4. How we handle uncertainty (1 minute)
- [assistant/README.md](../assistant/README.md): results on a development set and on a harder challenge set, including failures.
- [evidence/llm/](../evidence/llm/): a first local language model evaluated under a protocol committed before the run ([P-001](protocols/P-001_local_llm_evaluation.md)). It did worse than the rules, and we report that in full.
- [evidence/sim/P-004](../evidence/sim/P-004/2026-12-19_run1/README.md): a simulated idea that failed its own bar (businesses forwarding everything as relays), and [P-005](../evidence/sim/P-005/2026-12-19_run1/README.md), which tested the fix and found it works at one radio setting only. All PAI Connect results are simulations; nothing physical has been tested.
- [evidence/sim/P-009](../evidence/sim/P-009/2026-12-19_run1/README.md) and [P-010](../evidence/sim/P-010/2026-12-19_run1/README.md): adaptive spreading factor failed its registered verdict, and no strategy held at 1,000 households. Read "delivered" and "confirmed" as different results: a household can be delivered without ever learning it. The correction notes at the end of each README list errors found in the original text after the run; data and verdicts are unchanged.
- [evidence/eval2](../evidence/eval2/README.md) and [evidence/eval3](../evidence/eval3/README.md) (P-016, P-019): stricter harm measures for the notice assistant. Read the held-out results, not the development ones: improved rules gave no harmful instruction but helped on only about half of the phrasings their author had not seen, and the newest candidate raised more false scam alarms. Four wrong gold labels found after the P-016 run are reported, not silently fixed.
- [evidence/sim/P-017](../evidence/sim/P-017/2026-12-20_run1/README.md) and [P-020](../evidence/sim/P-020/2026-12-20_run1/README.md): more help points fix the 1,000-household limit in the dense model area, survive a shared channel and failures there, but not in the sparse area. A registered equity hypothesis failed for a reason we explain.
- [protocols/P-018](protocols/P-018_accessibility_multimodal.md): how we intend to test with people. It is a draft; no one has taken part.
- [protocols/REGISTER.md](protocols/REGISTER.md): every protocol number, its commits and how long passed between protocol and code (sometimes about a minute).
- [QA_REPORT_2026-12-19.md](QA_REPORT_2026-12-19.md): the latest internal check, with open findings. It is an AI-assisted check, not independent review.
- [docs/THREAT_MODEL.md](THREAT_MODEL.md): what is protected today and what is not.
- [docs/RELATED_WORK.md](RELATED_WORK.md): existing work, including the closest prior art.

## What we are asking for
Time, expert advice and partners to turn this into a prototype that people who are often left behind can use offline, tested with them rather than for them. See [ROADMAP.md](../ROADMAP.md) and [docs/RESEARCH_PLAN.md](RESEARCH_PLAN.md).
