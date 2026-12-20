# Related work

PAI does not claim to invent offline messaging, mesh networking or signed alerts. These exist. PAI studies how such building blocks can be combined so that people with limited digital skills or disabilities can use them, and treats existing solutions as comparison baselines.

| Work | What it does | Relevance to PAI |
|---|---|---|
| [Briar](https://briarproject.org/how-it-works/) | Peer-to-peer messenger that syncs directly between devices over Bluetooth, Wi-Fi or memory cards when the internet is down, and over Tor when it is up, without a central server | Baseline for offline person-to-person messaging; PAI looks at accessibility and preparedness around such tools |
| [RFC 9171, Bundle Protocol Version 7](https://www.rfc-editor.org/rfc/rfc9171.html) (IETF, 2022) | Standard for delay-tolerant, store-and-forward networking | Reference model for delayed forwarding when no end-to-end path exists |
| [draft-sharma-oepb-01, Offline Emergency Peer-to-Peer Broadcast Protocol](https://ftp.kaist.ac.kr/ietf/draft-sharma-oepb-01.html) (Internet-Draft, Experimental, September 2026) | Signed emergency alerts over BLE, Wi-Fi Direct and LoRa; relays forward without verifying; terminals verify against root anchors; signed revocation of authority keys | Closest known prior art for signed offline alerts and key revocation. An Internet-Draft is work in progress, not a standard |
| [Álvarez et al., "Conducting a Large-scale Field Test of a Smartphone-based Communication Network for Emergency Response"](https://doi.org/10.1145/3264844.3264845) (ACM CHANTS 2018; [arXiv](https://arxiv.org/abs/1808.04684)) | Field test of smartphone-based ad hoc emergency communication (SMARTER) | Empirical evidence on what offline smartphone networks achieve in practice; contact data informs PAI's simulations |

## Existing solutions PAI builds on or compares against

Each entry is described, with its source and licence status, in the reviews named in the last column. PAI reuses or learns from these; it does not claim them.

| Idea in PAI | Existing work it builds on | Where reviewed |
|---|---|---|
| Selective relaying (P-005) | Counter-based broadcast suppression ([Ni et al. 1999](https://doi.org/10.1145/313451.313525)); the Trickle algorithm ([RFC 6206](https://doi.org/10.17487/rfc6206)) | [LR-001](literature/LR-001_review.md) |
| LoRa capacity limits (P-002) | [Bor et al. 2016](https://doi.org/10.1145/2988287.2989163); [Georgiou & Raza 2017](https://doi.org/10.1109/lwc.2016.2647247) | LR-001 |
| Gateway duty cycle limits acknowledgements; per-device spreading factor (P-002, P-009, P-010) | [Van den Abeele et al. 2017](https://doi.org/10.1109/JIOT.2017.2768498) ([arXiv:1705.05899](https://arxiv.org/abs/1705.05899)) | below |
| Collective receipts (P-010) | Aggregated acknowledgements in LoRaWAN: A2S2-LoRaWAN ([Yapar, Tuğcu & Ermiş 2019](https://doi.org/10.23919/FRUCT48121.2019.8981533)) | below |
| Store-and-forward over LoRa | BPoL ([Schmidt et al. 2023](https://doi.org/10.1109/ghtc56179.2023.10354717)); Bundle Protocol v7 (RFC 9171) | LR-001, [LR-003](literature/LR-003_solutions.md) |
| Business gateways as relays (P-004, P-005) | Farm-to-farm crisis messaging on existing LoRaWAN gateways ([Kuntke et al. 2026](https://doi.org/10.17705/1itd.032119)); LoRaWAN Relay | LR-001, LR-003 |
| Home routers as a crisis mesh | CityMesh (TU Darmstadt, 2011–2012); MapMesh (Liu et al., [preprint 2025](https://doi.org/10.48550/arXiv.2504.06406), published at NINeS 2026) | [CONCEPT](connect/CONCEPT.md), LR-001 |
| Help points citizens reach with any browser | Berlin's Katastrophenschutz-Leuchttürme (2012–2015) | LR-003 |
| Signed authority messages, revocation (P-003) | OEPB Internet-Draft (above); spoofed LTE alerts ([Lee et al. 2019](https://doi.org/10.1145/3307334.3326082)) | LR-001 |
| Post-quantum path for authority messages | TESLA ([Perrig et al. 2005](https://doi.org/10.1184/r1/6073610)); quantum-resistant Galileo OSNMA ([Junquera-Sánchez et al. 2024](https://doi.org/10.33012/navi.648)); ML-DSA ([FIPS 204](https://doi.org/10.6028/NIST.FIPS.204)) | LR-001 |
| LoRa mesh radios as carriers | Meshtastic (GPL-3.0), MeshCore (MIT) | LR-003 |
| Data over sound and QR for the last metre (P-007, P-008) | ggwave (MIT); QR with segno and zxing-cpp | LR-003, PRs #29 and #30 |
| People confirm warnings before acting | Protective Action Decision Model ([Lindell & Perry 2012](https://doi.org/10.1111/j.1539-6924.2011.01647.x)); Hawaii false alert ([Ling & Oppegaard 2021](https://doi.org/10.1177/2056305121999661)) | LR-001, LR-003 |
| Older adults and preparedness technology | [Bennett Gayle et al. 2026](https://doi.org/10.1016/j.ijdrr.2026.106536) | LR-001 |

## Recent developments (2025–2026) relevant to PAI

Found during LR-001 to LR-003. Dates are those of the sources.

- **2025:** a Swiss prototype that pairs Meshtastic LoRa radios with a smartphone app and signed messages, tested in urban Zürich ([Khamaisi et al. 2025](https://doi.org/10.1145/3770501.3770505)); post-quantum signature sizes and timings measured on an ESP32 LoRa board at DTU ([Nielsen et al. 2025](https://doi.org/10.5220/0013508400003979)).
- **2026:** the OEPB Internet-Draft for offline signed emergency broadcasts (September 2026); Galileo's Emergency Warning Satellite Service finished its pilot but has no start date (December 2026, LR-002); Denmark's licence-free frequency order BEK 499/2026 took effect on 1 July 2026 (LR-002; its current status is an open check, see the [quality report](QA_REPORT_2026-12-19.md)).
- **Platforms:** iOS 26 supports Wi-Fi Aware, which makes phone-to-phone links across iPhone and Android possible (LR-002).
- **Standards:** RFC 9964 specifies ML-DSA signatures for JOSE and COSE, with key and signature sizes that show why a post-quantum signature does not fit one LoRa packet ([CONCEPT](connect/CONCEPT.md)).

## How P-009 and P-010 compare with two LoRaWAN studies

Added 19 December 2026 after P-009 and P-010 were run. Van den Abeele et al. was read in full (arXiv version). For Yapar et al. only the abstract and bibliographic record were read (OpenAlex); the paper is not open access.

| Question | Van den Abeele et al. 2017 (ns-3, LoRaWAN) | Yapar et al. 2019 (A2S2-LoRaWAN) | PAI P-009 / P-010 (own model) |
|---|---|---|---|
| Is a confirmed message the same as a delivered one? | No. A confirmed uplink counts as delivered only if the device also receives the acknowledgement. Confirmed traffic had a lower delivery ratio than unconfirmed traffic except at very low load | not stated in the abstract | Same distinction: delivery and receipt ratio are reported separately; receipts lag delivery by 10 points on average in P-009 and 26 points in P-010 |
| What limits acknowledgements? | The gateway's duty cycle: acknowledgement windows are missed when the gateway may not transmit | Downlink traffic harms scalability and reliability | The help point's 1 % duty cycle (power setting P1) |
| Per-device spreading factor | Assigning each device the lowest SF that meets a packet-error threshold gave the best delivery | – | Adaptive SF (P-009) matched the best fixed SF in 11 of 12 cells but did not remove the receipt bottleneck |
| Fewer acknowledgement transmissions | – | A slotted MAC with aggregated acknowledgements cut uplink–downlink traffic about five times and doubled the success rate with 10,000 devices and one gateway | One signed collective receipt for up to 42 households (P-010) raised receipts by up to 48 points |
| More gateways | Help, but do not remove the limit | – | Not yet tested; proposed as more help points or business relays |
| Interference between spreading factors | Counted as interference | – | Treated as fully orthogonal: **PAI's model is more optimistic here** |

**What this means for PAI.** The receipt bottleneck and the benefit of aggregated acknowledgements are known results for LoRaWAN. P-009 and P-010 reproduce the same direction in a simpler model of a crisis burst; they do not discover it. What PAI adds is the crisis setting (one burst from every household, signed receipts that a citizen can check, a help point instead of a network server) and the explicit reporting of "delivered" and "confirmed" side by side. The orthogonality assumption should be relaxed in the next radio protocol.

## What PAI may add

These are research hypotheses, not results:
- Making trust and delivery states understandable to non-technical users (verified, stale, unverifiable, only "route available", actually delivered).
- Pairing offline communication with a local AI that explains important notices in plain language.
- Comparing separate citizen and enterprise networks with controlled, voluntary interconnection.

A structured review of further work (relaying, LoRa capacity, authenticated alerts, post-quantum options, older adults) is in [literature/LR-001_review.md](literature/LR-001_review.md). A mapping of communication pathways (licence-free and amateur radio, mesh, phone-to-phone, DTN, sound and paper, satellite, reuse of infrastructure) is in [literature/LR-002_pathways.md](literature/LR-002_pathways.md). A review of existing technologies and solutions from neighbouring fields is in [literature/LR-003_solutions.md](literature/LR-003_solutions.md).

This list is not exhaustive. Corrections and suggestions are welcome via an issue.
