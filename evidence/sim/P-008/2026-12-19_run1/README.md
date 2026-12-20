# P-008 run 1, 19 December 2026

- **Protocol:** [P-008](../../../../docs/protocols/P-008_capsule_over_sound.md) v1.0, registered in commit `8fa6d70`, with amendment 1 made before the grid was run.
- **Code:** commit `8f3bbbf`, frozen before this run; the `connect/` folder was clean.
- **Environment:** Linux, Python 3.13.18, ggwave 0.4.3, ffmpeg 6.1.1 (Ubuntu), NumPy 2.3.5; 4 worker processes.
- **Run:** started 17:33:08 UTC and took 33 s. All 4,320 decode attempts completed.

**These are results with simulated audio: codec round trips and white noise. No real radio, loudspeaker or microphone was used, and no HE-AAC (DAB+) encoder.**

| File | SHA-256 |
|---|---|
| `runs.jsonl` | `c93c401669d41d5b7da5c8ae5824f93ca5c72a1e2bf858111e8b714b85e730e3` |
| `summary.md` | `d110c53d17fa355a5e51c641fe975118675901070d0300ea925b3ad9ca45486d` |
| `environment.json` | `dccabf8d27314685d06bad58259be8a810bd007da875fba0f14e87bb4271b0da` |

## Pre-registered verdicts (P-008 §4)
- **Airtime** with the Fastest protocol is 3.2–4.7 s for M1, M2 and M4, and 8.1 s for M3, which needs two transmissions. Normal takes about 2.5 times as long.
- **Rule 2, fastest protocol that carries the message:**
  - M2 and M4 are carried by Fastest through every codec, including Opus at 12 kbit/s.
  - M1 is carried by Fastest through every codec except AAC-64. There, Fastest read 90 % with no noise, so the fastest protocol that carries it is Fast.
  - M3 is carried through PCM, MP2-128, AAC-64, AAC-48 and both Opus rates. It is carried through **no** protocol at MP2-96, MP2-64 or AAC-32.
- **Rule 3, suitable for DAB-like coding:**
  - M4: all three protocols.
  - M2: Fastest.
  - M1: no protocol. Each protocol had one cell at 90 % or below (for example, Fastest at AAC-64 with no noise).
  - M3: no protocol.
- **Rule 4, safety:** **0 false verifications.** One decode gave wrong bytes: M3, Fast, MP2-128, no noise, seed 9. Re-running it showed what happened. ggwave returned the first part correctly, and then a spurious 1-byte payload in place of the second part. The joined bytes failed the receiver check, so the error was caught.

## Reading the results (interpretation, not pre-registered)
- **Single-frame messages survive.** The status capsules (M1, M2) and the revocation (M4) are each one ggwave frame. They come through MP2 and AAC at broadcast bit rates in at least 90 % of attempts in every cell, and the Fastest protocol takes 3–5 s. This supports going on to a real chain: an HE-AAC encoder, then a radio, then a microphone.
- **Two-frame messages are fragile.** The authority bundle M3 has two frames, and both must arrive. It failed in several codecs. A design that keeps every message to one frame of at most 140 bytes would remove this weakness. One way is to send the certificate separately and in advance, so that the authority message itself (85 B) travels alone.
- **ggwave can return wrong data.** In the M3 case above, it returned a spurious payload, and it silently cuts input longer than 140 bytes (P-008 §2.1). Its error correction is therefore no guarantee. The signature check is what protects the user, as in P-007.
- **The no-noise column is sometimes worse than 20 dB.** For example, M1 with Normal at MP2-64 read 60 % with no noise and 100 % at 20 dB. In the no-noise column, only the random start offset varies. A plausible but untested explanation is that ggwave's start detection depends on how the signal lines up with its analysis frames, and that a little noise smooths this out. This should be tested before any field trial.
- **The first half of M3 does not decode with Normal, even on clean audio** (amendment 1). So the M3 rows for Normal mostly show this modem fault, not the codecs.
