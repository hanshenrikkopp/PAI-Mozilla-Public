# Isolated synthetic fixture test run – candidate 0.2

Date: 17 December 2026 (UTC date in execution environment).
Runtime: Python 3.12.16; Linux x86_64; standard library only. Two runs in separate processes in same environment, 15/15 each; same test names/results after ignoring elapsed time. Not independent external review.

## Exact inputs
- `demo/model.py`: SHA-256 `283644003d3154a3f1f6b897e70517905cb8246c3341ef7c15daaf25f91af609`
- `demo/test_model.py`: SHA-256 `67f141a616194fbf3f168407085b817a86b478654fda0c82ad7105c57c30f1a7`

Inputs are embedded fictional flags and graph edges in test_model.py. No external files or actual message delivery.

## Command and output
```text
cd demo
python -m unittest -v test_model
test_01_allowed_fixture (test_model.SyntheticModelTests.test_01_allowed_fixture) ... ok
test_02_unknown_issuer (test_model.SyntheticModelTests.test_02_unknown_issuer) ... ok
test_03_integrity_failure (test_model.SyntheticModelTests.test_03_integrity_failure) ... ok
test_04_expiry_boundary (test_model.SyntheticModelTests.test_04_expiry_boundary) ... ok
test_05_after_expiry (test_model.SyntheticModelTests.test_05_after_expiry) ... ok
test_06_citizen_only (test_model.SyntheticModelTests.test_06_citizen_only) ... ok
test_07_enterprise_only (test_model.SyntheticModelTests.test_07_enterprise_only) ... ok
test_08_isolated_networks (test_model.SyntheticModelTests.test_08_isolated_networks) ... ok
test_09_authorized_shared_path (test_model.SyntheticModelTests.test_09_authorized_shared_path) ... ok
test_10_no_opt_in (test_model.SyntheticModelTests.test_10_no_opt_in) ... ok
test_11_private_traffic_not_forwarded (test_model.SyntheticModelTests.test_11_private_traffic_not_forwarded) ... ok
test_12_relay_without_power (test_model.SyntheticModelTests.test_12_relay_without_power) ... ok
test_13_endpoint_receipt_distinct (test_model.SyntheticModelTests.test_13_endpoint_receipt_distinct) ... ok
test_14_receipt_without_path_rejected (test_model.SyntheticModelTests.test_14_receipt_without_path_rejected) ... ok
test_15_unknown_endpoint (test_model.SyntheticModelTests.test_15_unknown_endpoint) ... ok

----------------------------------------------------------------------
Ran 15 tests in 0.001s

OK

python model.py
SYNTHETIC EXERCISE ONLY — not an emergency tool or security verification
{'fixture_status': 'synthetic-allowed', 'guidance': 'Training exercise: read the practice notice and choose whether to seek clarification.', 'notice': 'Practice notice: fictional exercise only.'}
isolated {'state': 'no-path', 'hops': None}
authorized opt-in {'state': 'route-only-pending', 'hops': 2}
```

## Limits
Test criteria are assertions in the versioned tests. Result is model behavior only, not validation of a real AI, data protection, authority authentication, radio, real connectivity, accessibility, or human outcomes. Explicit simulated receipt and route-only states remain distinct.
