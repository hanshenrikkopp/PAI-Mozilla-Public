# Source register: verification status

This file records which links from the project lead's source register (19 December 2026) have been opened and checked, and when. A link that was opened but not used is still listed. The register itself is kept by the project lead.

Statuses:
- **verified:** the page or file was opened and its content used.
- **reachable:** the address answered, but its content was not used.
- **blocked:** this environment's network policy refused it.
- **not checked:** not opened yet.

## Section 5: research APIs (checked 19 Dec 2026)
| Source | Status |
|---|---|
| OpenAlex API | reachable |
| OpenAlex connector (claude.ai) | connected by the project lead on 19 Dec 2026 at 19:31 UTC; to be used as the primary tool for literature search, citation look-ups and reference checks in later reviews (decision of the project lead) |
| Crossref API | verified (used for DOI checks) |
| Europe PMC REST API | reachable |
| NCBI E-utilities | reachable |
| arXiv API | reachable |
| GitHub API | reachable (search only) |
| Unpaywall, DataCite, CORE, OpenAIRE, Zenodo, Figshare, ORCID, ROR, Hugging Face, Danmarks Forskningsportal | reachable (allowed by the project lead on 19 Dec 2026; retested the same day) |
| Semantic Scholar | reachable, but answered HTTP 429 (shared rate limit without a key) |
| Elsevier, Clarivate | blocked; key or subscription needed |
| OpenAlex, Crossref and other documentation pages | not checked |

## Section 8: standards (checked 19 Dec 2026)
| Source | Status |
|---|---|
| RFC 9171, RFC 8966 | cited by number; text not re-read in LR-002/LR-003 |
| Common Alerting Protocol 1.2 | not checked in this round (field names used in UI_REQUIREMENTS U10 to be verified) |

## Section 9: offline communication (checked 19 Dec 2026)
| Source | Status | Used in |
|---|---|---|
| reticulum.network (manual) | verified | LR-002, LR-003 |
| github.com/markqvist/Reticulum | verified (LICENSE) | LR-002, LR-003 |
| github.com/markqvist/LXMF | verified (LICENSE) | LR-003 |
| meshtastic.org | verified (LoRa config, encryption) | LR-002, LR-003 |
| meshcore.co.uk | not checked; the MeshCore GitHub README and licence verified instead | LR-002, LR-003 |
| briarproject.org | verified (how it works) | LR-002, LR-003 |
| datatracker.ietf.org/wg/dtn | verified | LR-003 |
| github.com/nasa-jpl/ION-DTN | verified (README); licence file not found | LR-003 |
| lora-alliance.org | not checked; LoRaWAN Relay read on TTN docs | LR-003 |
| bluetooth.com | verified (Auracast) | LR-003 |
| wi-fi.org | not checked; HaLow from a press source | LR-003 |
| developer.android.com Wi-Fi Aware | verified | LR-002, LR-003 |
| developer.apple.com Multipeer Connectivity | verified | LR-003 |
| developers.google.com Nearby Connections | verified | LR-003 |
| openwrt.org | not checked; licence verified in the source repository | LR-003 |
| open-mesh.org (BATMAN-adv) | not checked; licence verified in the source mirror | LR-003 |
| rfc-editor.org RFC 8966 | not re-read | LR-003 |
| libp2p.io, ipfs.tech, syncthing.net | not checked; licences verified in the source repositories | LR-003 |
| matrix.org | verified (Pinecone repository) | LR-003 |

## Section 12: accessibility (checked 19 Dec 2026)
| Source | Status | Used in |
|---|---|---|
| W3C WAI cognitive | verified | UI_REQUIREMENTS |
| WCAG 2.2 (Target Size) | verified | UI_REQUIREMENTS |
| WCAG2Mobile | verified | UI_REQUIREMENTS |
| European Accessibility Act, UN CRPD, WHO, IAAP, G3ict, NV Access, Android and Apple accessibility, Ældre Sagen, Danske Handicaporganisationer | not checked | |

## Section 1: university portals
DTU, AAU and AU returned 403 in the project lead's own test. They were not searched separately here. Their papers are reached through Crossref, OpenAlex and arXiv.
