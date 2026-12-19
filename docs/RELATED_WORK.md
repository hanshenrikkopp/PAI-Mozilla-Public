# Related work

PAI does not claim to invent offline messaging, mesh networking or signed alerts. These exist. PAI studies how such building blocks can be combined so that people with limited digital skills or disabilities can use them, and treats existing solutions as comparison baselines.

| Work | What it does | Relevance to PAI |
|---|---|---|
| [Briar](https://briarproject.org/how-it-works/) | Peer-to-peer messenger that syncs directly between devices over Bluetooth, Wi-Fi or memory cards when the internet is down, and over Tor when it is up, without a central server | Baseline for offline person-to-person messaging; PAI looks at accessibility and preparedness around such tools |
| [RFC 9171, Bundle Protocol Version 7](https://www.rfc-editor.org/rfc/rfc9171.html) (IETF, 2022) | Standard for delay-tolerant, store-and-forward networking | Reference model for delayed forwarding when no end-to-end path exists |
| [draft-sharma-oepb-01, Offline Emergency Peer-to-Peer Broadcast Protocol](https://ftp.kaist.ac.kr/ietf/draft-sharma-oepb-01.html) (Internet-Draft, Experimental, September 2026) | Signed emergency alerts over BLE, Wi-Fi Direct and LoRa; relays forward without verifying; terminals verify against root anchors; signed revocation of authority keys | Closest known prior art for signed offline alerts and key revocation. An Internet-Draft is work in progress, not a standard |
| [Álvarez et al., "Conducting a Large-scale Field Test of a Smartphone-based Communication Network for Emergency Response"](https://arxiv.org/abs/1808.04684) (2018) | Field test of smartphone-based ad hoc emergency communication (SMARTER) | Empirical evidence on what offline smartphone networks achieve in practice; contact data informs PAI's simulations |

## What PAI may add

These are research hypotheses, not results:
- Making trust and delivery states understandable to non-technical users (verified, stale, unverifiable, only "route available", actually delivered).
- Pairing offline communication with a local AI that explains important notices in plain language.
- Comparing separate citizen and enterprise networks with controlled, voluntary interconnection.

A structured review of further work (relaying, LoRa capacity, authenticated alerts, post-quantum options, older adults) is in [literature/LR-001_review.md](literature/LR-001_review.md). A mapping of communication pathways (licence-free and amateur radio, mesh, phone-to-phone, DTN, sound and paper, satellite, reuse of infrastructure) is in [literature/LR-002_pathways.md](literature/LR-002_pathways.md).

This list is not exhaustive. Corrections and suggestions are welcome via an issue.
