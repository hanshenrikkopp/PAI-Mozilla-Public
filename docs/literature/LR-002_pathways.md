# LR-002: Communication pathways when the internet and mobile networks are down

- **Status:** first version, 19 December 2026. Carried out under the protocol registered beforehand in [LR-002_protocol.md](LR-002_protocol.md).
- **Scope:** pathways and ways of communicating. Energy, power supply and mobility are left for later on the project lead's instruction.
- **Method:** a desk mapping. Sources were opened in the original where possible. Nothing here was measured by PAI.

## 1. Summary

1. **No single pathway covers every need, but Denmark already has three one-way pathways from the authorities to people.** These are the roughly 1,000 sirens, S!RENEN cell broadcast to phones, and the legal duty of DR and TV 2 to broadcast emergency messages ([BRS fact sheet](https://www.brs.dk/globalassets/brs---beredskabsstyrelsen/dokumenter/faktaark/sirener-og-sirenen-2024/-ok-faktaark-sirenen-en-.pdf); [BEK 975/2020](https://www.retsinformation.dk/eli/lta/2020/975/pdf), amended by [BEK 1343/2025](https://www.retsinformation.dk/eli/lta/2025/1343/pdf)). PAI should carry its signed capsule alongside these channels, not compete with them.
2. **Two-way contact between neighbours is the gap.** The pathways that fill it are licence-free voice radio (PMR446), LoRa mesh, and phone-to-phone links. Phone-to-phone links are now possible across platforms, because iOS 26 added Wi-Fi Aware, which Android has had since version 8 ([heise](https://heise.de/-10446649); [Android developers](https://developer.android.com/preview/features/wifi-aware.html)).
3. **The Danish rules contain two openings that PAI had not used:**
   - BEK 499/2026 Bilag 5 punkt 15 allows data on 433.950, 434.000 and 434.050 MHz at up to 500 mW without a licence ([BEK 499/2026](https://www.retsinformation.dk/eli/lta/2026/499/pdf)).
   - The amateur-radio encryption ban in the same order (Bilag 4 punkt 3.3 nr. 4) is worded for international links and the repeater and satellite bands. It is not worded as a general ban. This is my reading of the text, and it needs legal review: ITU RR 25.2A and the content limit in nr. 2 still apply.
4. **One opening that PAI relied on is not confirmed in Danish law.** Meshtastic's EU_868 default uses 869.4–869.65 MHz at 10 % duty cycle ([Meshtastic](https://meshtastic.org/docs/configuration/radio/lora)), which matches CEPT band h1.7 at 500 mW ([EFIS Annex 1](https://efis.cept.org/adhoc_grabber.jsp?annex=4)). BEK 499/2026 Bilag 5 does not list that band by name. The technical limits sit in the radio-interface order, which I have not read.
5. **The phone already in the pocket is the most realistic device for older users, but only through one-way pathways today.** Cell broadcast and broadcast radio need no action. Every two-way pathway needs a pre-installed app or a pre-configured device. That is why C3 ("sets itself up") has to happen before the crisis.
6. **Satellite is uneven.** Google Pixel's satellite SOS works in Denmark, but Apple's does not, and both reach emergency services only ([Google](https://support.google.com/pixelphone/answer/15254448?hl=en-GB); [Apple](https://support.apple.com/en-euro/101573)). Galileo's emergency warning service finished its pilot in September 2026, but it has no start date and no receiver guidelines yet ([GPS World, 16 Dec 2026](https://www.gpsworld.com/galileo-emergency-warning-satellite-service-moves-closer-to-operational-launch/)).
7. **A licence condition matters for the software rule.** The Reticulum reference implementation uses its own licence, which forbids use in systems able to harm people and in AI training data ([LICENSE](https://raw.githubusercontent.com/markqvist/Reticulum/master/LICENSE)). That makes it source-available rather than open source under the usual definitions. The protocol itself was dedicated to the public domain ([manual](https://reticulum.network/manual/whatis.html)), so PAI can write its own implementation if it needs the protocol.

## 2. How to read the table

- **Source codes:**
  - **P** is a primary legal or official document.
  - **D** is the project's or manufacturer's own documentation, and its claims are marked as such.
  - **R** is a peer-reviewed study.
  - **S** is a secondary source, such as the press.
- **Older or vulnerable users:** the protocol's rule is applied strictly.
  - **Yes** means the person can use a device they already have, or a pre-configured one, with at most one action.
  - **With preparation** means someone must install or set something up beforehand.
  - **No** means the pathway needs skills or a licence.
- **Layer:** the place in [LAYER_MODEL.md](../LAYER_MODEL.md). Most pathways belong in layer 5 (alternative communications). Layers 6 and 7 are added where they fit.
- **Range:** figures are given only where a source states them. A blank means no source was found, not that the range is small.

## 3. Pathways

### 3.1 Licence-free radio

| Pathway | Range per hop | Capacity | User and equipment | Legal basis (status) | Maturity, who tested | Older users | Layer |
|---|---|---|---|---|---|---|---|
| PMR446 walkie-talkie, analogue or digital, 446.0–446.2 MHz | not established from a primary source; must be measured | voice; 12.5 or 6.25 kHz channels | handheld with integral antenna only, 500 mW ERP, 180 s transmit time-out; no base stations or repeaters | ECC/DEC/(15)05, amended 30 Oct 2026 (P, [CEPT](https://docdb.cept.org/download/1491)); BEK 499/2026 Bilag 5 punkt 29 (P) | mass-market product | **with preparation**: a pre-set channel and push-to-talk; voice needs no reading | 5, 6 |
| CB radio, 26.96–27.41 MHz | not established | voice | larger sets and antennas | ECC/DEC/(11)03 (P, [CEPT](https://docdb.cept.org/document/430)); BEK 499/2026 Bilag 5 punkt 4 (P) | mature, declining use | no | 5 |
| LoRa at 869.4–869.65 MHz (Meshtastic and MeshCore default in Europe) | 1,274 m at 92 % delivery in urban Zürich ([Khamaisi et al. 2025](https://doi.org/10.1145/3770501.3770505)) | at most 255 B per LoRa packet; ≤10 % duty cycle | small radio plus a phone app, or a stand-alone device | CEPT h1.7, 500 mW ERP (P, [EFIS](https://efis.cept.org/adhoc_grabber.jsp?annex=4)); **Danish status not confirmed** | Meshtastic GPL-3.0, MeshCore MIT (D); field study R | **with preparation**: a pre-configured button device (C2) | 5, 7 |
| LoRa or other data at 433.950/434.000/434.050 MHz, up to 500 mW | not established | conditions in interface spec 00 004, not read | small radio | BEK 499/2026 Bilag 5 punkt 15 (P) | no PAI or field evidence found | with preparation | 5 |
| Low-power data at 863–868 MHz and 2.4 GHz | short | broadband allowed | Wi-Fi, BLE and SRD chips in existing devices | BEK 499/2026 Bilag 5 punkt 18.1 (P); CEPT 2.4 GHz SRD 10 mW EIRP (P) | mature | depends on the app | 5 |

### 3.2 Licensed radio

| Pathway | Range per hop | Capacity | User and equipment | Legal basis (status) | Maturity, who tested | Older users | Layer |
|---|---|---|---|---|---|---|---|
| Amateur HF, including NVIS for regional links and digital modes (Winlink via Pat, JS8Call) | regional to international; to be predicted with ITU-R P.533 | low, text | certificate A or B; A up to 1,000 W and B up to 100 W on most HF bands; D has 0 W on HF | frekvensloven §§ 27–28 ([LBK 119/2026](https://www.retsinformation.dk/eli/lta/2026/119/pdf)); BEK 499/2026 §§ 14–15 and Bilag 4 (P) | mature; Pat MIT (D) | no: licensed volunteers only | 5, 7 |
| Amateur VHF/UHF, including APRS and repeaters | local to regional | text and voice | certificate A, B or D | as above; no encryption on repeater and satellite bands (Bilag 4 punkt 3.3 nr. 4) | mature | no | 5 |
| SINE, the emergency services' network | n/a | n/a | authorities only | not examined in this round | n/a | n/a | comparator only |

**Content limits on amateur radio (P, BEK 499/2026 Bilag 4 punkt 3.3):**
- Traffic is limited to amateur-radio matters (ITU RR 1.56) and remarks of a personal character.
- Contacts are limited to other amateur stations.
- Third-party traffic and emergency traffic are not treated separately.

The text bans encryption on international links and on the bands in punkt 1.4 (repeaters) and 1.5 (manned satellites). Whether direct domestic links on other bands may carry encrypted or signed data is an open legal question. It is not a finding.

### 3.3 Mesh and phone-to-phone

| Pathway | Range per hop | Capacity | User and equipment | Legal basis | Maturity, who tested | Older users | Layer |
|---|---|---|---|---|---|---|---|
| Meshtastic (LoRa) | see 3.1 | default hop limit 3, maximum 7 (D) | radio plus app | as 3.1 | large community; Khamaisi et al. 2025 (R) | with preparation | 5 |
| MeshCore (LoRa) | see 3.1 | separates companions, which do not relay, from repeaters (D) | radio plus app | as 3.1 | MIT (D); no peer-reviewed field test found | with preparation | 5, 7 |
| Reticulum and LXMF | any carrier above 5 bit/s with a 500 B MTU (D) | depends on the carrier | technical set-up | as the carrier | "core features implemented" (D); own licence, not OSI open source | no | 5 |
| Wi-Fi Aware, phone to phone | not stated in the docs; longer than Bluetooth (D) | high | Android 8+, where the hardware supports it; iOS 26 | 2.4/5 GHz RLAN, Bilag 5 punkt 18.1 | platform API (D) | with preparation: the app installed beforehand | 5, 6 |
| Bluetooth LE mesh apps (Bitchat, Briar) | short, not stated | text | app installed beforehand | 2.4 GHz | Bitchat: public domain, Noise encryption, TTL 7, 24 h courier store (D, [whitepaper](https://github.com/permissionlesstech/bitchat/blob/main/WHITEPAPER.md)). Briar syncs over Bluetooth, Wi-Fi and memory cards (D, [Briar](https://briarproject.org/how-it-works/)) | with preparation | 5 |
| Wi-Fi mesh over existing access points (MapMesh, BATMAN, Babel RFC 8966) | about 70–100 m between buildings, as assumed by Liu et al. | high | software on access points | RLAN; the owner's consent | MapMesh is a preprint ([Liu et al. 2025](https://doi.org/10.48550/arXiv.2504.06406)) | yes for the receiving phone, if the app is installed | 5, 7 |

A known failure applies to this group. Bridgefy allowed tracking and impersonation ([Albrecht et al. 2021](https://doi.org/10.1007/978-3-030-75539-3_16) (not read in full)). Mesh apps with home-made cryptography need external review.

### 3.4 Delay-tolerant networking

| Pathway | Range | Capacity | User and equipment | Legal basis | Maturity | Older users | Layer |
|---|---|---|---|---|---|---|---|
| Bundle Protocol v7 (RFC 9171), dtn7-go (GPL-3.0) | as far as a carrier walks or drives | large | software; carriers | none needed | standard; space and research use | yes as a carrier, if the app runs by itself | 5 |
| LoRaWAN gateways reused for DTN between farms | farm clusters | about 99 % delivery in simulation ([Kuntke et al. 2026](https://doi.org/10.17705/1itd.032119)) | existing gateway plus local software | 868 MHz SRD | simulation only | yes for neighbours, with preparation | 5, 7 |

TTN lists 12 Danish communities but shows no gateway count ([TTN Denmark](https://www.thethingsnetwork.org/country/denmark/)). Gateways normally forward over the internet, so they need local software to work in a crisis.

Mobility-based delivery is deferred under the scope rule.

### 3.5 Sound, light and paper

| Pathway | Range | Capacity | User and equipment | Legal basis | Maturity | Older users | Layer |
|---|---|---|---|---|---|---|---|
| Data over sound (ggwave, MIT) | room scale (not stated in the source) | 8–16 B/s (D), so an 85 B capsule takes about 5–11 s and a 133 B capsule about 8–17 s (calculation) | loudspeaker and microphone; phones | none | library with apps (D) | yes for receiving, if the app is installed | 4, 5 |
| QR code with a signed capsule, on paper at help points or shown on TV | line of sight | a 133 B capsule fits easily | phone camera and app | none | QR is mature; PAI has not tested it | with preparation | 4, 6 |
| A notice in the window or at the door ("We are OK" / "Help wanted") | street | 1 bit per sign | paper | none | not documented in a source here | yes | 1, 6 |

The window sign is a PAI idea without evidence. I looked for evidence of Japanese practice but did not find a source I could verify.

A related practice is documented. Japan's Disaster Emergency Message Dial 171 exists. In one survey of 114 international students, 23.7 % knew how to use it, and 46.5 % had agreed how to confirm their safety with family ([Koike et al. 2024](https://doi.org/10.31662/jmaj.2024-0049)).

### 3.6 Satellite for ordinary people

| Pathway | Coverage | Capacity | User and equipment | Status in Denmark | Older users | Layer |
|---|---|---|---|---|---|---|
| Apple Emergency SOS via satellite | 21 countries listed | short texts, emergency services only | iPhone 14 or later | **not listed for Denmark** (P/D, [Apple](https://support.apple.com/en-euro/101573), retrieved 18 Dec 2026) | n/a | 6 |
| Google Pixel Satellite SOS | 31 countries in the table, including Denmark | emergency services only | Pixel 9 or later, except 9a | **available** (D, [Google](https://support.google.com/pixelphone/answer/15254448?hl=en-GB)) | yes, a guided dialogue | 6 |
| Garmin inReach (Iridium) | global | two-way texts to phones and email; SOS to Garmin Response | device plus subscription | sold in Denmark; availability not stated (D, [Garmin DK](https://www.garmin.com/da-DK/blog/sport-training/hvad-er-anderledes-ved-inreach-enheder/)) | with preparation | 6, 7 at help points |
| Galileo EWSS, warnings from authorities to phones via satellite | EU | short structured alerts | Galileo receivers; smartphone support not yet confirmed | pilot ran Nov 2024–Sep 2026 with about 20 member states; no start date (S, [GPS World](https://www.gpsworld.com/galileo-emergency-warning-satellite-service-moves-closer-to-operational-launch/); P, [EUSPA](https://www.euspa.europa.eu/galileo-ewss)) | yes once phones support it | 4, 6 |

**Analytical note (not from the sources):** satellite navigation signals can be jammed in war. Galileo EWSS should therefore be one pathway among several, not the backbone.

### 3.7 Reuse of existing infrastructure

| Pathway | Reach | Direction | User and equipment | Legal basis (status) | Older users | Layer |
|---|---|---|---|---|---|---|
| Sirens, about 1,000 (P, [BRS](https://www.brs.dk/globalassets/brs---beredskabsstyrelsen/dokumenter/faktaark/sirener-og-sirenen-2024/-ok-faktaark-sirenen-en-.pdf)) | towns | one-way signal; tells people to go inside and listen to DR and TV 2 | none | civil protection | yes | 6 |
| S!RENEN cell broadcast | danger area | one-way text; no app; iPhone 8 with iOS 16.4 or later, Android 11 or later | none | ([BRS](https://www.brs.dk/en/sirenen)) | yes, **but only while the masts transmit** | 4, 6 |
| DR and TV 2 emergency messages, broadcast on FM, DAB and TV | national and regional | one-way, verbatim, with the authority named at start and end | radio; BRS advises a battery or crank radio according to the press | BEK 975/2020 §§ 1–6 and BEK 1343/2025 (P). Political agreement to close FM; no date found (S, [Ingeniøren 2024](https://ing.dk/artikel/fm-radio-er-bedst-i-krisesituation-men-skal-lukkes-uklogt-siger-ekspert)) | yes | 4, 6 |
| Home routers used with the owner's consent and login given in advance | tens of metres per hop | Wi-Fi | router plus PAI software | RLAN Bilag 5 punkt 18.1; consent | yes on the receiving phone | 5, 7 |
| Existing business LoRaWAN gateways | km | data | gateway plus local server | SRD | with preparation | 7 |

## 4. Assessment by group

- **One-way from authorities (C5).** These pathways already exist and carry legal duties. PAI's added value is the *verifiable* copy of the message, a signed capsule shown as verified (P-003). It can be distributed in three ways:
  - as QR on paper and TV;
  - possibly as data over sound inside the radio broadcast (untested; codecs may destroy it);
  - over LoRa from help points.
  The Hawaii lesson from LR-001 still applies: people look for confirmation in several places. Two independent channels carrying the same signed capsule is therefore a design goal.
- **Neighbour to neighbour (C1, C4).** PMR446 is the only pathway that is legal, licence-free, has voice and needs no app. Its weakness is that there is no signature and no receipt. LoRa with preset messages covers C2 with signatures. Phone-to-phone links have become realistic across platforms with iOS 26.
- **Neighbourhood to help point and between help points.** For neighbourhood to help point, the options are LoRa with selective relays (P-005: SF7 only), business gateways and routers. Between help points, the options are licensed amateur operators on HF/VHF in clear text, and satellite messengers at help points.
- **Last resort.** The last resorts are paper, a window sign, and a person who carries the message.

## 5. Recommended combination

| Need | First pathway | Backup | Last resort |
|---|---|---|---|
| Authority to all (C5) | S!RENEN + sirens + DR/TV 2 (existing) | PAI capsule as QR and over LoRa from help points | paper notice at help points; later Galileo EWSS |
| "I am OK" / "Help wanted" from home (C2) | pre-configured LoRa button device (869.4 MHz once confirmed, or 434 MHz punkt 15) | phone-to-phone app (Wi-Fi Aware/BLE) with DTN | window sign; PMR446 voice |
| Conversation between neighbours (C4) | PMR446 on an agreed channel | phone-to-phone app | going there in person |
| Neighbourhood to help point | LoRa with selective relays (SF7) via business relays | routers with consent | carrier with a phone (DTN) |
| Between help points and the municipality | licensed amateur volunteers (HF NVIS/VHF), clear text with signatures | satellite messenger at the help point | courier |

The combination meets the requirement that no single pathway is decisive. Each need has at least two technically independent pathways: radio, Wi-Fi/BLE, satellite, people.

## 6. Next tests

| No. | Test | Type | Needs approval or purchase |
|---|---|---|---|
| T1 | Signed capsule as QR: generate, print or show on screen, and verify offline on Android and iPhone; measure scan time and error rate | software and bench | no for software; phones for the bench |
| T2 | Capsule as data over sound through broadcast audio coding (MP2 for DAB, FM simulation) with ggwave | simulation, open-source codecs | no |
| T3 | P-006: the simulator extended with the 434 MHz punkt 15 channel and MeshCore-style roles (companions do not relay), compared with P-005 | simulation | no |
| T4 | Wi-Fi Aware interoperability between Android and iOS 26, with capsule exchange | bench | yes: two phones |
| T5 | PMR446 range and usability with older users using a fixed voice script | field and user test | yes: purchase and ethics |
| T6 | HF NVIS prediction for Danish distances (ITU-R P.533) and WSPRnet data | desk | no |
| L1 | Written questions to Digitaliseringsstyrelsen: 869.4–869.65 MHz in Danish law; conditions in 00 004 for 434 MHz punkt 15; signed (not encrypted) amateur traffic and third-party traffic | legal | yes: sending requires the project lead's OK |

T1–T3 and T6 can start now without purchases.

## 7. Limitations and deviations from the protocol

- Ranges come from sources, not from measurements. Several pathways have no sourced range.
- SINE was listed in the protocol but was not examined.
- The radio-interface order (power and duty cycle per band) was not read. The 869.4 MHz question therefore remains open.
- The legal readings of BEK 499/2026 come from the PDF on Retsinformation, read through a fetch tool's extraction. Exact wording should be checked in the original before external use.
- The register's links to DTU, AAU and AU were not searched separately.
- The licences of Meshtastic, MeshCore, Reticulum, LXMF, ggwave, Pat and dtn7-go were read in their LICENSE files on 19 December 2026. JS8Call's licence file was not found at the expected path and is not stated.

## 8. References

**Primary legal and official documents**
- [BEK 499/2026](https://www.retsinformation.dk/eli/lta/2026/499/pdf), licence-free use, amateur-radio exams and call signs, in force 1 July 2026.
- [LBK 119/2026](https://www.retsinformation.dk/eli/lta/2026/119/pdf), the Radio Frequencies Act, §§ 13, 27–28 and 32.
- [BEK 975/2020](https://www.retsinformation.dk/eli/lta/2020/975/pdf) and [BEK 1343/2025](https://www.retsinformation.dk/eli/lta/2025/1343/pdf), emergency messages on DR and TV 2.
- [ECC/DEC/(15)05](https://docdb.cept.org/download/1491) (PMR446), [ECC/DEC/(11)03](https://docdb.cept.org/document/430) (CB), and [EFIS Annex 1](https://efis.cept.org/adhoc_grabber.jsp?annex=4) (non-specific SRD).
- BRS: [sirens fact sheet](https://www.brs.dk/globalassets/brs---beredskabsstyrelsen/dokumenter/faktaark/sirener-og-sirenen-2024/-ok-faktaark-sirenen-en-.pdf) and [S!RENEN](https://www.brs.dk/en/sirenen).
- EUSPA: [Galileo EWSS](https://www.euspa.europa.eu/galileo-ewss).

**Project and manufacturer documentation**
- [Meshtastic LoRa configuration](https://meshtastic.org/docs/configuration/radio/lora) and [MeshCore README](https://raw.githubusercontent.com/meshcore-dev/MeshCore/main/README.md).
- [Reticulum manual](https://reticulum.network/manual/whatis.html) and [Reticulum licence](https://raw.githubusercontent.com/markqvist/Reticulum/master/LICENSE).
- [Android Wi-Fi Aware](https://developer.android.com/preview/features/wifi-aware.html), [Bitchat whitepaper](https://github.com/permissionlesstech/bitchat/blob/main/WHITEPAPER.md), [Briar](https://briarproject.org/how-it-works/) and [ggwave](https://raw.githubusercontent.com/ggerganov/ggwave/master/README.md).
- [Apple satellite SOS](https://support.apple.com/en-euro/101573), [Google Pixel Satellite SOS](https://support.google.com/pixelphone/answer/15254448?hl=en-GB) and [Garmin inReach (Danish)](https://www.garmin.com/da-DK/blog/sport-training/hvad-er-anderledes-ved-inreach-enheder/).
- [TTN Denmark](https://www.thethingsnetwork.org/country/denmark/).

**Research**
- [Khamaisi et al. 2025](https://doi.org/10.1145/3770501.3770505)
- [Kuntke et al. 2026](https://doi.org/10.17705/1itd.032119)
- [Liu et al. 2025](https://doi.org/10.48550/arXiv.2504.06406) (preprint)
- [Albrecht et al. 2021](https://doi.org/10.1007/978-3-030-75539-3_16) (not read in full)
- [Koike et al. 2024](https://doi.org/10.31662/jmaj.2024-0049)

**Press and secondary sources**
- [heise on Wi-Fi Aware in iOS 26](https://heise.de/-10446649)
- [GPS World, 16 Dec 2026](https://www.gpsworld.com/galileo-emergency-warning-satellite-service-moves-closer-to-operational-launch/)
- [Ingeniøren, 17 Jun 2024](https://ing.dk/artikel/fm-radio-er-bedst-i-krisesituation-men-skal-lukkes-uklogt-siger-ekspert)
