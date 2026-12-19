# P-014 run 1: short-range HF paths in and around Denmark, WSPR data Dec 2025 – Nov 2026

Protocol: [P-014](../../../../docs/protocols/P-014_hf_short_range_wspr.md), registered in `0075e7f` before any outcome data were downloaded. Code frozen in `6cd9ba4` before the download. Downloaded 20 December 2026 (UTC) from db1.wspr.live: 180 files, 1,179,428 rows. Raw files are kept outside the repository (licence not checked); their query texts, row counts and SHA-256 hashes are in `download_manifest.json`. No call sign is in any file here.

Re-running `p014_analyse.py` on the same raw files gave byte-identical outputs (hashes in `SHA256SUMS`).

## Size
- 742 stations in the region box, 1,760,598 pair-hours.
- 1,421 cells (band × distance class × season × UTC hour); 1,291 had enough data (≥ 30 pair-hours and ≥ 5 pairs).
- d3 (300–500 km) on 60 m and 160 m had too few pairs in most hours.

## Hypotheses (as registered)
| | Result | Verdict |
|---|---|---|
| H1: winter night (00–05 UTC), 80 m > 40 m for d1 and d2 | d2: 80 m higher in 6 of 6 hours, intervals separated in 6. d1: 80 m higher in 5 of 6, separated in 0. | **Not supported** (fails for d1) |
| H2: summer midday (10–14 UTC), 40 m ≥ 80 m for d2 | 40 m ≥ 80 m in 0 of 5 hours (80 m 0.32–0.40, 40 m 0.14–0.20) | **Not supported** |
| H3: no band ≥ 0.9 at every hour for d1 in every season | Lowest hourly fraction per season, d1: 80 m 0.14–0.19, 60 m 0.006–0.06, 40 m 0.017–0.08, 30 m 0.008–0.04 | **Supported**, but see the limitation below |

## Main observations (from `success_by_hour.csv`)
- **80 m was the steadiest band at Danish distances.** In every season its hourly success fraction stayed within 0.14–0.52 for d1 (30–150 km) and 0.21–0.50 for d2 (150–300 km). It never fell to zero.
- **40 m has a night-time skip zone at 150–300 km.** In winter, 00–05 UTC, the d2 fraction on 40 m was 0.007–0.028, against 0.22–0.31 on 80 m. By day 40 m reached 0.19–0.30 for d2.
- **60 m and 160 m** reached the highest single-hour fractions for d1 (60 m up to 0.50 in winter, 160 m up to 0.77 in summer), but with few pairs (≤ 61 and ≤ 57), and 60 m had hours as low as 0.006–0.063 (night or early morning) in every season.
- **SNR:** of successful 80 m spots at d1 in winter and summer, 24–44 % had SNR ≥ −10 dB, depending on time of day; 2–10 % had ≥ 0 dB (`snr_by_block.csv`). On 60 m in winter at night (21–02 UTC) the median was −24 to −25 dB and almost no spot reached −10 dB.

## What this does and does not show
- It shows **observed physical function** of real, low-power amateur stations over 12 months. It is not a test of PAI equipment, antennas or data modes, and says nothing about what is permitted.
- The direction of the findings fits the expectation that a help-point HF network needs at least two bands (80 m at night, 80 m or 60 m/40 m by day), with 80 m as the backbone. This is an interpretation, not a tested hypothesis.

## Limitation found during the analysis (not in the protocol)
The success fractions are low everywhere, even for 30–150 km on the best band. A likely cause is that many WSPR stations **hop between bands** from one 2-minute cycle to the next, so a station counted as "active on 80 m in that hour" may have listened or sent on 80 m for only part of the hour. The "both active" rule does not correct for this. The fractions are therefore best read as **lower bounds and as relative comparisons between bands and hours**, not as the share of time a dedicated link would work. For the same reason the 0.9 threshold in H3 was not informative: no band could have reached it with this measure. This was noticed after seeing the results and is recorded as such; a follow-up should restrict to stations that stay on one band for the whole hour (a new protocol, not an amendment).

## Other limitations (from the protocol)
Presence-only data; low power and non-NVIS antennas; the region box includes parts of Sweden and Germany; declining phase of solar cycle 25; locator precision; analysis by an AI assistant, not an independent validation.

## Files
| File | Content |
|---|---|
| `success_by_hour.csv` | Success fraction, pairs, pair-hours and 95 % cluster-bootstrap interval per band × distance × season × UTC hour |
| `snr_by_block.csv` | SNR median and shares ≥ −10 dB and ≥ 0 dB per band × distance × season × 3-hour block |
| `summary.json` | Hypothesis tests H1–H3 and totals |
| `download_manifest.json` | Query texts, row counts and SHA-256 of each raw file |
| `environment.txt` | Python version, platform and commit |
| `SHA256SUMS` | Hashes of the files above |
