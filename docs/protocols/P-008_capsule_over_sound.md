# Protocol P-008: The signed capsule as data over sound through broadcast audio coding (test T2)

Version 1.0, registered 19 December 2026, before any code for this protocol was written and before any result was seen. Registration is the pushed commit that adds this file. Any change after registration is recorded as a dated amendment at the end; the original text is not edited.

This is test T2 from [LR-002](../literature/LR-002_pathways.md). In Denmark, DR and TV 2 must broadcast emergency messages (BEK 975/2020 as amended by BEK 1343/2025). Radio keeps working when internet and mobile networks are down, and many households have a battery radio. If a signed PAI message could be sent as short tones in a radio programme, a phone held near the radio could check that the message is genuine. This protocol tests the first link in that chain: does the message survive the audio coding that broadcasting uses?

## 1. Question
1. Can a signed capsule, coded as sound with ggwave, be decoded after lossy broadcast audio coding and added noise?
2. Which ggwave speed survives which codec and bit rate?
3. Can damaged audio ever give bytes that pass as a verified message when they are not the original?

## 2. Design

### 2.1 Messages
The four messages of [P-007](P-007_capsule_as_qr.md) are reused unchanged: M1 (85 B), M2 (133 B), M3 (205 B) and M4 (81 B).

ggwave carries at most 140 bytes per transmission. During setup it was seen to cut longer input to 140 bytes **without an error**. So:
- M3 is sent as two transmissions of 103 and 102 bytes, one after the other with 0.5 s of silence between them. A verified read of M3 needs both parts, joined in order.
- The project's code refuses to pass more than 140 bytes to ggwave.

### 2.2 Sound coding
ggwave 0.4.3 (MIT licence) with its three audible protocols: Normal (id 0), Fast (id 1) and Fastest (id 2). According to its README, ggwave uses multi-frequency FSK with tones from 1,875 Hz upwards in a 4.5 kHz band, and Reed-Solomon error correction. Output is mono at 48 kHz with ggwave volume 20. Ultrasonic protocols are left out, because broadcast coding cuts high frequencies.

### 2.3 Audio codecs
All are run with ffmpeg 6.1.1 at 48 kHz mono.

| Id | Codec | Bit rate | Why |
|---|---|---|---|
| PCM | none | | reference |
| MP2-128, MP2-96, MP2-64 | MPEG-1 Layer II (ffmpeg's native encoder) | 128, 96, 64 kbit/s | the codec of original DAB |
| AAC-64, AAC-48, AAC-32 | AAC-LC (ffmpeg's native encoder) | 64, 48, 32 kbit/s | the nearest open stand-in for DAB+ |
| OPUS-24, OPUS-12 | Opus (libopus) | 24, 12 kbit/s | an open, low-bit-rate reference |

DAB+ uses HE-AAC v2. No free encoder for it is available here: ffmpeg's native AAC encoder makes AAC-LC only. AAC-LC is therefore a stand-in, not DAB+ itself (see §7).

### 2.4 Noise and timing
After decoding the codec output, white Gaussian noise is added at a signal-to-noise ratio of ∞ (none), 20, 10 and 5 dB. The signal power is measured over the non-silent part of the clean ggwave signal. Before the signal, a random silence of 0–0.5 s is added, so the receiver does not start in step with the sender. Seeds 1–10 control the noise and the silence.

### 2.5 Grid
4 messages × 3 protocols × 9 codecs × 4 noise levels × 10 seeds = 4,320 decode attempts.

### 2.6 Verified read
A **verified read** requires three things:
1. ggwave returns the expected number of results (one, or two for M3);
2. the bytes equal the original;
3. the receiver check of P-007 §2.6 passes.

A **false verification** is a read where step 3 passes and step 2 fails.

## 3. Outcomes
- **Primary:** verified-read rate for each message, protocol, codec and noise level.
- **Safety:** the number of false verifications.
- **Secondary:**
  - airtime in seconds for each message and protocol;
  - decodes that returned bytes that were not the original.

## 4. Interpretation rules, fixed in advance
1. **Carries.** A protocol carries a message through a codec if its verified-read rate is at least 95 % at noise levels ∞ and 20 dB.
2. **Fastest that carries.** For each message and codec, the result is the fastest protocol that carries it. If no protocol carries the message, the result is "none".
3. **DAB-relevant verdict.** A protocol is called "suitable for DAB-like coding" for a message if it carries that message through all three MP2 rates and through AAC-64 and AAC-48.
4. **Safety.** The goal is zero false verifications. Any false verification is a defect and is reported with its run.

The 10 and 5 dB levels are reported but are not part of rule 1. They show where each protocol stops working.

## 5. Checks before the grid is run
1. Every message and protocol decodes with a verified read without codec or noise.
2. The 140-byte guard refuses longer input. A capsule cut to 140 bytes fails the receiver check.
3. The same seed gives byte-identical noisy audio.
4. **Tamper test.** One byte of each message is changed before sending. The audio decodes to the changed bytes without codec or noise, and the receiver check fails.
5. The codec round trip keeps the sample rate and roughly the length: it may add or remove at most 0.1 s.

## 6. Reporting
The following are published in `evidence/sim/P-008/` with SHA-256 hashes:
- raw per-attempt results;
- the summary;
- the code commit;
- the environment, including the library and ffmpeg versions.

All attempts are reported.

## 7. Known threats to validity
- **Real DAB+ is HE-AAC v2,** with spectral band replication and parametric stereo. This can change content above roughly 5–8 kHz, and ggwave's band reaches about 6.4 kHz. AAC-LC does not test this. A test with a real HE-AAC encoder, or a real DAB+ chain, is needed.
- **Real broadcasting adds more than coding.** Loudness processing, compression and limiting are not modelled. Neither is the path from the radio's loudspeaker through the room to the phone's microphone: echo, background noise and frequency response.
- White noise is a crude model of reception and room noise.
- **Only one sound modem is tested.** Others, such as those used in amateur radio, may do better.
- **The broadcaster side is not covered.** Whether a broadcaster would air such tones, and how listeners would react to them, is not tested. These are organisational and user questions.

## Amendments

### Amendment 1, 19 December 2026, before the grid was run
The checks of §5 were run with the new code, and check 1 failed. No grid result had been seen.

**What was found:**
- With the Normal protocol, ggwave does not decode the first half of M3 (103 bytes), even from clean audio with no codec and no noise. The second half decodes.
- With 60 random payloads for each of five sizes (60–140 bytes), Normal failed on clean audio for 0–4 of 60 payloads. Fast and Fastest failed for none.
- This is a property of the modem for certain payloads. It is not a fault in the test harness.
- In the same investigation, the first half of M3 also failed with Fast when its sound began at the very first sample of the recording. A real receiver never starts in step with the sender.

**Changes:**
1. Each transmission now begins with 0.5 s of silence (pre-roll) from the sender, before the random 0–0.5 s of §2.4.
2. Check 1 now requires a verified read on clean audio for every message and protocol **except M3 with Normal**. For that pair, it requires that the failure is reproduced.
3. The grid is run as registered, including M3 with Normal. Its result is reported as it comes out.

The rules in §4 are unchanged.

## Correction notes
These notes do not change the method, the code or the results. The original text above is kept as registered.

### Correction note 1, 19 December 2026 (local integration review)
- **How "registered" should be read.** The opening paragraph says the protocol was registered "before any code for this protocol was written". The repository shows the order of the commits, not when the code was written. The protocol was committed in `8fa6d70` (17:30:35 UTC), the code in `8f3bbbf` (17:33:03 UTC, 148 s later) and the evidence in `e2abd12` (17:34:21 UTC), all on 19 December 2026 and in the same AI-assisted session. The order of protocol, code and run is documented. That the code was not drafted before the protocol commit cannot be shown, and the short gap makes it unlikely. This is not independent pre-registration (see [RESEARCH_DASHBOARD.md](../RESEARCH_DASHBOARD.md)).
