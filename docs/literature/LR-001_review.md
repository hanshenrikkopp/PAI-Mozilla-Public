# LR-001: What research offers PAI Connect

- **Protocol:** [LR-001_protocol.md](LR-001_protocol.md), registered before the searches.
- **Date:** 19 December 2026.
- **Status:** first version. Findings are separated from proposals; proposals are hypotheses to test, not results.

## Summary
Most of what PAI Connect has built has a recognisable research lineage, and that is useful rather than embarrassing. It means the design can lean on tested ideas and be honest about what is new. Five findings matter most:

1. **Selective relaying is a 27-year-old idea.** P-005's rule (forward only if no receipt was overheard) belongs to the family of counter-based broadcast suppression ([Ni et al. 1999](https://doi.org/10.1145/313451.313525)) and the Trickle algorithm ([Levis et al. 2011](https://doi.org/10.17487/rfc6206)). PAI should cite them, and can borrow their tuning (a redundancy constant k of 3–4 in Ni et al.; 1–5 in Trickle).
2. **Post-quantum authority messages are possible on a narrow channel, but not with one signature per message.** Galileo's navigation-message authentication uses a hash chain with delayed key release (TESLA), bootstrapped by a public-key signature that is sent rarely ([Junquera-Sánchez et al. 2024](https://doi.org/10.33012/navi.648)). Hash chains are believed to resist quantum attacks; only the rare bootstrap signature needs a post-quantum scheme.
3. **People do not trust an alert because it is authentic.** After Hawaii's false missile alert, 73 % of respondents in a convenience sample sought confirmation elsewhere ([Ling & Oppegaard 2021](https://doi.org/10.1177/2056305121999661)). A valid signature is necessary but does not by itself create trust.
4. **Shared LoRa channels are interference-limited, and listening before talking is unreliable.** Coverage falls exponentially with the number of same-SF senders ([Georgiou & Raza 2017](https://doi.org/10.1109/lwc.2016.2647247)), and channel activity detection was unreliable beyond a few hundred metres in one field study ([Pham & Ehsan 2021](https://doi.org/10.3390/s21030825)). This agrees with P-002 and P-005, and argues against relying on carrier sensing.
5. **The router idea and the business layer have academic counterparts.** MapMesh proposes city-scale routing over existing Wi-Fi access points with software changes only ([Liu et al. 2025](https://doi.org/10.48550/arXiv.2504.06406), preprint). Kuntke et al. reuse farms' existing LoRaWAN gateways for crisis messaging between neighbours ([Kuntke et al. 2026](https://doi.org/10.17705/1itd.032119)).

## Part A: Networks and channels

### Crisis communication without networks
Field evidence shows that infrastructure-free messaging works for small text messages, but that delivery is slow and partial. In a scripted blackout exercise with 125 participants, smartphones running a delay-tolerant network over Wi-Fi created 11,042 messages with a mean size of 290 bytes ([Álvarez et al. 2018](https://doi.org/10.1145/3264844.3264845)). An average multicast reached about 22 % of the network within its 60-minute lifetime, and the best reached 69 %. Connections had a median distance of 30 m, and rain that drove people indoors visibly reduced connectivity.

The closest system to PAI Connect is a Swiss prototype that pairs Meshtastic LoRa radios with a smartphone app, signed messages and community moderation ([Khamaisi et al. 2025](https://doi.org/10.1145/3770501.3770505)). In urban Zürich, the 868 MHz "LongFast" setting reached 1,274 m with 92 % packet delivery, using ten nodes. Two details matter for PAI. First, the channel shared with more than 30 outside devices showed markedly worse signal-to-noise ratio, so congestion appeared even in a small test. Second, identity verification required a government-ID back end before the crisis, and the authors note that this blocks spontaneous participation.

*Means for PAI:* PAI's capsule (85–137 bytes) is well below the message sizes users produced in the German field test, which supports preset messages. *Challenges:* P-002 to P-005 assume static households. Álvarez et al. show that people move in groups and gather at events, which changes who can hear whom.

### LoRa capacity and channel sharing
The basic limit of LoRa is co-spreading-factor interference, not spectrum. A stochastic-geometry analysis shows that coverage probability decays exponentially with the number of devices on the same spreading factor, because it becomes ever less likely that the wanted signal is 6 dB stronger than any interferer ([Georgiou & Raza 2017](https://doi.org/10.1109/lwc.2016.2647247)). Measurements and simulation by [Bor et al. 2016](https://doi.org/10.1145/2988287.2989163) put a single sink with static settings at about 64 nodes before delivery falls below 90 %. Dynamic choice of spreading factor and power, or more receivers, raised that to over 1,000 nodes in their model; the authors call this optimistic.

Carrier sensing does not rescue a dense channel. In field tests at Pau, channel activity detection was stable to about 400 m with one chip and unstable or blind beyond 1.3 km, although packets were still received there ([Pham & Ehsan 2021](https://doi.org/10.3390/s21030825)). With eight senders in a 100 m square, almost all packets were lost. The authors conclude that detection is not reliable enough for listen-before-talk, and that the capture effect cannot compensate when several nodes collide.

*Means for PAI:* this supports P-002's ALOHA-style model with a 6 dB capture threshold, and P-005's finding that SF7 works while SF12 saturates. *Challenges:* PAI's help point is a single receiver. Bor et al. suggest that several receivers (for example, business nodes that also act as help points) may matter more than better relaying.

### Relaying and flooding
P-005's selective relay is a variant of counter-based suppression. [Ni et al. 1999](https://doi.org/10.1145/313451.313525) showed that a host which cancels its rebroadcast after hearing the same packet C times keeps reachability close to flooding for C ≥ 3, while saving roughly 27–67 % of rebroadcasts in dense maps and 8–20 % in sparse ones. Trickle generalises the idea: a node transmits at a random time in an interval only if it has heard fewer than k consistent messages ([Levis et al. 2011](https://doi.org/10.17487/rfc6206)). Trickle's specification warns that mismatched parameters cause uneven load, and that an attacker can suppress messages by sending "consistent" ones.

Two lines of work take a different route. Concurrent transmission lets several relays send the same packet at nearly the same time, so that collisions become constructive rather than destructive ([Liao et al. 2017](https://doi.org/10.1109/access.2017.2755858) (not read in full); [Zhu et al. 2019](https://doi.org/10.1109/access.2019.2898239) (not read in full)). Delay-tolerant LoRa overlays use store-carry-forward instead of immediate relaying: BPoL runs the Bundle Protocol over LoRa and reached above 60 % delivery in an emulated city scenario with its best routing strategy, while naive strategies delivered far less ([Schmidt et al. 2023](https://doi.org/10.1109/ghtc56179.2023.10354717)).

*Means for PAI:* P-005 should cite Ni et al. and Trickle, and could test a threshold k > 1 instead of PAI's current "one receipt suppresses". *Challenges:* the Trickle security note applies to PAI. An attacker could suppress relays by faking receipts unless receipts are authenticated, which capsule v1 does (receipts are signed).

### Reusing existing equipment
Two studies make the router idea and the business layer concrete. MapMesh routes packets between buildings over existing Wi-Fi access points, using building maps instead of routing messages, and suppresses a rebroadcast when a better-placed device is overheard ([Liu et al. 2025](https://doi.org/10.48550/arXiv.2504.06406), preprint). It needs only software on the access points and an app on phones. Its simulations cover 60 cities, and a small testbed used OpenWrt-based devices. The authors assume Wi-Fi links of about 70–100 m between buildings. Kuntke et al. reuse commodity LoRaWAN gateways on farms for delay-tolerant messaging between neighbours ([Kuntke et al. 2026](https://doi.org/10.17705/1itd.032119)). In simulations of 40 farm clusters, epidemic routing delivered about 99 % of messages in the static case, and a node cost from about €250. Neither study asked owners whether they would accept their equipment being used this way.

*Means for PAI:* the router and business-relay ideas are researchable, and these papers give methods and baselines. *Challenges:* both studies are technical. PAI's rule of consent from the owner, and its interest in owners' willingness, is a gap neither fills.

## Part B: Trust and people

### Authenticating authority messages
Signed emergency alerts on a narrow channel are proven practice. [Lee et al. 2019](https://doi.org/10.1145/3307334.3326082) spoofed LTE presidential alerts with open-source software and a software radio, reaching 90 % of phones over part of a building with 0.1 W. Their proposed fix signs each alert with Ed25519, adding 68 bytes (a 64-byte signature and a 4-byte time stamp); the journal version keeps this design and notes that it says nothing on key revocation ([Lee et al. 2021](https://doi.org/10.1145/3481042)). This is the same primitive and nearly the same overhead as capsule v1, arrived at independently.

The post-quantum step is harder. On a DTU test of an ESP32 LoRa board, Falcon-512 signatures were 752 bytes and Dilithium5 4,627 bytes ([Nielsen et al. 2025](https://doi.org/10.5220/0013508400003979)); the authors measured over Wi-Fi, not LoRa. The ML-DSA standard's smallest signature is 2,420 bytes ([NIST 2024](https://doi.org/10.6028/NIST.FIPS.204) (not read in full)). None fits a single LoRa packet. Galileo's authentication service faces the same constraint and solves it with TESLA: messages carry short MACs, keys from a one-way hash chain are released later, and only the chain's root is signed with public-key cryptography ([Junquera-Sánchez et al. 2024](https://doi.org/10.33012/navi.648); [Perrig et al. 2005](https://doi.org/10.1184/r1/6073610) (not read in full)). Junquera-Sánchez et al. find that a post-quantum signature for the root key would need about 67 message blocks with Falcon, and that stateful hash-based signatures are the lightest quantum-resistant option for the rare root signature.

*Means for PAI:* this offers a concrete path to quantum resistance. Sign a hash-chain root rarely, with ML-DSA or a stateful hash-based scheme over many packets, and authenticate individual authority messages with short MACs. *Challenges:* TESLA needs loose time synchronisation and delays verification until the key is released, which conflicts with C5's wish for immediate trust in urgent messages.

### How people respond to alerts
Authenticity is not the same as trust. In a convenience sample of 418 Hawaii residents after the 2018 false missile alert, 28 % first believed it, 45 % were unsure, and 73 % sought confirmation from other sources ([Ling & Oppegaard 2021](https://doi.org/10.1177/2056305121999661)). Many called close family, and some took failed calls as confirmation that the emergency was real. Guidance reviewed by [Omori et al. 2017](https://doi.org/10.1007/s10694-017-0653-3) recommends that a short warning name the source first, then the action, hazard, location and time; that it be repeated in full at least once; and that it reach people through several channels.

*Means for PAI:* the preset capsule can carry source, action and area in its header, which matches this order. *Challenges:* C5 assumes that a verified message will be trusted. The evidence suggests users will still look for confirmation, so PAI should show corroboration (for example, "also received from the municipality's node") rather than rely on a "verified" mark alone.

### Older adults and vulnerable groups
Communication-related vulnerability arises at three stages: getting the message, understanding it, and acting on it ([Hansson et al. 2020](https://doi.org/10.1016/j.ijdrr.2020.101931)). It is shaped by individual, social-structural and situational drivers, and the authors stress that it depends on context rather than on fixed groups. Older adults are not reluctant users by default. In two US convenience surveys (1,042 and 714 responses), older adults reported equal or higher preparedness, and perceived usefulness predicted willingness to use new technology ([Bennett Gayle et al. 2026](https://doi.org/10.1016/j.ijdrr.2026.106536)).

Fairness also has a technical side. In an agent-based model of 500 phones, plain mesh networking left only 18 % of phones connected after 24 hours, because relaying drained low batteries first. A protocol that gave hub roles to phones with fuller batteries kept 99 % connected ([Banerjee et al. 2021](https://doi.org/10.1038/s41598-021-86635-y)).

*Means for PAI:* relay duty should follow battery and mains power, which supports giving businesses (mains-powered, often with backup) the relay role. *Challenges:* P-002 to P-005 ignore energy. A household device that relays for its neighbours may run flat before it sends its own "Mangler medicin".

## Contradicting and cautionary evidence
- **Mesh apps have failed in practice.** Bridgefy, used in large protests, was shown to allow tracking, impersonation and plaintext recovery ([Albrecht et al. 2021](https://doi.org/10.1007/978-3-030-75539-3_16) (not read in full)). Cryptography designed in-house needs external review before use.
- **LoRa can be jammed cheaply**, including by jammers that respect the duty cycle ([Haque & Saifullah 2024](https://doi.org/10.1109/iotdi61053.2024.00017) (not read in full)). A crisis network on one licence-free channel is a single point of failure in a conflict, which matters for the war scenario that is PAI's design case.
- **Longer alerts may work better than short ones.** One study compared 360-character and 90-character alerts ([Carlson et al. 2024](https://doi.org/10.1111/1468-5973.12587) (not read in full)); its findings could not be checked here. If longer messages improve action, preset codes need a readable expansion on the device, which PAI's local assistant could supply.

## Ideas to test (proposals, not results)
| Idea | Source of inspiration | Possible protocol |
|---|---|---|
| Suppress a relay only after k ≥ 2 receipts, with Trickle-style intervals | Ni et al. 1999; Levis et al. 2011 | P-006 relay tuning |
| Business nodes as additional receivers, not only relays | Bor et al. 2016 | P-006 or P-007 |
| Assign SF by distance, with relays bridging SF zones | Bor et al. 2016; Zhu et al. 2019 | P-007 adaptive SF |
| Concurrent transmission of the same capsule by relays | Liao et al. 2017; Zhu et al. 2019 | simulation first, then bench test |
| Battery-aware relay roles | Banerjee et al. 2021 | add energy to the simulator |
| TESLA-style authority messages with a rarely sent post-quantum root signature | Junquera-Sánchez et al. 2024; Perrig et al. 2005 | P-008 trust v2 |
| Show corroboration of authority messages from more than one source | Ling & Oppegaard 2021 | user study with older adults (R1, R5) |
| Ask business owners and router owners whether they would take part | gap in Liu et al. 2025 and Kuntke et al. 2026 | interviews (DCDB) |

## Reference status
| Reference | Read |
|---|---|
| Álvarez et al. 2018; Khamaisi et al. 2025; Liu et al. 2025 (preprint); Georgiou & Raza 2017 | full text (arXiv versions) |
| Ni et al. 1999; Levis et al. 2011; Bor et al. 2016; Pham & Ehsan 2021; Schmidt et al. 2023; Kuntke et al. 2026 | full text |
| Lee et al. 2019; Lee et al. 2021; Nielsen et al. 2025; Junquera-Sánchez et al. 2024 | full text |
| Ling & Oppegaard 2021; Omori et al. 2017 (accepted manuscript); Hansson et al. 2020; Bennett Gayle et al. 2026; Banerjee et al. 2021 | full text |
| Liao et al. 2017; Zhu et al. 2019; Perrig et al. 2005; NIST FIPS 204; Albrecht et al. 2021; Haque & Saifullah 2024; Carlson et al. 2024 | not read in full |

All DOIs were resolved against Crossref or DataCite on 19 December 2026; none carried a retraction or correction notice. Retraction status could not be checked for the three DataCite records (two arXiv preprints and the TESLA report).

Coverage: the university portals in the source register were not searched one by one; their work is reached through Crossref, OpenAlex and arXiv, which index most of it. Paywalled papers marked "not read in full" are cited only for what their records and abstracts state, and no conclusion above rests on them alone. Full texts were read through a fetch tool's account of each paper, so an exact number should be checked against the paper before it is reused.

## Erratum, 21 December 2026 (protocol numbers in "Ideas to test")
The "Possible protocol" column above was written before the protocol register existed, and its numbers are not valid. The text above is kept as written. Correct status, per [the protocol register](../protocols/REGISTER.md):
- **P-006** is reserved for 434 MHz channels and MeshCore-style roles and has no file. The relay-tuning and business-receiver ideas have no protocol number yet.
- **P-007** is the signed capsule as a QR code, not adaptive SF. Adaptive spreading factor was registered as [P-009](../protocols/P-009_adaptive_spreading_factor.md).
- **P-008** is the capsule over sound, not TESLA-style trust. The TESLA idea has no protocol number yet.

Each idea gets the next free number only when its protocol file is committed.

**Search record.** The protocol lists the starting search strings and the inclusion criteria. No log of the queries as run, their hit counts, or the screening and exclusion counts was kept, and none is reconstructed here. The reference-status section records that all DOIs were resolved against Crossref or DataCite. LR-001 is therefore a scoping overview, not a systematic review; a later review should keep a PRISMA-ScR-style search and screening log.
