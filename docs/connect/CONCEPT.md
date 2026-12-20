# PAI Connect: concept, theory and test path

Version 0.1, 19 December 2026. Status: **concept for review**. Nothing in this document is implemented or tested unless it says so. It sets out what PAI Connect is meant to do, what physics, law and security allow, and how each claim will be tested, first in simulation and later physically.

This is the long-term research direction of PAI. A small part of it, receiving and checking a signed message offline by a path that needs no network, belongs to the proposed fellowship research prototype; the full system is a long-term product and is not promised (see [FELLOWSHIP_SCOPE.md](../FELLOWSHIP_SCOPE.md)). *Correction, 19 December 2026: this sentence earlier said that PAI Connect was not the fellowship deliverable. That was narrower than the letter of intent, whose Q2 milestone names alternative communication pathways.* PAI Connect is never a replacement for 112 or for official warning channels.

## 1. Goals, as set by the project lead

The system must be usable by people with no technical knowledge (plug and play). When ordinary internet and mobile service fail, it should:

| ID | Goal | Measurable requirement (draft) | First test level |
|---|---|---|---|
| C1 | Reach the local community | A message from one household reaches at least one other participating household or a local help point, if a physical path exists, without any setup during the crisis | Simulation (graph and radio model) |
| C2 | Send simple preset crisis messages: *I am OK*, *Help wanted*, *Missing medicine*, *Urgent help*, and others | One action per message; the user sees an honest state for each one: stored, sent, relayed, delivered, read, answered | Simulation; later usability test |
| C3 | Establish everything by itself | All keys, trust anchors, channels and contacts are set up **before** a crisis; in a crisis the device starts the fallback mode itself or with one action | Simulation of start-up and recovery |
| C4 | Simple two-way communication | A reply or acknowledgement can travel back along any available path; replies are never shown as "delivered" without an end-to-end receipt | Simulation (existing simulator already separates these states) |
| C5 | Receive messages from authorities and from health personnel and know they are genuine | Every such message is shown as *verified*, *not verifiable* or *rejected*; forged, altered, replayed and expired messages are never shown as verified | Simulation with test vectors |

User-interface requirements tied to C1–C5 are drafted in [UI_REQUIREMENTS.md](UI_REQUIREMENTS.md).

## 2. Architecture in layers

1. **Local entry.** People use what they already have: phone, tablet, PC. In a home or block, the existing router can carry local Wi-Fi traffic **in its normal, unchanged role**. Any router change is a later, separate step that needs the owner's consent, is reversible and documented, and never involves exploits or bypassing restrictions (see [LAYER_MODEL.md](../LAYER_MODEL.md)).
2. **Local relay (store, carry, forward).** Devices hold messages until a path appears and pass them on. A relay never needs to read private content.
3. **Long-range link.** A small, low-power radio on a licence-exempt band links households, buildings and help points. Wi-Fi from ordinary routers cannot do this (section 3).
4. **Gateways (optional).** Help points run by municipalities, health services or volunteers can connect the local network to the authorities when any link exists.

There are three distinct router roles, and test reports must keep them apart: (a) ordinary access point that forwards IP packets; (b) bridge or network-level relay; (c) an active PAI relay that stores and forwards PAI capsules. A router in role (a) is not evidence of role (c).

## 3. Physical and legal limits (Denmark)

**Correction, 19 December 2026.** The Danish orders cited in this section, BEK nr. 941 af 18/06/2025 (radio interfaces) and BEK nr. 939 af 18/06/2025 (licence-free use and amateur radio), are now marked historical on Retsinformation. The licence-free order was replaced by BEK nr. 1423/2025 and then by BEK nr. 499 af 29/05/2026 (in force 1 July 2026), which was later amended by BEK nr. 1035 af 23/11/2026 (not yet read). The figures below must be re-checked against the orders in force before any physical test. The 869.40–869.65 MHz band was not found in any of the Danish orders read so far.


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

## 3a. How far can we reach within the rules?

The project lead's challenge is to get as far as possible. That is the right question. The answer is that range is **not** set mainly by transmit power. Within the legal limits, the power budget is already very large. What limits range is the path: height, line of sight, terrain, buildings and the curvature of the earth. PAI does not exceed power limits or modify equipment unlawfully. Everything below stays inside the rules.

**Link budget (calculated, not measured).** On 869.40–869.65 MHz, 500 mW e.r.p. is 27 dBm e.r.p., or about 29 dBm e.i.r.p. Semtech's datasheet gives a sensitivity of about −137 dBm for LoRa at SF12 and 125 kHz (datasheet value, to be confirmed for the chosen radio). That allows about 166 dB of path loss, before any receive antenna gain. In free space this would be thousands of kilometres. On the ground, the limits are:

| Limit | Effect | Calculated example |
|---|---|---|
| Radio horizon | Beyond the horizon, the signal must bend or reflect | Antennas at 2 m and 2 m: about 12 km. 10 m and 10 m: about 26 km. 30 m and 10 m: about 36 km. 100 m (hill or tower) and 10 m: about 54 km. Formula d ≈ 4.12(√h₁ + √h₂) km, standard atmosphere |
| Fresnel zone | Obstacles near the direct line cost signal even with line of sight | 60 % of the first Fresnel zone at mid-path, 869 MHz: about 12 m over 5 km, 18 m over 10 km, 25 m over 20 km |
| Buildings and vegetation | Each wall or tree line costs several dB to tens of dB | Must be measured locally |

**Levers that are lawful:**

1. **Height and placement.** This is by far the strongest lever. A radio on a roof, a mast, a church tower or a hill reaches much further than one indoors. Placement needs the owner's permission, and sometimes planning permission.
2. **Receive antennas with gain.** The power limit is a limit on *radiated* power (e.r.p./e.i.r.p.), so a high-gain antenna on the *transmitter* must be paired with lower transmit power. Gain on the *receiving* side is not limited. A directional or high-gain receive antenna at a help point improves every link to it.
3. **Lower data rate.** A higher spreading factor gives better sensitivity but uses much more airtime (section 4). This trades capacity for range.
4. **Multi-hop mesh.** Each household or help point forwards messages. With hops of a few kilometres, a chain covers a town or a region. Each hop costs airtime on a shared channel, so the number of hops and participants must be simulated, not assumed.
5. **Store and forward.** A device can carry a message until it meets the next one: a person walking, a car, a bus. This has no fixed range limit. Instead, delivery takes longer and becomes less certain.
6. **Other licence-exempt bands as a complement.**
   - 169.400–169.475 MHz allows 500 mW e.r.p. at a duty cycle of at most 1 % (CEPT Annex 1, f1). It allows at most 10 % only for meter reading (Annex 2). The lower frequency bends better around obstacles, but the antennas are larger and the airtime is very small.
   - Wi-Fi HaLow (802.11ah, 863–868 MHz, 25 mW e.r.p.) gives more capacity over short distances (see the measurements below).
   - 5 GHz Wi-Fi at up to 1 W e.i.r.p. with directional antennas can link two fixed points with line of sight. Power and DFS rules still apply.
7. **Routers as hosts, not as long-range radios.** Many routers have a USB port and can run open firmware such as OpenWrt. With the owner's consent, a router can power and host a small licence-exempt LoRa radio, act as the household's local Wi-Fi entry, and work as a gateway between the two. This reuses existing equipment lawfully. Its sub-GHz range comes from the added radio, not from the router's own Wi-Fi.
8. **Licensed options, outside the citizen design.** Licensed radio amateurs may use more power on amateur bands, but encrypted content is not allowed there (ITU RR 25.2A). Municipal or professional radio links need licences. Both can be partners at help points. They cannot be part of a plug-and-play citizen device.

**What has actually been measured (by others):**

| Measurement | Result | Conditions | Source |
|---|---|---|---|
| LoRa, ground, Oulu, Finland | Over 15 km on ground, close to 30 km on water | 868 MHz, 14 dBm (25 mW), highest spreading factor; car roof rack and boat mast | Petäjäjärvi et al., ITST 2015, doi:10.1109/ITST.2015.7377400 |
| LoRa, balloon to ground | 766 km | 25 mW, SF11, balloon at about 24.9 km altitude, receiving gateway on a mountain at about 2,250 m; **air to ground, not ground to ground** | The Things Network, "LoRaWAN distance world record broken, twice" |
| Wi-Fi HaLow, urban field trials (London, Paris, Bonn, Barcelona, Novi Sad) | Connected at about 60–213 m through obstructions where Wi-Fi 6 failed; one building and courtyard from a single access point | 25 mW e.r.p., 863–868 MHz; London measured with duty-cycle enforcement off | ISPreview, December 2026, reporting Morse Micro trials (vendor-reported) |

The Oulu result used 25 mW. The 869.40–869.65 MHz channel allows 500 mW, about 13 dB more, but that does not translate into a fixed distance. Distances must be measured where PAI would be used.

**Where the real limit lies.** Within the rules, a single link reaches from a few hundred metres indoors to tens of kilometres between well-placed antennas with line of sight. Beyond that, range comes from more nodes (multi-hop and help points on high places) and from time (store and forward), not from more power. What a Danish town or neighbourhood can achieve is an empirical question for simulation (P-002) and later measurement.

## 3b. Using the owner's own router as a crisis radio

The project lead's idea: in a crisis, PAI temporarily uses the household's **own** router as a radio relay, without damaging anything. It recognises the router model itself and logs in with the **owner's own** credentials, which the owner gave PAI before the crisis. Earlier internal work (Masterplan V2.1 candidate, 9 December 2026; Research Inventory V0.27) already describes this as a "router ladder". This section checks that work and adds what is missing.

**What a router's own radio can and cannot do.** A router's Wi-Fi radio is type-approved for its bands and power. Software can choose *which* approved functions it uses, but it cannot create new radio bands or lawfully raise radiated power above the limit (section 3). Within those limits, range can still be improved:

- **Lowest data rate.** The lowest Wi-Fi rates (for example 1 Mbit/s DSSS or MCS0) receive much weaker signals than the high rates used for streaming. Short crisis messages need very little capacity. Receiver figures must be taken from each chipset's datasheet and verified.
- **Band and channel choice.** 2.4 GHz passes walls better than 5 GHz. Choosing a quiet channel reduces interference.
- **Placement.** A router near a window or on an upper floor links much better to neighbours than one in a basement cupboard.
- **Multi-hop between routers.** This turns many short links into a neighbourhood network (see below).

Wi-Fi hops typically span tens of metres between houses, more with line of sight. Gaps such as wide roads, fields and parks break the chain. The router does **not** become a kilometre-range transmitter. For that, a small LoRa radio hosted on the router is the lawful route (section 3a, lever 7).

**The router ladder (from the internal masterplan, checked).**

| Step | Method | Changes on the router | Assessment |
|---|---|---|---|
| A | Router unchanged: access point, DHCP, local message cache host | Nothing | Works today; the router is treated as an untrusted carrier |
| B | Existing menu functions: guest network, repeater/WDS, vendor mesh | Settings | Possible on many models; vendor mesh usually works only between the same vendor's devices |
| C | Automatic, authorised configuration through a local admin interface (for example TR-064) | A small whitelist of settings, with snapshot and rollback | The key research step. Documented for AVM FRITZ!Box (TR-064, open-source library fritzconnection). Not verified for Danish ISP routers |
| D | Add packages on routers that already run OpenWrt-based firmware | Packages | Depends on the model and the ISP |
| E | Replace firmware with OpenWrt (802.11s mesh, batman-adv) | Whole firmware | Real mesh, but risk of bricking. Many ISP routers are owned by the ISP and must be returned, so the owner of the *router* must consent, not only the subscriber |
| F | Separate small computer or LoRa radio as gateway | Nothing on the router | Low risk, stable |

**Automatic model recognition.** This is feasible from information the router itself announces on the local network:
- the TR-064 `DeviceInfo` service (manufacturer, model, hardware and firmware version) where it exists;
- UPnP/SSDP and mDNS announcements;
- the web interface's title and certificate;
- the vendor prefix of the MAC address.

The vendor prefix gives the manufacturer, not the model. Recognition is then matched against a list of tested models. **An unknown model is never configured automatically.**

**Login with the owner's credentials: rules PAI must follow.**
- PAI only uses credentials that the owner has entered or approved during setup, before a crisis. They are stored locally and encrypted.
- PAI **never tries default passwords, guesses passwords or uses known vulnerabilities**, not even on the owner's own router. That would be indistinguishable from an attack and would make PAI a security risk.
- Before each change PAI shows the change in plain words ("PAI will switch on a guest network: yes or no?") and saves a snapshot. It rolls back automatically if the connection is not restored within a set time.
- Only a short whitelist of settings may be changed. The Wi-Fi country setting (Denmark) and power settings are never changed.
- If the router belongs to the ISP, its terms decide what the subscriber may change.

**How much multi-hop between routers can give in a Danish residential area.** This is not known and must be estimated before anyone relies on it.
- Internal notes state that Wi-Fi mesh "collapses after 2–3 hops". That is true for *throughput*: on a single radio, throughput roughly halves with each hop. It is much less of a problem for a few small crisis messages.
- The real limits are:
  - router density (the share of households that take part);
  - building materials;
  - gaps between buildings;
  - power, because routers stop within minutes of a power cut unless they have a battery or UPS.

  Density varies widely: in apartment blocks, dozens of routers lie within tens of metres; in detached-house areas, routers are perhaps 20–40 m apart, separated by roads and gardens.
- **Proposed simulation (part of P-002):** use open Danish building data to place one router per household, model Wi-Fi links with a published indoor-to-outdoor path-loss model and a sensitivity analysis on wall losses, and vary the share of participating households. Report what share of households can reach a help point, and in how many hops, for different neighbourhood types.

**Prior art.** TU Darmstadt's *CityMesh* project (2011–2012) studied an emergency switch that turns privately owned home routers into a mesh for first responders (Panitzek et al., ISCRAM 2011; International Journal on Mobile Network Design and Innovation, 2012). PAI's router idea must be compared with this work. It is not new in itself. What PAI could add is the citizen-facing, consent-based, plug-and-play version with verified messages. The CityMesh publications have not yet been read in full.

**Other routes in the internal notes that need checking.** Data carried as tones over PMR446 or CB voice radios (from the masterplan) is attractive for accessibility. The rules for data on these voice bands are not yet checked, and must be checked before any test.

## 3c. Shortwave (HF): reaching far with little power

The project lead's reference point: during the Second World War, a hidden transmitter with a few metres of wire as an antenna could reach London. That worked because of the **frequency and how it propagates**, not because of high power. Shortwave signals (3–30 MHz) are reflected by the ionosphere. On low HF frequencies (around 3.5–7 MHz), signals sent almost straight up come down again within a few hundred kilometres. This near-vertical incidence skywave (NVIS) could in principle cover all of Denmark from one station. On higher frequencies, single hops reach thousands of kilometres. Propagation changes with time of day, season and the solar cycle, so it can be predicted statistically but never guaranteed.

**Modern technology helps a lot.** Narrow-band digital modes decode signals far below the noise:

| Mode | Payload | Duration | Decodes down to | Source |
|---|---|---|---|---|
| FT8 | 77 bits | 12.64 s | about −20 to −21 dB SNR in 2,500 Hz | Wikipedia "FT8"; WSJT-X user guide |
| WSPR | Call sign, locator, power | about 2 min | about −31 dB SNR in 2,500 Hz | WSJT-X user guide 2.7.0 |

WSJT-X, which implements both, is free software under the GNU GPL v3. A status code such as *I am OK* plus a short identifier fits in one 77-bit FT8 frame. A 64-byte Ed25519 signature (512 bits) does not fit: it needs about seven frames, roughly 1.5 minutes.

**What the law allows in Denmark (checked 19 December 2026; legal clarification still needed):**
- **There is no licence-free HF band suitable for data, apart from CB.** CB radio (26.960–27.410 MHz) is licence-free. The harmonised European limits are 4 W for FM/AM and 12 W PEP for SSB (ECC/DEC/(11)03). The decision notes that "some administrations" allow data, and the Danish order does not say whether data is allowed. CB mostly reaches tens of kilometres, with long-distance openings at some times.
- **Amateur radio needs a certificate** (category A, B or D). On 3.5 and 7 MHz, category A may use up to 1,000 W PEP and category B 100 W. Content is limited to amateur-radio matters and remarks of a personal nature. Transmissions must be in clear language or use publicly available protocols, and must not be encrypted (Danish order, bilag 4, item 3.3; ITU RR 25.2A).
- **Open questions** that need a written answer from Digitaliseringsstyrelsen before any test:
  - Is relaying status messages for other citizens (third-party traffic) allowed? The order does not address it.
  - Is there a Danish operating rule for emergency traffic? It appears only as an exam subject.
  - Is a publicly documented digital *signature* compatible with the rules? A signature does not hide the meaning, but this needs confirmation.
- **A licensed authority network** (for example emergency services under their own frequency licence) is not bound by the amateur rules. PAI could design the message format for such a network.

**What this means for PAI.**
- A plug-and-play HF device for every citizen is **not realistic**. It needs a licence, a proper antenna and skill, and HF bands are shared and unprotected.
- HF is realistic as a **regional backbone between help points**, operated by licensed volunteers or authorities, carrying short, open, signed (not encrypted) status bulletins. An example is "Help point Rudersdal: 214 *OK*, 12 *help wanted*". Personal health details would stay off the air.

**What can be measured and simulated without transmitting:**
- *Prediction:* ITU-R Recommendation P.533 describes the standard HF prediction method. Open implementations of it (for example VOACAP or ITU-HFBC) are to be identified, and their licences checked.
- *Real propagation data:* the public WSPRnet database records millions of reports of who heard whom, on which band and at what time. Reports from Danish and nearby stations can show, hour by hour, how often paths within Denmark actually worked. This is passive use of open data and needs no transmitter.
- *Message design:* the frame count and airtime for preset messages, with and without signatures, can be calculated exactly.

**What cannot be promised:** coverage at a given hour, delivery time, or availability during a severe geomagnetic storm, which can black out HF.

**Recommendation.** HF should be a separate, smaller research track ("HF bridge"), next to the local network. It is not a replacement. It requires:
1. written legal clarification;
2. a partnership with licensed radio amateurs or an authority;
3. a WSPRnet data study and propagation simulation first;
4. physical tests only by licensed operators, after approval.

## 4. Message size and airtime

Common LoRa radio chips (Semtech SX127x/SX126x family) carry at most 255 bytes per packet. Airtime per packet, computed with the formula in Semtech application note AN1200.13 (125 kHz bandwidth, coding rate 4/5, 8 preamble symbols, explicit header, CRC on). These are **calculations, not measurements**:

| Payload | SF7 | SF9 | SF11 | SF12 |
|---|---|---|---|---|
| 85 bytes | 0.15 s | 0.49 s | 1.89 s | 3.45 s |
| 145 bytes | 0.24 s | 0.76 s | 3.04 s | 5.42 s |
| 255 bytes | 0.40 s | 1.25 s | 5.00 s | 9.02 s |

A higher spreading factor (SF) reaches further but uses much more airtime.

### Draft compact capsule (for discussion; now specified in [connect/capsule](../../connect/capsule/README.md), where the encrypted size is 133 bytes because the nonce is derived instead of sent)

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
| S1 | Compact capsule format with test vectors: size, signature, encryption, tamper, replay and expiry tests | Draft implemented in [connect/capsule](../../connect/capsule/README.md), 26 tests |
| S2 | Pre-registered protocol P-002: simulated radio channel with airtime and duty-cycle limits, collisions and path loss (parameters varied, not assumed), comparing direct links, flooding and store-and-forward | Run 1 done: [protocol](../protocols/P-002_simulated_radio_channel.md), [results](../../evidence/sim/P-002/2026-12-19_run1/README.md) |
| S3 | Trust simulation for C5 with forged, altered, replayed, expired and revoked messages | Run 1 done: [protocol](../protocols/P-003_trust_in_authority_messages.md), [results](../../evidence/trust/P-003/2026-12-19_run1/README.md) |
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
- Petäjäjärvi J. et al., "On the coverage of LPWANs: range evaluation and channel attenuation model for LoRa technology", 14th International Conference on ITS Telecommunications (ITST), 2015, pp. 55–59, doi:10.1109/ITST.2015.7377400 (abstract read via SciSpace; full text not yet read).
- The Things Network, "LoRaWAN distance world record broken, twice. 766 km using 25 mW": https://www.thethingsnetwork.org/article/lorawan-distance-world-record
- ISPreview, "Results from new UK field trials show benefits of long range Wi-Fi HaLow tech", December 2026: https://ispreview.co.uk/index.php/2026/12/results-from-new-uk-field-trials-show-benefits-of-long-range-wi-fi-halow-tech.html (vendor-reported results).
- CEPT ECO, EFIS, Annex 1 (sub-band f1, 169.400–169.475 MHz) and Annex 2 (meter reading): https://efis.cept.org/adhoc_grabber.jsp?annex=5
- Radio horizon and Fresnel-zone figures: standard formulas (4/3 earth radius; first Fresnel zone), calculated by the authors.
- TU Darmstadt, Telekooperation, CityMesh project page: https://www.informatik.tu-darmstadt.de/telekooperation/research_tk/completed_projects_tk/citymesh/index.en.jsp (publications listed there not yet read).
- Internal (not public): PAI Ultimate Masterplan V2.1 candidate (9 December 2026), router ladder, model recognition and Danish ISP router list; PAI Research Inventory V0.27 (12 December 2026), component register (OpenWrt, mesh11sd, batman-adv).
- BEK nr. 499 af 29/05/2026, Bekendtgørelse om anvendelse af radiofrekvenser uden tilladelse samt om amatørradioprøver og kaldesignaler m.v., bilag 4 (amateur radio) and bilag 5 (CB): https://www.retsinformation.dk/api/pdf/256437 (marked historical when read; amended by BEK nr. 1035 af 23/11/2026, not yet read).
- ECC/DEC/(11)03 on Citizens' Band radio: https://docdb.cept.org/download/2672
- WSJT-X user guide 2.7.0 (GPL v3; WSPR −31 dB, FT8 about −20 dB in 2,500 Hz): https://wsjt.sourceforge.io/wsjtx-doc/wsjtx-main-2.7.0.pdf
- FT8 (77-bit messages, 12.64 s transmissions): https://en.wikipedia.org/wiki/FT8 (secondary source; primary: Franke, Somerville and Taylor, QEX 2020, not yet read).
- LexBot query 19 December 2026 on amateur third-party traffic, signatures, CB data and 869 MHz: low source certainty, recommends written clarification from Digitaliseringsstyrelsen. AI answers are not legal sources.
- RFC 9964, ML-DSA for JOSE and COSE (key and signature sizes, table 1): https://datatracker.ietf.org/doc/html/rfc9964
- RFC 8032, Edwards-Curve Digital Signature Algorithm (Ed25519, 64-byte signatures).
- draft-sharma-oepb-01, Offline Emergency Peer-to-Peer Broadcast Protocol (Internet-Draft, work in progress).
- Internal PAI research documents (not public): Forskningsstatusrapport v0.9 (13.12.2026), Konsolideret forskningsgrundlag V0.15 (18.12.2026), MRCN teknisk overdragelse v0.1 (13.12.2026). These set the router-reuse staircase, the three router roles and gates G3–G4 that this document follows.
