# Protocol P-007: The signed capsule as a QR code (test T1, software part)

Version 1.0, registered 19 December 2026, before any code for this protocol was written and before any result was seen. Registration is the pushed commit that adds this file. Any change after registration is recorded as a dated amendment at the end; the original text is not edited.

This is test T1 from [LR-002](../literature/LR-002_pathways.md), section on next tests. The number P-006 is kept for test T3, as LR-002 says.

## 1. Question
A capsule (see `connect/capsule/README.md`) is small enough for one LoRa packet. The same bytes could also travel without any radio: printed on a notice, shown on a help point's screen, or shown on one phone and read by another. This protocol asks:
1. Which QR symbol size does each PAI message need, with binary encoding and with Base45 text encoding?
2. How well do these symbols survive common image damage, for each QR error-correction level?
3. Can a damaged symbol ever give bytes that pass as a verified message when they are not the original?

This protocol is a software test with synthetic images. It does not test real cameras, phones or prints. That is the bench part of T1, which comes later and needs phones.

## 2. Design

### 2.1 Messages
| Id | Message | Size |
|---|---|---|
| M1 | Status capsule, clear text ("Er OK"), signed | 85 B |
| M2 | Status capsule, encrypted to one recipient, signed | 133 B |
| M3 | Authority message followed by its certificate (the C5 bundle a help point would post) | 85 + 120 = 205 B |
| M4 | Certificate revocation | 81 B |

All keys come from fixed seeds, so the messages are the same on every run.

### 2.2 Encodings
- **B (binary):** the bytes in QR byte mode.
- **A (Base45):** the bytes as Base45 text (RFC 9285) in QR alphanumeric mode. This is how the EU Digital COVID Certificate carried signed data in QR codes.

### 2.3 Error-correction levels
L, M, Q and H. For each message, encoding and level, the encoder chooses the smallest QR version (micro QR not allowed) and is not allowed to raise the level on its own.

### 2.4 Rendering
Black modules on white, 4 pixels per module, a quiet zone of 4 modules, 8-bit greyscale.

### 2.5 Damage
Each kind of damage is applied alone, at four levels. Level 0 is the clean image.

| Family | Level 0 | Level 1 | Level 2 | Level 3 |
|---|---|---|---|---|
| Blur (Gaussian, σ in modules) | 0 | 0.3 | 0.5 | 0.7 |
| Noise (Gaussian, σ in grey levels, clipped to 0–255) | 0 | 40 | 80 | 120 |
| Occlusion (one square of random black or white, placed at random inside the symbol, as a share of the symbol's area) | 0 % | 4 % | 8 % | 16 % |
| Low resolution (box downscale to this many pixels per module) | 4 | 2 | 1.5 | 1.2 |

Each cell is run with seeds 1–30. Seeds control the noise, the square's place and colour, and nothing else.

In total: 4 messages × 2 encodings × 4 levels × 4 families × 4 damage levels × 30 seeds = 15,360 decode attempts.

### 2.6 Decoding and verification
Each image is decoded with zxing-cpp. A **verified read** requires three things:
1. the decoder returns one result;
2. the bytes, after Base45 decoding for A, equal the original bytes;
3. the receiver check passes:
   - for M1, `Receiver.receive` gives ACCEPTED (M2 is checked by the intended recipient);
   - for M3, the device accepts the certificate and gives "verified" for the message;
   - for M4, `Device.add_revocation` returns True.

A **false verification** is a read where step 3 passes and step 2 fails.

### 2.7 Software
Only free, open-source software is used. Each licence was checked in the project's own repository on 19 December 2026:
- segno 1.6.6 (BSD-3-Clause) encodes the QR codes;
- zxing-cpp 3.2.2 (Apache-2.0) decodes them;
- NumPy (BSD-3-Clause) and Pillow (MIT-CMU) handle the images.

Exact versions are pinned in a requirements file in the code folder. Base45 is written by the project. The capsule and trust code are reused unchanged.

## 3. Outcomes
- **Primary:** verified-read rate for each message, encoding, level, family and damage level.
- **Safety:** the number of false verifications.
- **Secondary:**
  - QR version and modules per side;
  - printed side length at 0.5 mm per module, quiet zone included;
  - decode attempts where the decoder returned bytes that were not the original (caught by the checks).

## 4. Interpretation rules, fixed in advance
1. **Size.** For each message, the encoding that gives the smaller QR version at level M is called the more compact. A tie is reported as a tie.
2. **Robust.** A setting (encoding and level) is robust for a message if its verified-read rate is at least 95 % at damage levels 1 and 2 in all four families.
3. **Recommended setting.** For each message, the recommended setting is the robust setting with the smallest QR version. A tie goes to the higher error-correction level, and then to binary encoding. If no setting is robust, the protocol reports "no robust setting" for that message.
4. **Safety.** The safety goal is zero false verifications. Any false verification is reported as a defect, with the run that produced it.

Damage level 3 is reported, but it is not part of rule 2. It shows where each setting stops working.

## 5. Checks before the grid is run
1. The Base45 code reproduces the examples in RFC 9285 section 4.3, and decoding reverses encoding for 1,000 random byte strings.
2. At damage level 0, all 32 combinations of message, encoding and level give a verified read.
3. The same seed gives byte-identical damaged images.
4. **Tamper test.** For each message, one byte is changed before encoding. The QR code is then read correctly, but the receiver check must fail. This shows that the check, not the QR code, guards trust.

## 6. Reporting
The following are published in `evidence/sim/P-007/` with SHA-256 hashes:
- raw per-attempt results;
- the summary;
- the code commit;
- the environment, including library versions.

All attempts are reported.

## 7. Known threats to validity
- The images are synthetic. Real cameras add perspective, glare, focus, motion and uneven light. Real prints add paper, ink and wear. None of these are modelled.
- Phones usually decode with other software, such as Google ML Kit on Android and Apple's Vision framework on iPhone. These may do better or worse than zxing-cpp. The bench part of T1 is needed for this.
- Each kind of damage is applied alone. Real damage is mixed.
- The damage levels were chosen by the author. They are not taken from a standard.
- The protocol says nothing about how readers understand or use a QR code on a notice. That needs a user study.

## Amendments
None.

## Correction notes
These notes do not change the method, the code or the results. The original text above is kept as registered.

### Correction note 1, 19 December 2026 (local integration review)
- **How "registered" should be read.** The opening paragraph says the protocol was registered "before any code for this protocol was written". The repository shows the order of the commits, not when the code was written. The protocol was committed in `b77a489` (17:25:45 UTC), the code in `ecc8205` (17:27:48 UTC, 123 s later) and the evidence in `a84b2bd` (17:28:43 UTC), all on 19 December 2026 and in the same AI-assisted session. The order of protocol, code and run is documented. That the code was not drafted before the protocol commit cannot be shown, and the short gap makes it unlikely. This is not independent pre-registration (see [RESEARCH_DASHBOARD.md](../RESEARCH_DASHBOARD.md)).
