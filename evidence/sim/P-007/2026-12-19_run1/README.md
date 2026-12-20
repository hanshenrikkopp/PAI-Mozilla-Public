# P-007 run 1, 19 December 2026

- **Protocol:** [P-007](../../../../docs/protocols/P-007_capsule_as_qr.md) v1.0, registered in commit `b77a489`.
- **Code:** commit `ecc8205` (17:27:48 UTC), frozen before this run; the `connect/` folder was clean.
- **Environment:** Linux, Python 3.13.18, segno 1.6.6, zxing-cpp 3.2.2, NumPy 2.3.5, Pillow 12.0.0.
- **Run:** started 17:27:52 UTC and took 13 s. All 15,360 decode attempts completed.

**These are results with synthetic images, not with phones, cameras or prints.**

| File | SHA-256 |
|---|---|
| `runs.jsonl` | `65347af80be8118f8c2a14e17ace40f9cae67d248b25a0917cb3bad6c4fb1a56` |
| `symbols.json` | `45537e8191ca94d4d69f1435fbad28169c93b59a26a6f5f8e488993b308b3e23` |
| `summary.md` | `ad0f7448faa41cc762f8c66e0037d46c253d7e476a7c37d8777c6c6b3dc342ad` |
| `environment.json` | `b4e4168d9ebb9ffdb1ffccb8bd8af29aff82f8982536639f511ab80d4b131d9d` |

## Pre-registered verdicts (P-007 §4)
1. **Size.** Binary and Base45 gave the same QR version at level M for all four messages, so the rule gives a tie for each. At level M the symbols are version 6 (M1, 85 B), 8 (M2, 133 B), 10 (M3, 205 B) and 5 (M4, 81 B). Printed at 0.5 mm per module with the quiet zone, they are 22.5–32.5 mm wide.
2. **Robust.** No setting was robust for any message.
3. **Recommended setting.** "No robust setting" for all four messages.
4. **Safety.** There were **0 false verifications** in 15,360 attempts. The decoder never returned bytes that differed from the original: it either read the symbol exactly or returned nothing.

What failed rule 2:
- **Noise at level 2** (σ = 80 grey levels per pixel) gave 0 % in every setting. At level 1 (σ = 40), rates were 83–100 %.
- **Occlusion at level 1** (4 % of the area covered) gave 63–100 %. No setting reached 95 % at both levels 1 and 2.
- **Blur** was all-or-nothing: 100 % or 0 %. Levels L and M often failed at σ = 0.5 module, while Q and H read every image up to that level.
- **Low resolution** was also all-or-nothing, and not monotonic. For example, M1 binary at level Q read 0 % at 1.5 pixels per module but 100 % at 1.2.

## Reading the results (interpretation, not pre-registered)
- The safety result is the one that matters most for C5. A damaged QR code did not produce a false message. In addition, the tamper check (P-007 §5.4) showed that a changed byte is read correctly from the QR code and then rejected by the receiver check. Trust rests on the signature, not on the QR code.
- The damage levels were chosen in advance without calibration. Independent noise of σ = 80 on every pixel at 4 pixels per module is probably far harsher than a phone camera, which sees many pixels per module and smooths the image. This is a guess and has not been measured. The bench test with phones has to settle it.
- The all-or-nothing and non-monotonic pattern for blur and low resolution means that, for these families, the 30 seeds do not vary anything. One rendering decides the result. A plausible but untested explanation is how the module grid lines up with the pixel grid after scaling. Future runs should vary the scale and offset at sub-pixel level.

## Exploratory analysis (post hoc, not a verdict)
If the noise family is left out of rule 2, three settings would pass, all for M3 (the authority bundle):
- binary, level Q (version 13);
- binary, level H (version 15);
- Base45, level H (version 15).

No setting would pass for M1, M2 or M4, because occlusion at level 1 or 2 stayed below 95 %. This analysis was done after seeing the results. It must not be read as a recommendation.
