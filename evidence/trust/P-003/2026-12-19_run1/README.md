# P-003 run 1, 19 December 2026

Protocol: [P-003](../../../../docs/protocols/P-003_trust_in_authority_messages.md), version 1.0 with amendment 1. Code: commit `4ad350c`, frozen before this run; `connect/` was clean. Linux, Python 3.13.18. Started 14:35:31 UTC, took 7.3 s, and checked 600 messages.

## Result
- **Primary:** 0 of 300 false messages were shown as *verified*.
- 300 of 300 genuine messages were shown as *verified*.
- 600 of 600 results were as specified. Per-class counts and the verifier's reasons are in `summary.md`.

## What this does and does not show
- **It shows** that the verification logic does what it is specified to do for the 12 kinds of false message listed in P-003 §2.2, on this corpus.
- **It is expected by construction.** The same party wrote the manipulations and the verifier. A result of 0 shows that the code is consistent with its specification. It is not evidence of security against attacks outside the table.
- **Out of scope, as stated in the protocol:**
  - stolen role keys;
  - a compromised anchor;
  - attacks on the device;
  - blocking the channel;
  - misleading content in genuine messages;
  - a revocation that arrives after the message.
- **The policy and catalogue are placeholders.** A real scheme must be agreed with the authorities who would issue certificates.

## Sizes (calculated)
| Item | Bytes | SF7 | SF9 | SF12 |
|---|---|---|---|---|
| Authority message | 85 | 0.15 s | 0.49 s | 3.45 s |
| Role certificate | 120 | 0.20 s | 0.64 s | 4.60 s |
| Revocation | 81 | 0.14 s | 0.47 s | 3.45 s |

All three fit one LoRa packet. Certificates are meant to be stored before a crisis, but each one can also be sent over the air as a single packet.

## Files and SHA-256
```
838920a1adb7eaea8bbed82b8ee617ddf46acd73397040e76a91825c4497e4fd  corpus.jsonl
1c1c8626d8bae4914369f43760ddb653bd81404c64ffcbe9c5d82b663a3be75f  results.jsonl
656be566feaf403f734103dd8ce62ac1c07fbd20c6487ff8c90c7a09a3bdfd2e  summary.md
ed638a24f6f6781a660771e9f132dbf5234c1c671e06e124e78a502a4ea26520  environment.json
```

## Reproduce
```
git checkout 4ad350c
python connect/trust/run_p003.py OUTPUT_DIR
```
The `corpus.jsonl`, `results.jsonl` and `summary.md` files must be byte-identical to these.
