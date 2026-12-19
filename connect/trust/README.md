# PAI Connect trust check for authority messages (step S3, protocol P-003)

This code implements [P-003](../../docs/protocols/P-003_trust_in_authority_messages.md) (version 1.0 with amendment 1). It checks whether a device can tell genuine messages from authorities and health personnel apart from false ones, using only keys and certificates stored before a crisis. It needs only the Python standard library.

| Item | Bytes | Format |
|---|---|---|
| Role certificate | 120 | version 1, issuer key ID 8, subject Ed25519 key 32, role 1, area 2, valid from 4, valid to 4 (minutes), serial 4, anchor signature 64 over `PAI-cert-v1` + the first 56 bytes |
| Revocation | 81 | version 1, issuer key ID 8, serial 4, time 4, anchor signature 64 over `PAI-revoke-v1` + the first 17 bytes |
| Authority message | 85 | capsule v1, kind 3, signed by the role key; the preset is a catalogue code |

A device shows an authority message as *verified* only when all of the following hold:
- a certificate exists for the sender's key;
- the certificate was issued by a stored anchor (chain depth 1);
- both signatures verify;
- the message's time lies within the certificate's validity and before any revocation;
- the message is fresh and not a replay;
- the code is permitted for the role, and the area matches.

Any other message is shown as *not verifiable* or *rejected*, together with a reason.

**The catalogue texts and the role policy in `trust.py` are placeholders.** They do not propose what Danish authorities should say or who may say it. The cryptography is the reference code from step S1. It is slow and not constant-time, so it is for specification and tests only.

```
python -m unittest discover -s connect/trust -v       # P-003 section 5 checks
python connect/trust/run_p003.py OUTPUT_DIR            # corpus, results, summary
```
