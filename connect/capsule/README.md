# PAI Connect capsule, format version 1 (step S1)

Status: **draft for review, 19 December 2026.** Simulation and test code only. Nothing here has been sent over a radio.

This folder turns the draft capsule in [docs/connect/CONCEPT.md](../../docs/connect/CONCEPT.md) section 4 (pull request #17) into a precise format, a reference implementation and tests. It serves goals C2 (preset crisis messages), C4 (simple two-way messages) and part of C5 (verifiable senders). The trust chain for authorities and health personnel is step S3 and is not in this step.

## What a capsule is

One short crisis message, signed by its sender, small enough for a single LoRa packet (at most 255 bytes). A preset such as *Er OK* is one byte, so almost all of the size is the signature, which is what lets a receiver trust the message.

## Layout

All integers are big-endian.

| Offset | Bytes | Field | Notes |
|---|---|---|---|
| 0 | 1 | Version (high 4 bits) and kind (low 4 bits) | Version 1. Kind: 0 status, 1 reply, 2 receipt, 3 authority |
| 1 | 1 | Flags | Bit 0 encrypted, bit 1 priority, bit 2 receipt requested. Other bits must be 0 |
| 2 | 4 | Message ID | Random per message; used for receipts and replay detection |
| 6 | 4 | Time | Minutes since 1970-01-01 00:00 UTC |
| 10 | 8 | Sender key ID | First 8 bytes of SHA-256 of the sender's Ed25519 public key |
| 18 | 2 | Area | Coarse area code for routing; encoding to be decided in S2 |
| 20 | 4 | Related message ID | **Replies and receipts only** |
| … | 1 | Preset code | Clear-text body |
| … | 49 | Ephemeral X25519 key (32), encrypted preset (1), tag (16) | Encrypted body, instead of the clear one |
| end − 64 | 64 | Ed25519 signature | Over the ASCII string `PAI-capsule-v1` followed by every byte before the signature |

Encryption (when bit 0 is set): the sender makes a fresh X25519 key pair for each message and computes a shared secret with the recipient's X25519 public key. HKDF-SHA-256 (salt = ephemeral public key ‖ recipient public key, info = `PAI-capsule-v1 key+nonce`) gives a 32-byte key and a 12-byte nonce for ChaCha20-Poly1305. The header and the ephemeral key are authenticated as associated data.

## Sizes and airtime

From `python connect/capsule/capsule.py`. Airtime is **calculated** with the formula in Semtech AN1200.13 (125 kHz, coding rate 4/5, 8 preamble symbols, explicit header, CRC on), not measured.

| Capsule | Bytes | SF7 | SF9 | SF11 | SF12 |
|---|---|---|---|---|---|
| Status, clear | 85 | 0.15 s | 0.49 s | 1.89 s | 3.45 s |
| Status, encrypted | 133 | 0.22 s | 0.70 s | 2.79 s | 5.09 s |
| Reply or receipt, clear | 89 | 0.15 s | 0.49 s | 1.97 s | 3.61 s |
| Reply or receipt, encrypted | 137 | 0.23 s | 0.72 s | 2.87 s | 5.25 s |

**Change from the concept draft.** The draft counted 145 bytes for an encrypted capsule, including a 12-byte nonce on the air. Because every encrypted capsule uses a fresh ephemeral key, the nonce can be derived from the key agreement instead of sent, which saves 12 bytes (133). The cost: if a device's random number generator failed and repeated an ephemeral key for the same recipient, key and nonce would repeat. A random nonce would not protect against that case either, because the key would also repeat. Devices must therefore use a sound random source; this is a requirement, recorded here.

## Preset codes (open for decision)

| Kind | Code | Text | Rule |
|---|---|---|---|
| Status | 0x01 | Er OK | |
| Status | 0x02 | Hjælp ønskes | |
| Status | 0x03 | Mangler medicin | **Health information: may only be sent encrypted** to a chosen recipient |
| Status | 0x04 | Akut hjælp ønskes | |
| Reply | 0x01 | Hjælp er på vej | |
| Reply | 0x02 | Kan ikke hjælpe lige nu | |
| Receipt | 0x00 | Modtaget | |

The four status codes are the project lead's examples. The reply texts are placeholders written for the tests. The final list and wording are for the project lead and future users to decide, ideally with people who will use it.

## What a receiving device checks, in order

1. **Layout**: version, kind, known flags and exact length. Otherwise *malformed*.
2. **Sender**: the key ID must belong to a contact stored before the crisis. Otherwise *not verifiable* (never shown as verified).
3. **Signature** with that contact's key. Otherwise *rejected*.
4. **Freshness**: not older than 24 hours and not more than 5 minutes in the future (both parameters).
5. **Replay**: the same sender and message ID is accepted once. The memory keeps entries for the age limit only; older capsules fail step 4.
6. **Content**: an encrypted capsule must decrypt with this device's key (otherwise *encrypted for someone else*), and a clear capsule must not carry health information (*rejected* even if correctly signed).

Order matters. The signature is checked before the replay memory is updated, so a forged capsule cannot block a genuine one (tested). A relay can call `parse()` to check the layout and forward the capsule without any keys, as the concept requires.

## Tests

`python -m unittest discover -s connect/capsule -v` runs 26 tests in about 2 seconds:

- **Published test vectors** for the primitives: the first 32 vectors of the widely used Ed25519 `sign.input` test set, the 3 X25519 vectors that their source labels as RFC 7748 section 5.2, and 5 ChaCha20-Poly1305 vectors from OpenSSL's test set, including one that must fail. See [vectors/third_party/NOTICE.md](vectors/third_party/NOTICE.md) for their source and licence.
- **Independent cross-check** with the `cryptography` package (OpenSSL) on 25 random inputs per primitive, when that package is installed. CI installs it in one job; elsewhere the test is skipped and says so.
- **Capsule behaviour**: sizes, round trips for every preset, replies and receipts, the health-information rule at both sender and receiver, encryption hiding the preset from other receivers, a flip of the lowest and highest bit in every byte of a clear and an encrypted capsule (all rejected), truncation and extension, unknown version, kind and flags, a forged sender key ID, an unknown sender, replay, expiry, future time and pruning of the replay memory.
- **Capsule test vectors** in [vectors/capsule_v1.json](vectors/capsule_v1.json): six capsules made with keys derived from public seeds, so that another implementation (for example on a microcontroller) can be checked against this one. The test regenerates them and requires an exact match.

## Reference code only

[primitives.py](primitives.py) implements Ed25519, X25519, ChaCha20-Poly1305 and HKDF in plain Python from the RFCs, so that the repository keeps needing only the standard library and so that every step can be read. It is **slow and not constant-time**, so it would leak timing information about secret keys. It must not protect real people. A device should use an audited open-source library such as libsodium (ISC licence) or Monocypher (BSD-2-Clause or CC0); these licences are stated from the projects' own descriptions and must be checked in their repositories before use, as the project's software rule requires.

## Known limits and open questions

- **Metadata in clear.** Kind, time, area and sender key ID are visible to everyone in range, also for encrypted capsules. Anyone who knows a person's key can see *that* they sent something, when and roughly where. Hiding the sender would cost bytes (for example, encrypting the key ID too) and makes relays unable to rate-limit per sender. To be weighed in S2 and S3.
- **Clock.** Freshness needs a roughly correct clock. Sources in a crisis (GNSS, time from trusted neighbours, the last known time) are not yet designed.
- **Replay memory** must survive a restart, or replays become possible after a reboot within 24 hours. Not implemented here.
- **Message ID collisions.** With 32 random bits, a sender who sends 100 messages in 24 hours has a chance of about 1 in 860,000 of repeating an ID (birthday bound n²/2³³), which would make a receiver drop the second message as a replay. Acceptable for presets; to be revisited if volumes grow.
- **Post-quantum signatures do not fit** (concept section 4). This format uses Ed25519 and is not post-quantum secure.
- **Amateur bands.** Encrypted capsules must not be sent on amateur bands (ITU RR 25.2A). The clear capsule is signed, not encrypted; whether signed traffic is acceptable there is one of the questions in the decision paper (pull request #18).
- **Authority messages** (kind 3) are defined in the layout but their trust chain, roles and message catalogue belong to step S3.

## Reproduce

```
python connect/capsule/capsule.py                 # sizes and airtime
python -m unittest discover -s connect/capsule -v # tests (standard library only)
python connect/capsule/capsule.py --write-vectors # regenerate vectors/capsule_v1.json
```
