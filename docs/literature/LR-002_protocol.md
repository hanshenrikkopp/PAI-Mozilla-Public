# LR-002: Mapping of communication pathways, protocol

- **Status:** registered 19 December 2026, before the mapping was carried out.
- **Type:** a structured technology mapping (scoping review of technologies, standards, rules and field evidence). No measurements are made.
- **Requested by:** the project lead. His priority is communication pathways and ways of communicating. Energy, power supply and mobility are deliberately left for last and are out of scope here.

## 1. Question
Which pathways can carry a short message between people, or from an authority to people, in Denmark when the internet and mobile networks are down? Which combination of pathways covers the most needs, and what has to be tested next?

## 2. Pathways to be covered
1. Licence-free radio on the bands that ordinary people may use (for example 27 MHz CB, PMR446, short-range devices at 433, 868 and 2,400 MHz).
2. Licensed radio: amateur radio on HF, VHF and UHF, including digital modes, and the emergency-service network (SINE) as a comparator.
3. Mesh over LoRa, Wi-Fi and Bluetooth, and phone-to-phone links without infrastructure (Wi-Fi Aware, Wi-Fi Direct, Bluetooth, platform frameworks).
4. Delay-tolerant networking, where a person or vehicle carries the message.
5. Sound, light and other carriers (acoustic data, optical signals, paper and QR codes).
6. Satellite services available to ordinary people (phone-to-satellite emergency messaging, satellite messengers, satellite broadcast warnings).
7. Reuse of existing infrastructure: broadcast radio and TV, cell broadcast, sirens, existing LoRaWAN gateways, and home routers used with the owner's consent.

## 3. Attributes recorded per pathway
Range per hop; capacity; what it demands of the user and of equipment; legal basis in Denmark or the EU, with source status; maturity; who has tested it and how; place in the PAI layer model; and whether an older or vulnerable person can use it without technical help (yes, with preparation, or no).

## 4. Sources
- The project lead's source register of 19 December 2026, sections 8 (standards), 9 (offline communication, mesh and preparedness technology) and 12 (accessibility). Each link is checked in the original before use.
- Primary documents: standards, regulations, ECC/CEPT decisions, official product and project documentation.
- Peer-reviewed field studies found through Crossref, OpenAlex and arXiv.
- Danish legal texts on Retsinformation where they can be read; otherwise the source status is stated.

## 5. Rules
- A figure is given only with its source. Manufacturer and project claims are marked as such.
- Current law is kept separate from proposals for change.
- A pathway is marked "realistic for an older or vulnerable user" only if it works with a device the person already has or a pre-configured one, with at most one action to send or receive.

## 6. Output
`docs/literature/LR-002_pathways.md`: a table per pathway with the attributes above, a short assessment per group, a recommended combination of pathways that back each other up, and the tests that the combination needs.

## 7. Known limitations
- No pathway is measured here. Ranges come from sources, not from PAI's own tests.
- The mapping is written by the same party that designs PAI Connect.
