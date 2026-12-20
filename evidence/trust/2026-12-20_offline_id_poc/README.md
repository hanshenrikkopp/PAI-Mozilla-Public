# Offline identity proof of concept, run 20 December 2026

Exploratory engineering measurement for sprint 01 WP2; not a pre-registered hypothesis test. Code: `connect/trust/offline_id_poc.py`, tests `connect/trust/test_offline_id_poc.py` (7 tests). Synthetic data only.

Run: `python connect/trust/offline_id_poc.py evidence/trust/2026-12-20_offline_id_poc` on the AI assistant's container (x86, 4 cores, Python 3.13, `cryptography` 50.0.1 with OpenSSL-backed Ed25519 and ML-DSA). Timings are from that container, not from phones or microcontrollers. `cryptography` is not yet pinned in any requirements file of the repository; that must be fixed before anyone else reruns this.

Contents of `offline_id_poc.json`: per signature scheme the sizes of signature, credential and a presentation disclosing 2 of 5 claims, LoRa frames (255 B) and SF9/125 kHz airtime, presentations per hour at 1 % duty cycle, sign/verify medians; signed status lists for 10k–1M entries; days for an epidemic (gossip) model to bring a new status list to 50/90/99 % of 1,000 devices at 0.5, 2 and 10 contacts per day.

Main numbers: a hybrid Ed25519 + ML-DSA-44 presentation is 2,756 B (12 frames, 14 s at SF9, 2 per hour per device at 1 %), against 336 B for Ed25519 alone. A signed status list for 1M credentials with 1 % revoked is 16 kB (66 frames, 2.3 h of a help point's duty cycle). Gossip spread at 0.5 contacts/day takes 7–9 days to reach half of the devices.

Not constant time, not audited, not a protocol proposal.
