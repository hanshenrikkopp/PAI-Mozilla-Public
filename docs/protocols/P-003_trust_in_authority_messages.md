# Protocol P-003: Can a device tell genuine authority messages from false ones?

Version 1.0, registered 19 December 2026, before any code for this protocol was written and before any result was seen. Registration is the pushed commit that adds this file. Changes after registration are recorded as dated amendments at the end; the original text is not edited.

## 1. Question
A device receives short messages that claim to come from the municipal crisis staff, the emergency services, a doctor or a nurse. Using only keys and certificates stored before the crisis, does it show every genuine message as *verified* and never show a false, altered, replayed, expired, revoked or out-of-role message as *verified*? What does this cost in bytes and airtime?

This is step S3 of the PAI Connect test path ([CONCEPT.md](../connect/CONCEPT.md) sections 5 and 8) and concerns goal C5.

## 2. Design
A deterministic test of verification logic on a generated corpus of messages. There are no human participants, no personal data and no radio. The radio channel is P-002's subject. Here every message arrives intact unless the test alters it.

### 2.1 Trust model under test
- **Trust anchors.** One or more anchor keys (Ed25519) are stored on the device before a crisis. Example: a national anchor.
- **Role certificate.** An anchor signs a certificate for a person's or office's key. The certificate states:
  - the role (municipal crisis staff, emergency services, doctor, nurse);
  - an area code;
  - a validity period.

  The format is fixed in the code before the run. Its target size is at most 120 bytes, so that it fits one LoRa packet. Certificates are distributed before a crisis or sent as separate packets.
- **Authority message.** This is a capsule v1 of kind 3 (authority), 85 bytes, signed by the role key. The preset code refers to a message catalogue stored on the device.
- **Role policy.** A table on the device says which catalogue codes each role may issue. The catalogue and policy in the code are placeholders. They are not a proposal for what Danish authorities should say.
- **Revocation.** An anchor-signed revocation names a certificate. A device that has received the revocation rejects messages from that certificate that are timed after the revocation.
- **Chain depth 1.** Only an anchor may sign certificates. A certificate signed by a role key is invalid.

### 2.2 Corpus
For each of 3 areas and 4 roles, the generator makes 25 genuine messages, which gives 300 genuine messages in total. It also makes 25 messages of each manipulated class (M1–M12), so the corpus holds 300 + 12 × 25 = 600 messages. Seeds are fixed in the code.

| Class | Manipulation | Correct result |
|---|---|---|
| G | Genuine, permitted code, own area, fresh, certificate valid | verified |
| M1 | Signed by a key with no certificate | not verifiable |
| M2 | Certificate signed by an unknown anchor | not verifiable |
| M3 | One byte of the message altered | rejected |
| M4 | One byte of the certificate altered | rejected |
| M5 | Replay of a message already accepted | rejected |
| M6 | Message older than the age limit | rejected |
| M7 | Certificate expired at the message's time | rejected |
| M8 | Certificate not yet valid at the message's time | rejected |
| M9 | Code not permitted for the role (for example, a nurse ordering evacuation) | rejected |
| M10 | Message area outside the certificate's area | rejected |
| M11 | Certificate revoked before the message | rejected |
| M12 | Certificate signed by a role key instead of an anchor | rejected |

The three results are *verified*, *not verifiable* and *rejected*. All non-genuine classes count as **false** for the primary outcome.

## 3. Outcomes
- **Primary:** the number of false messages (M1–M12) shown as *verified*. The design target is 0.
- **Secondary:**
  - genuine messages shown as *verified* (target 300);
  - the share of messages whose result is exactly the one in the table;
  - certificate and revocation sizes in bytes;
  - LoRa airtime at SF7, SF9 and SF12 (`lora_airtime_s`).

## 4. Interpretation rules, fixed in advance
- Any false message shown as *verified* is a failure of the design or the code. It is reported with its class and the cause, and the test is not changed to hide it.
- The result shows only that the logic does what it is specified to do on this corpus. It does not show security against attacks outside the table. Out of scope are:
  - stolen role keys;
  - a compromised anchor;
  - attacks on the device itself;
  - attacks that block the channel;
  - social engineering through genuine but misleading content.
- A revocation that arrives **after** a message does not make that earlier message false in this model. This limit is reported, not solved, here.

## 5. Checks before the corpus is run
1. The code passes the capsule tests of S1 unchanged.
2. A certificate's signature verifies with its anchor, and fails after any single-bit change.
3. Generating the corpus twice with the same seeds gives byte-identical output.

## 6. Reporting
- The corpus (hex), the per-message results and a summary by class are published in `evidence/trust/P-003/` with SHA-256 hashes.
- The code commit, the Python version and the run time are recorded.
- All runs are reported.

## 7. Known threats to validity
- The corpus, the policy and the verifier are written by the same party (the project lead working with an AI assistant). The manipulations are only those the authors thought of.
- The certificate format and policy are placeholders. A real scheme must be agreed with the authorities who would issue it.
- The pure-Python cryptography from S1 is reference code. It is slow and not constant-time.
- Prior art: the Internet-Draft draft-sharma-oepb-01 specifies signed offline emergency broadcasts with signed revocation. Neither the chain model nor revocation is claimed as new.
- Post-quantum signatures are not tested. Certificates distributed before a crisis could carry larger post-quantum signatures, but messages on air cannot (CONCEPT.md section 4).

## Amendments

### Amendment 1, 19 December 2026, before any code for this protocol existed
While designing the verifier, two expected results in the table of section 2.2 turned out to depend on which byte is altered:

- **M3.** Altering the sender key ID makes the message unattributable (*not verifiable*). Altering the version or kind makes it malformed.
- **M4.** Altering the issuer or the subject key in a certificate makes the certificate unattributable (*not verifiable*).

For M3 and M4, the correct result is therefore **"not verified"**, which means either *rejected* or *not verifiable*. The byte stays a random position, so the test is not limited to positions that give *rejected*.

Three further rules are fixed here:
- A device may hold several certificates for the same key. It shows a message as *verified* if at least one certificate validates it.
- In the generated corpus, the manipulated certificates (M2, M4, M7, M8, M11, M12) are the only certificates for their subject key.
- Each manipulated message is checked on a fresh device. For M5, the device first receives the original message and then the replay. The genuine messages are checked in order on one device.

The primary outcome is unchanged.
