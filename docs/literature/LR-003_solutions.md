# LR-003: Existing solutions to learn from or reuse

- **Status:** first version, 19 December 2026. Carried out under the protocol registered beforehand in [LR-003_protocol.md](LR-003_protocol.md).
- **Method:**
  - Official documentation and licence files were read for each technology.
  - Peer-reviewed and institutional sources were read for the neighbouring fields.
  - Each research API was called once with a test query.
  - Source codes are as in [LR-002](LR-002_pathways.md): P is primary or official, D is project or manufacturer documentation, R is peer-reviewed, and S is secondary.

## 1. Summary

1. **Berlin has already built PAI's help-point model, and tested it in the field.** The "Katastrophenschutz-Leuchttürme" project (2012–2015, BMBF, about €2.3 million) planned about 60 powered contact points with radio links to the crisis staff. Under them came about 447 neighbourhood points with no technology, run by residents ([Berliner Feuerwehr brochure](https://www.berliner-feuerwehr.de/fileadmin/bfw/dokumente/Forschung/Katschutz-Leuchttuerme/KatL-Broschuere_web_usb.pdf), P). The public uses the points' Wi-Fi with *any browser*. This is the strongest single idea for PAI: a help point that serves a local web page needs no app on the citizen's phone.
2. **A help point without a working link is "a warm room".** Ukraine now requires every Point of Invincibility to have power-independent internet, either Starlink or xPON fibre, which can run 72 hours without power. Earlier failures were noticed through complaints on social media, not through monitoring ([United24, 25 Dec 2025](https://united24media.com/latest-news/ukraine-turns-to-starlink-and-fiber-to-keep-blackout-shelters-online-14560), S). PAI's help points must therefore monitor and report their own link status.
3. **People seek confirmation before they act, and fast channels carry little information.** The Protective Action Decision Model describes "milling", where people confirm the danger and relay the warning before acting ([Lindell & Perry 2012](https://doi.org/10.1111/j.1539-6924.2011.01647.x)). Sirens are fast but say little. This supports UI requirements U9 and U10 and the LR-002 rule of at least two channels.
4. **Accessible alerts need several modes and a second layer of detail.** In US surveys of 628 disabled respondents, 61–67 % said the broadcast alert sound did not get their attention. The authors recommend several modes, adjustable alert tones, working text-to-speech and a link to more detail ([Wireless RERC 2015](https://wirelessrercarchive.gatech.edu/sites/default/files/content/newroom/Ex%20Parte%20_WEA_EAS_ResearchBrief_FINAL.pdf), grey literature).
5. **The nearest technical counterpart signs broadcasts but trusts the first key it sees.** Meshtastic 2.8 signs broadcasts with XEdDSA, but by default it still accepts unsigned packets. It trusts the first public key it sees for a node, and its default channel key is public ([Meshtastic encryption](https://meshtastic.org/docs/overview/encryption/), D). PAI's capsule and certificate model (P-003) is stricter. If PAI uses Meshtastic as a carrier, PAI must verify every capsule itself.
6. **Phone-to-phone frameworks stop in the background on iOS.** Apple's Multipeer Connectivity stops advertising, stops browsing and drops sessions when the app goes to the background ([Apple](https://developer.apple.com/documentation/multipeerconnectivity.md), D). This limits automatic DTN carrying on iPhones. LR-002 already made that pathway conditional "if the app runs by itself", and this is the reason.
7. **Reuse instead of building:**
   - Babel or BATMAN-adv on OpenWrt for router meshes.
   - Bundle Protocol v7 (dtn7-go) for carried messages.
   - Meshtastic or MeshCore radios as carriers.
   - ggwave and QR for the last metre.
   - Matrix's Pinecone (Apache-2.0, experimental) as the closest open model of a phone mesh across platforms.
   - The Reticulum reference code is excluded by its licence.

## 2. Technologies from the source register

"Older users" uses the LR-002 rule: **yes** means an existing or pre-configured device with at most one action, and **with preparation** means someone must install or set it up beforehand.

| Technology | What it does | Licence (checked 19 Dec 2026) | Maturity | Older users | What PAI can take | Agrees with or contradicts PAI |
|---|---|---|---|---|---|---|
| Reticulum | Encrypted network stack over any carrier above 5 bit/s with a 500 B MTU (D) | Reticulum License: no use in systems able to harm people and none in AI training data; **not OSI open source** | core described as complete (D) | no | the protocol ideas (the protocol is public domain), not the code | contradicts the software rule if the code is reused |
| LXMF | Message format on Reticulum | Reticulum License | in use (D) | no | design ideas for store-and-forward messages | overlaps PAI's capsule; same licence problem |
| Meshtastic | LoRa mesh; EU_868 on 869.4–869.65 MHz; hop limit 3 by default, 7 at most; signed broadcasts from 2.8 (D) | GPL-3.0 | widely used; field study R ([Khamaisi et al. 2025](https://doi.org/10.1145/3770501.3770505)) | with preparation | radios as carriers; its signature policy as a comparison | accepts unsigned packets by default and trusts on first use; PAI requires authority certificates |
| MeshCore | LoRa mesh with companions that do not relay and dedicated repeaters (D) | MIT | young; no peer-reviewed field test found | with preparation | the role split matches P-005's selective relays | agrees: fewer relays, chosen roles |
| Briar | Messenger that syncs over Tor, Bluetooth, Wi-Fi or memory cards (D) | GPL-3.0 | mature on Android | with preparation | sync over memory cards as a DTN carrier | iOS not mentioned on the pages read |
| IETF DTN WG | Bundle Protocol v7, BPSec, TCP convergence layer; RFC 9758 addressing, RFC 9675 management (P) | IETF standards | active working group | n/a | message format and security blocks for carried messages | agrees with PAI's store-and-forward |
| NASA ION-DTN | Reference implementation of DTN (D) | licence file not found at the expected path; **not confirmed** | used in space missions (D) | no | reference for tests only until the licence is confirmed | unknown |
| LoRa Alliance: LoRaWAN Relay TS011 | Standard relay; one relay serves at most 16 devices; needs a network server that supports relay (D, [TTN](https://www.thethingsnetwork.org/docs/lorawan/lorawan-relay/)) | specification | standardised | no | the relay idea for business gateways | depends on a central network server; PAI must work without one |
| Bluetooth SIG: Auracast | Broadcasts audio to an unlimited number of receivers, including hearing aids (D, [Bluetooth SIG](https://www.bluetooth.com/blog/auracast-broadcast-audio-in-the-real-world)) | specification | in products since 2024 | **yes** for hearing-aid users with compatible devices | read-aloud announcements at help points; emergency use is not mentioned by the source | new channel; untested by PAI |
| Wi-Fi Alliance: Wi-Fi HaLow (802.11ah) | Long-range Wi-Fi; in Europe 863–868 MHz, five channels, a few hundred kbit/s (S, [Notebookcheck](https://www.notebookcheck.net/802-11ah-Wi-Fi-with-10-miles-of-range-to-gain-importance-in-Europe-with-major-limitations.947809.0.html)) | certification programme | entering Europe 2026 | no | candidate link between business relays | rules on power and duty cycle not checked |
| Wi-Fi Aware (Android 8+, iOS 26) | Direct Wi-Fi between phones without an access point (D) | platform API | shipped | with preparation | phone-to-phone link across platforms | agrees with LR-002 |
| Apple Multipeer Connectivity | Discovery and sessions over Wi-Fi and Bluetooth on Apple devices (D) | proprietary | mature | with preparation | Apple-only fallback | stops in the background; Apple-only |
| Google Nearby Connections | Fully offline peer-to-peer over Bluetooth, BLE and Wi-Fi; Android and Swift guides (D) | Android SDK through Google Play services (proprietary) | mature | with preparation | none under the software rule | contradicts the software rule (closed dependency) |
| OpenWrt | Open router firmware (D) | GPL-2.0-only | mature | no (for the router owner) | base for help-point and router software, with the owner's consent | agrees with the router track |
| B.A.T.M.A.N. advanced | Layer-2 mesh routing in the Linux kernel | GPL-2.0 | mature (Freifunk communities) | no | mesh between help points and business routers | agrees |
| Babel (RFC 8966) | Distance-vector routing for wired and wireless meshes (P) | IETF standard | standardised | no | routing between help points | agrees |
| libp2p | Peer-to-peer networking library | MIT | mature | no | peer discovery on a local network | needs IP; not for LoRa |
| IPFS (Kubo) | Content-addressed storage and transfer | MIT / Apache-2.0 | mature | no | content addressing for notices shared between help points | heavy for small devices |
| Syncthing | Continuous file synchronisation between devices | MPL-2.0 | mature | with preparation | syncing notices and lists between help points on a local network | agrees |
| Matrix (Synapse; Pinecone P2P) | Federated chat; Pinecone is experimental P2P with BLE discovery on Android and iOS without configuration (D, [Pinecone](https://github.com/matrix-org/pinecone)) | Synapse now AGPL-3.0 (element-hq); Pinecone Apache-2.0 | Pinecone "incredibly experimental" (D) | no | Pinecone as a model for a cross-platform phone mesh | experimental; not a base for PAI yet |

The capability notes for libp2p, IPFS, Syncthing, BATMAN-adv and Babel are general descriptions. Only their licences and the RFC number were checked in this round.

## 3. Solutions from neighbouring fields

| Solution | Field | Problem | How | What worked / what failed | What PAI can take |
|---|---|---|---|---|---|
| Katastrophenschutz-Leuchttürme, Berlin (P) | civil protection | the public cannot reach authorities during a long blackout | about 60 powered points with radio links to the crisis staff; about 447 resident-run neighbourhood points without technology; Wi-Fi and any browser at the point; priority order: public information, then messages between authorities, then citizen registrations | two-day field test. Lessons: households are poorly prepared, vulnerable groups are hit hardest, neighbours are very willing to help, and volunteers are not insured | the two-level model (help point and neighbourhood point); a **browser page at the help point** instead of an app; the priority order; the legal gaps as items for the policy paper |
| Points of Invincibility, Ukraine (S) | wartime civil defence | heat, power and connectivity during attacks on the grid | public hubs; now required to have Starlink or xPON fibre (72 h without power) | failed: links went down unnoticed and were found through social media | the help point must check and report its own link status; two independent backhauls |
| ETC Services for Communities (P, [ETC catalogue](https://www.etcluster.org/sites/default/files/documents/ETC2025_Guidance-ETC%20Services%20Catalogue.pdf)) | humanitarian (UN WFP-led cluster) | affected people lose contact and information | charging stations, free phones, internet, a two-way feedback call centre, rebuilt community FM radio | reused for COVID-19 messages in four regions | charging and a "phone corner" at help points; a two-way feedback channel; local FM as a one-way channel for those who cannot read |
| ICRC Restoring Family Links (P, [ICRC 2019](https://www.icrc.org/en/document/cyclone-idai-website-launched-help-families-find-missing-relatives)) | humanitarian | families separated by disaster or war | a website to say "I am alive" or report someone missing; volunteers register people on the ground | over 200 registered as missing at launch after Cyclone Idai | PAI's *I am OK* could feed a help-point list that volunteers can also fill in by hand |
| Japan's Disaster Emergency Message Dial 171 | national telecoms | relatives cannot reach each other | a voice message board keyed by phone number | only 23.7 % of 114 surveyed foreign students knew how to use it ([Koike et al. 2024](https://doi.org/10.31662/jmaj.2024-0049)) | an *I am OK* board keyed by phone number; it has to be practised beforehand |
| "Om krisen eller kriget kommer", Sweden (P, [MCF press release](https://mcf.mynewsdesk.com/pressreleases/snart-landar-broschyren-om-krisen-eller-kriget-kommer-hos-drygt-fem-miljoner-hushaall-i-sverige-3354652.pdf)) | civil defence | people do not know what to do | a paper brochure sent to about 5.2 million households in 2024, in easy Swedish, braille, audio, sign language and 10 more languages | effect not evaluated in the sources read | a paper twin in many formats (U15); the same accessibility formats |
| Protective Action Decision Model ([Lindell & Perry 2012](https://doi.org/10.1111/j.1539-6924.2011.01647.x)) | crisis behaviour | why people delay protective action | exposure, attention and comprehension come first; uncertainty triggers seeking information; social cues matter | jargon and single-language messages failed | notices that give a concrete protective action; show confirmations from several sources; avoid jargon |
| Wireless RERC surveys of accessible alerts (grey literature, 2015) | accessibility | alerts fail disabled people | surveys of 628 respondents, 2011–2014 | 61–67 % said the broadcast alert sound did not get their attention; text-to-speech problems | U2, U5 and U14; an adjustable alert tone; vibration; a second layer of detail |
| Mechanical backhaul and DakNet ([Seth et al. 2006](https://doi.org/10.1145/1161089.1161127)) | development research | rural kiosks without affordable links | buses as data ferries carrying DTN bundles; contacts of 20 s–5 min moving 100 kB–50 MB | routing was unsolved, gateway waits added days, and PKI revocation works poorly offline | carriers between help points; revocation must work offline (P-003 already tests this) |
| Serval Mesh ([Gardner-Stephen et al. 2013](https://doi.org/10.1109/ghtc.2013.6713674) (not read in full)) | humanitarian technology | phones without towers | Android mesh and mesh extenders | current status not checked | a precedent for phone mesh; its history should be read before P-006 |
| ATAK-CIV ([GitHub](https://github.com/deptofdefense/AndroidTacticalAssaultKit-CIV)) | military and civil response | shared situational awareness | an Android map tool with plugins, including Meshtastic | repository archived on 2 May 2025 | none for citizens; a possible help-point tool for responders |

## 4. Research APIs

Tested on 19 December 2026 with one query each from the cloud environment. The project lead's own PC environment had no network access in this session.

| API | Result | Note |
|---|---|---|
| OpenAlex | works | no key needed |
| Crossref | works through the review helper; a direct call got HTTP 429 (rate limit) | polite rate needed |
| Europe PMC | works | |
| NCBI E-utilities | works | |
| arXiv | works | |
| GitHub REST | search works; repository endpoints refused for repositories not attached to this session | |
| Unpaywall, DataCite, CORE, OpenAIRE, Zenodo, Figshare, ORCID, ROR, Hugging Face, Danmarks Forskningsportal | first blocked by the network policy; work after the project lead allowed them the same day | |
| Semantic Scholar | allowed, but rate-limited without a key (HTTP 429) | a free key can be requested |
| Elsevier (Scopus), Clarivate (Web of Science) | blocked here, and **need a key or subscription** | |

## 5. What PAI should do next

1. **Add the help point's local web page to the design.**
   - The help point serves Wi-Fi and a page any browser can open, with the four start choices, notices and the *I am OK* board.
   - This removes the need to install an app beforehand for the most vulnerable users. It follows the Berlin model.
   - It becomes UI requirement U17 in the next version.
2. **Monitor the help point's own link status.** The help point reports its own links (LoRa, HF and satellite) to the municipality.
3. **Use the Berlin priority order as a test parameter in P-006.** Public information first, then messages between authorities, then citizen registrations.
4. **Treat Meshtastic and MeshCore as carriers only.** PAI verifies every capsule itself, whatever the carrier's signature policy.
5. **Read the Serval and Pinecone histories before designing phone mesh (P-006).** Record why they stalled.
6. **Ask Digitaliseringsstyrelsen about Wi-Fi HaLow and Auracast.** Add them to the list of questions to Digitaliseringsstyrelsen, which needs the project lead's OK before sending.

## 6. Limitations
- Several entries rest on documentation, and some rest on press reports. They are marked.
- The Serval paper was not read in full. The DakNet original (Pentland et al. 2004) was not read, and is known here only through Seth et al.
- The Berlin field test lasted two days. Its results are not a large evaluation.
- The ION licence and the iOS status of Briar remain open.
