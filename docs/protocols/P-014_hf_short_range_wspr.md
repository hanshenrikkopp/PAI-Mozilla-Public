# Protocol P-014: How often do short HF paths inside Denmark work? An analysis of existing WSPR data

Version 1.0, registered 20 December 2026, before any outcome data were downloaded or looked at. Registration is the pushed commit that adds this file. Any change after registration is recorded as a dated amendment at the end; the original text is not edited.

This is a study of **existing data**. It follows the logic of the OSF template "Preregistration for Studies with Existing Data", but it is registered in this repository only. It is **not** registered on OSF or anywhere else.

## 0. What was seen before registration
Before writing this protocol, the analyst (an AI assistant working for the project lead) looked only at:
- the column list of the table `wspr.rx` at db1.wspr.live;
- the table's first and last timestamps (1999-11-30 and 2026-12-19);
- for the single hour 2026-12-01 00:00–01:00 UTC, the lowest and highest frequency per band code, to learn the band codes (3 = 80 m, 5 = 60 m, 7 = 40 m, 10 = 30 m, 1 = 160 m).

No spot inside the study region, no SNR and no count of spots was looked at. General knowledge of ionospheric propagation (NVIS works best below the critical frequency foF2, which is higher by day and in winter daytime than at night) shaped the hypotheses below.

## 1. Question
Track T6 in [LR-002](../literature/LR-002_pathways.md) proposes HF links between help points when other networks fail, operated only by licensed radio amateurs (see the [policy paper](../policy/BESLUTNINGSOPLAEG_KRISEKOMMUNIKATION.md)). Danish distances are short: 30–500 km. Such paths need near-vertical incidence skywave (NVIS) or low-angle short skip.

This protocol asks:
1. On which HF bands, at which hours of day and in which seasons, were paths of 30–500 km inside the Danish region actually heard in the last 12 months?
2. Is there one band that worked at every hour, or does a help-point network need two or more bands?

It measures **observed physical function** of real stations, not theory and not a simulation. It does **not** test PAI's own equipment, antennas or data modes, and it says nothing about what is legally allowed.

## 2. Data
- Source: the public WSPR spot database at `https://db1.wspr.live/`, table `wspr.rx`, read with HTTP GET queries.
- Period: 2025-12-01 00:00 UTC to 2026-12-01 00:00 UTC (12 full months, all before registration day).
- Bands: 80 m (code 3), 60 m (code 5), 40 m (code 7) and 30 m (code 10). 160 m (code 1) is reported as secondary.
- **Region R:** a station is in R when its reported position (`tx_lat`/`tx_lon` or `rx_lat`/`rx_lon`, derived from the Maidenhead locator) lies within latitude 54.5–57.8° N and longitude 8.0–15.2° E. This box covers Denmark including Bornholm, but also parts of southern Sweden and northern Germany. Results are therefore for "Danish-scale paths in and around Denmark", not for Danish stations only.
- The exact query texts, the time of download, the row counts and SHA-256 hashes of the downloaded files are recorded in the evidence folder. Raw spot data are **not** committed to the repository, because the database's licence terms have not yet been checked. Only aggregates are committed.

## 3. Units and definitions
- An **hour** is one clock hour (UTC) of the period, for one band.
- A transmitter T is **active** in an hour if any receiver anywhere reported a spot of T on that band in that hour.
- A receiver Rx is **active** in an hour if it reported at least one spot of any transmitter on that band in that hour.
- A **pair-hour** is a combination (T, Rx, band, hour) where T and Rx are both in R, both are active in that hour, T ≠ Rx, and their great-circle distance (computed from their positions in that hour) is 30–500 km.
- A pair-hour is a **success** if Rx reported at least one spot of T on that band in that hour.
- Distance classes: **d1** 30–150 km, **d2** 150–300 km, **d3** 300–500 km. Paths below 30 km are excluded, because ground wave can carry them.
- Seasons: winter (Dec–Feb), spring (Mar–May), summer (Jun–Aug), autumn (Sep–Nov).

Station signs are used only to tell stations apart. No call sign appears in any committed file.

## 4. Outcomes
- **Primary:** the success fraction, successes / pair-hours, for each band × distance class × season × UTC hour of day (0–23).
- **Secondary:**
  - the median SNR of successful spots and the share with SNR ≥ −10 dB and ≥ 0 dB, per band × distance class × season × 3-hour block. These thresholds are the analyst's own picks, as rough proxies for robust narrow-band data modes; WSPR itself decodes down to about −28 dB in 2.5 Hz, far below what data modes need;
  - the number of distinct pairs and pair-hours behind each figure;
  - 160 m results with the same outcomes.

Uncertainty: pair-hours of the same pair are not independent. Each success fraction gets a 95 % interval from a cluster bootstrap that resamples pairs (1,000 resamples, seed 1). Cells with fewer than 30 pair-hours or fewer than 5 pairs are reported as "too few data" and are not used for any conclusion.

## 5. Hypotheses
- **H1:** In winter at night (00–05 UTC), the success fraction on 80 m is higher than on 40 m for d1 and d2. Supported if the 80 m fraction exceeds the 40 m fraction in at least 5 of the 6 night hours for both classes, with non-overlapping intervals in at least 3 of them.
- **H2:** In summer at midday (10–14 UTC), the success fraction on 40 m is at least as high as on 80 m for d2. Supported if the 40 m point estimate is ≥ the 80 m estimate in at least 4 of the 5 hours.
- **H3 (design question):** No single band reaches a success fraction ≥ 0.9 at every hour of day for d1 in every season. If H3 holds, a help-point HF network needs at least two bands. If some band does reach it, that band is named as the candidate for a single-band design.

## 6. Analysis plan
1. Download, per band, three aggregates for the period with server-side queries: (a) active transmitters per hour with position, (b) active receivers per hour with position, (c) spots per hour between stations both in R. Each query is limited to stations or spots in R, except that a transmitter's activity counts spots by any receiver.
2. Build pair-hours and successes as defined in §3 in Python (standard library only).
3. Compute the outcomes in §4 and test H1–H3 as defined in §5.
4. Write `summary.json`, `success_by_hour.csv` and `snr_by_block.csv`, and a README with the query texts, hashes and environment.
5. Report every hypothesis as supported, not supported or not testable, including negative results.

## 7. Known limitations (stated before the analysis)
- WSPR shows presence, not absence: a missing spot can mean that the receiver was tuned elsewhere within the hour, was not decoding, or was overloaded. The "both active" rule reduces but does not remove this.
- WSPR stations use low power (typically 0.2–5 W) and whatever antennas their owners have, usually not built for NVIS. A help point with an NVIS antenna could do better; a data mode needs far more SNR than WSPR and could do worse.
- The region box includes non-Danish stations.
- The period lies in the declining phase of solar cycle 25. Results may not hold at solar minimum.
- Positions come from 4- or 6-character locators, so distances are uncertain by up to about 100 km for 4-character locators. The distance classes are coarse for this reason.
- The analysis is done by an AI assistant and is not an independent validation.

## Amendments
None.
