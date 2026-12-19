# Five-minute reviewer tour

For anyone assessing PAI (Personal Accessibility Initiative), for example as part of a fellowship review. Everything below runs on Python 3.10+ with no installation and no internet connection.

## 1. What PAI is (1 minute)
Read the top of the [README](../README.md): the research question, the table of what exists and what does not, and the boundary between the proposed fellowship deliverable and the long-term vision. For one page with every protocol and result, see the [research dashboard](RESEARCH_DASHBOARD.md).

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
python tools/reproduce_connect.py              # re-runs samples of P-002, P-004, P-005 and all of P-003 (about 1.5 minutes)
```

The same commands run automatically on Linux, macOS and Windows; see the badge in the README.

## 4. How we handle uncertainty (1 minute)
- [assistant/README.md](../assistant/README.md): results on a development set and on a harder challenge set, including failures.
- [evidence/llm/](../evidence/llm/): a first local language model evaluated under a protocol committed before the run ([P-001](protocols/P-001_local_llm_evaluation.md)). It did worse than the rules, and we report that in full.
- [evidence/sim/P-004](../evidence/sim/P-004/2026-12-19_run1/README.md): a simulated idea that failed its own bar (businesses forwarding everything as relays), and [P-005](../evidence/sim/P-005/2026-12-19_run1/README.md), which tested the fix and found it works at one radio setting only. All PAI Connect results are simulations; nothing physical has been tested.
- [QA_REPORT_2026-12-19.md](QA_REPORT_2026-12-19.md): the latest internal check, with open findings. It is an AI-assisted check, not independent review.
- [docs/THREAT_MODEL.md](THREAT_MODEL.md): what is protected today and what is not.
- [docs/RELATED_WORK.md](RELATED_WORK.md): existing work, including the closest prior art.

## What we are asking for
Time, expert advice and partners to turn this into a prototype that people who are often left behind can use offline, tested with them rather than for them. See [ROADMAP.md](../ROADMAP.md) and [docs/RESEARCH_PLAN.md](RESEARCH_PLAN.md).
