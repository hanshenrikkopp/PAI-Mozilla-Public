# Simulator evidence

`v*-test_results-original.json` are the result files written by each version's test suite during development (December 2026), copied unchanged. `tools/reproduce_simulator.py` re-runs the suites and requires the new results to be identical.

Reproduced on 19 December 2026: Python 3.13.18 on Linux x86_64, 13 + 18 + 24 = 55 tests passed, results identical for all three versions. Internal check, not independent review.

## SHA-256 of published files

```text
852775a4108b53d3a181916d82a4f1348d843944c43fd58c80b1df817993b2d4  simulator/v0.1/simulator.py
3c63092942dabe3c8d625a9263c1d7e795f4932bfa227abe87f7c52105f7d0be  simulator/v0.1/test_simulator.py
26b0ae6bbb6a9f7241dda8b7c611fcef403527aabcb66956d7141b1ceeae0c61  simulator/v0.2/simulator.py
949d5002c133f9e3258644e03bc72c69cc1ffab7f7788a0e578b18efbe42967d  simulator/v0.2/test_simulator.py
a1b07cb171c6aff9586873bb17ce2dead15b88276a7ad0d73aed0c30f8f7b023  simulator/v0.3/simulator.py
ee1ea1213b1cba1e1977bd3fe0354e268a1004e073a116672a885e648f976c0d  simulator/v0.3/test_simulator.py
5feb6969161cb89aeffcc77973d579465296c05680e174fedf290229c5078e72  evidence/simulator/v0.1-test_results-original.json
448499ac0cda31cbfa1bfe78b3add756c78588daf26d19b89075c68b0b6eb532  evidence/simulator/v0.2-test_results-original.json
5ff6d79e6ef3198817b465a6bcb7cf5482de5e1fdd89c2fb44a466a0265df081  evidence/simulator/v0.3-test_results-original.json
```
