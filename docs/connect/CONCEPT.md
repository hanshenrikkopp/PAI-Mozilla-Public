# PAI Connect: concept, theory and test path

Version 0.1, 19 December 2026. Status: **concept for review**. Nothing in this document is implemented or tested unless it says so. It sets out what PAI Connect is meant to do, what physics, law and security allow, and how each claim will be tested, first in simulation and later physically.

This is the long-term research direction of PAI. It is **not** the 12-month fellowship deliverable, which is the offline notice assistant (see [LAYER_MODEL.md](../LAYER_MODEL.md)). PAI Connect is never a replacement for 112 or for official warning channels.

## 1. Goals, as set by the project lead

The system must be usable by people with no technical knowledge (plug and play). When ordinary internet and mobile service fail, it should:

| ID | Goal | Measurable requirement (draft) | First test level |
|---|---|---|---|
| C1 | Reach the local community | A message from one household reaches at least one other participating household or a local help point, if a physical path exists, without any setup during the crisis | Simulation (graph and radio model) |
| C2 | Send simple preset crisis messages: *I am OK*, *Help wanted*, *Missing medicine*, *Urgent help*, and others | One action per message; the user sees an honest state for each one: stored, sent, relayed, delivered, read, answered | Simulation; later usability test |
| C3 | Establish everything by itself | All keys, trust anchors, channels and contacts are set up **before** a crisis; in a crisis the device starts the fallback mode itself or with one action | Simulation of start-up and recovery |
| C4 | Simple two-way communication | A reply or acknowledgement can travel back along any available path; replies are never shown as "delivered" without an end-to-end receipt | Simulation (existing simulator already separates these states) |
| C5 | Receive messages from authorities and from health personnel and know they are genuine | Every such message is shown as *verified*, *not verifiable* or *rejected*; forged, altered, replayed and expired messages are never shown as verified | Simulation with test vectors |

## 2. Architecture in layers

1. **Local entry.** People use what they already have: phone, tablet, PC. In a home or block, the existing router can carry local Wi-Fi traffic **in its normal, unchanged role**. Any router change is a later, separate step that needs the owner's consent, is reversible and documented, and never involves exploits or bypassing restrictions (see [LAYER_MODEL.md](../LAYER_MODEL.md)).
2. **Local relay (store, carry, forward).** Devices hold messages until a path appears and pass them on. A relay never needs to read private content.
3. **Long-range link.** A small, low-power radio on a licence-exempt band links households, buildings and help points. Wi-Fi from ordinary routers cannot do this (section 3).
4. **Gateways (optional).** Help points run by municipalities, health services or volunteers can connect the local network to the authorities when any link exists.

There are three distinct router roles, and test reports must keep them apart: (a) ordinary access point that forwards IP packets; (b) bridge or network-level relay; (c) an active PAI relay that stores and forwards PAI capsules. A router in role (a) is not evidence of role (c).

## 3. Physical and legal limits (Denmark)

| Technology | Legal limit in Denmark | Practical consequence | Source |
|---|---|---|---|
| Wi-Fi 2.4 GHz (routers) | 100 mW e.i.r.p. | Typically tens to a few hundred metres; raising power or using other antennas beyond the limit is not lawful | Bekendtgørelse om radiogrænseflader, BEK nr. 941 af 18/06/2025, bilag 14 |
| Wi-Fi 5 GHz | 200 mW (5150–5350 MHz) to 1 W e.i.r.p. (5470–5725 MHz), with DFS/TPC where required | Shorter range through walls than 2.4 GHz | Same, bilag 5 |
| 868 MHz short-range devices, most sub-bands | e.g. 25 mW e.r.p., duty cycle ≤ 2.8 % (≤ 10 % for network access points) in 863–868 MHz | Very little airtime per device | Same, bilag 14 |
| 869.40–869.65 MHz | 500 mW e.r.p., duty cycle ≤ 10 % (or listen-before-talk with adaptive frequency agility) | The most useful licence-exempt channel for long-range, low-rate messages; typically a few kilometres depending on terrain, antenna height and noise, **never guaranteed** | CEPT ECO EFIS, Annex 1 non-specific SRD, sub-band h1.7. **Not yet confirmed in the Danish order**; to be checked before any physical test |
| PMR446 | 0.5 W e.r.p., 446.0–446.2 MHz | Designed for voice handsets; not a general data channel | BEK 941/2025, bilag 7 |
| Amateur radio | Licence required | Transmissions must not be encoded to obscure their meaning, so **encrypted capsules cannot be sent on amateur bands** | ITU Radio Regulations art. 25, no. 25.2A |

Consequences for the design:
- Long range comes from a separate low-power radio on 869.40–869.65 MHz (for example LoRa), not from routers.
- Airtime is the scarce resource. With a 10 % duty cycle, each transmitter has at most 360 seconds of airtime per hour, **shared** with every other user of the same channel through collisions.
- No coverage or range figure can be promised before field measurements.

## 4. Message size and airtime

Common LoRa radio chips (Semtech SX127x/SX126x family) carry at most 255 bytes per packet. Airtime per packet, computed with the formula in Semtech application note AN1200.13 (125 kHz bandwidth, coding rate 4/5, 8 preamble symbols, explicit header, CRC on). These are **calculations, not measurements**:

| Payload | SF7 | SF9 | SF11 | SF12 |
|---|---|---|---|---|
| 85 bytes | 0.15 s | 0.49 s | 1.89 s | 3.45 s |
| 145 bytes | 0.24 s | 0.76 s | 3.04 s | 5.42 s |
| 255 bytes | 0.40 s | 1.25 s | 5.00 s | 9.02 s |

A higher spreading factor (SF) reaches further but uses much more airtime.

### Draft compact capsule (for discussion, not implemented)

| Field | Bytes | Purpose |
|---|---|---|
| Version and type | 1 | Format version; status, reply, receipt or authority message |
| Flags | 1 | Priority, encrypted or not |
| Message ID | 4 | Duplicate detection and receipts |
| Time (minutes) | 4 | Freshness and replay protection |
| Sender key ID | 8 | Short identifier of the signing key (full key exchanged before a crisis) |
| Area | 2 | Coarse area for routing and for authority messages |
| Preset code | 1 | *I am OK*, *Help wanted*, *Missing medicine*, *Urgent help*, ... |
| Signature (Ed25519) | 64 | Authenticity and integrity |
| **Total, signed preset** | **85** | |
| + end-to-end encryption to a recipient (ephemeral X25519 key 32, nonce 12, tag 16) | +60 | Needed whenever the content is personal |
| **Total, signed and encrypted** | **145** | |

Key design tensions this exposes:
- **Health data.** "Missing medicine" is health information. It must not be broadcast in clear text to everyone in range. It should be encrypted to chosen helpers, or sent as a neutral "help wanted" with details only to an authorised helper. This is a requirement under data protection law and a design question, not a detail.
- **Post-quantum signatures do not fit.** An ML-DSA-44 signature is 2,420 bytes and its public key 1,312 bytes (RFC 9964). One signed message would need about ten packets, multiplying airtime and loss. Options to study: classical signatures on the air link with post-quantum protection of keys distributed before a crisis; hash-based one-time keys; signing batches; or accepting classical signatures for short-lived messages. This is an open research question, not a solved one.
- **Encryption and bands.** Encryption is allowed on licence-exempt bands but not on amateur bands (section 3).

## 5. Trust in messages from authorities and health personnel (C5)

- **Before a crisis**, each device stores trust anchors (public keys) for the issuing authorities, plus certificates for roles such as municipal crisis staff, doctors and nurses, each with an expiry date and an area.
- **In a crisis**, the device accepts a message as *verified* only if its signature chain leads to a stored anchor, the role permits that kind of message, the time is fresh, and the message is not revoked or a replay. Anything else is shown as *not verifiable* or *rejected*, never as verified.
- **Relays forward without needing to verify**, so a relay cannot be used to forge, only to delay or drop.
- **Prior art.** The Internet-Draft draft-sharma-oepb-01 already specifies signed offline emergency broadcasts with signed key revocation over BLE, Wi-Fi Direct and LoRa. PAI should build on or compare with it, not claim these mechanisms as new (see [RELATED_WORK.md](../RELATED_WORK.md)).

## 6. Software: free and open source only

Rule set by the project lead: existing software is used only if it is free of charge, open source and freely available; otherwise PAI writes its own. Every candidate's licence must be checked in its own repository before use and recorded with version and date.

| Candidate | What it could provide | Licence (to verify) |
|---|---|---|
| Meshtastic | LoRa mesh firmware and apps; short text over 869 MHz; existing communities | Not yet verified |
| Reticulum and RNode firmware | Cryptographic network stack over LoRa, packet radio, Wi-Fi and others | Not yet verified; check for licence terms beyond standard open source |
| OpenWrt | Open router firmware, for the later, consent-based router step | Not yet verified |
| Briar | Offline peer-to-peer messaging over Bluetooth and Wi-Fi | Not yet verified |

These projects are **comparators and possible building blocks**, not PAI inventions. Licence compatibility with PAI's Apache-2.0 code (for example copyleft firmware) must be assessed for each.

## 7. Research questions for PAI Connect

- **RC1.** How many preset messages per hour can a neighbourhood exchange on 869.40–869.65 MHz within the duty-cycle limit, for given numbers of households, spreading factors and message sizes, before collisions make delivery unreliable?
- **RC2.** Which signature and encryption scheme gives the best trade-off between security goals and airtime for short crisis messages?
- **RC3.** Does store-and-forward through households and help points raise the share of messages delivered within a time limit, compared with direct links only, under the same airtime budget?
- **RC4.** Can authority and health-personnel messages be verified offline without ever showing a forged, altered, replayed or expired message as verified?
- **RC5.** Can non-technical users send a preset message and correctly understand its delivery state, without help? (Later, with ethics approval.)

## 8. Test path

All tests follow the project's standards: protocols registered before results are seen, all runs reported, raw data and environment published, and simulations clearly separated from physical results.

| Step | What | Status |
|---|---|---|
| S1 | Compact capsule format with test vectors: size, signature, encryption, tamper, replay and expiry tests | Planned |
| S2 | Pre-registered protocol P-002: simulated radio channel with airtime and duty-cycle limits, collisions and path loss (parameters varied, not assumed), comparing direct links, flooding and store-and-forward | Planned |
| S3 | Trust simulation for C5 with forged, altered, replayed, expired and revoked messages | Planned |
| S4 | Physical step G3: two computers on an isolated local network the project lead owns, no internet | Needs the project lead's approval |
| S5 | Bench test of two licence-exempt LoRa radios at short distance, after the Danish limits are confirmed | Needs approval and purchase of equipment |
| S6 | Field measurements of range and delivery | Later; needs approvals and safety review |

## 9. Limits

- Simulations show model behaviour, not real coverage.
- No range, capacity or availability figure is promised.
- Power cuts affect routers and help points too. A shared power source is a common cause of failure, not independent redundancy.
- People who are not participating cannot be reached by this system.

## Sources

- Bekendtgørelse om radiogrænseflader, BEK nr. 941 af 18/06/2025, in force 1 July 2025: https://www.retsinformation.dk/eli/lta/2025/941/pdf (read 19 December 2026).
- CEPT ECO, EFIS, Annex 1 Non-specific short range devices, sub-band h1.7: https://efis.cept.org/adhoc_grabber.jsp?annex=4 (read 19 December 2026).
- ITU Radio Regulations, Article 25, no. 25.2A and 25.3 (text as reproduced at https://lral.lv/oldwww/hp/yl2dx/S25.html; to be checked against the current ITU edition).
- Meshtastic documentation, radio settings (EU_868: 869.40–869.65 MHz, 27 dBm e.r.p., 10 % duty cycle): https://meshtastic.org/docs/overview/radio-settings
- Semtech, SX1272/3/6/7/8 LoRa Modem Designer's Guide, AN1200.13, rev. 1, July 2013.
- RFC 9964, ML-DSA for JOSE and COSE (key and signature sizes, table 1): https://datatracker.ietf.org/doc/html/rfc9964
- RFC 8032, Edwards-Curve Digital Signature Algorithm (Ed25519, 64-byte signatures).
- draft-sharma-oepb-01, Offline Emergency Peer-to-Peer Broadcast Protocol (Internet-Draft, work in progress).
- Internal PAI research documents (not public): Forskningsstatusrapport v0.9 (13.12.2026), Konsolideret forskningsgrundlag V0.15 (18.12.2026), MRCN teknisk overdragelse v0.1 (13.12.2026). These set the router-reuse staircase, the three router roles and gates G3–G4 that this document follows.
