# PAI Connect: user-interface requirements (draft)

- **Status:** draft v0.2, 19 December 2026. Version 0.2 adds U17. No user has tested any of this.
- **Origin:** the requirements come from three places:
  - the project lead's goals C1–C5 in [CONCEPT.md](CONCEPT.md);
  - the accessibility section (12) of his source register;
  - eight AI-generated concept images he shared on 19 December 2026 as a design direction.
- **Status of the images:** the images were made with an image generator. They show invented people and invented screens. They illustrate a direction. They are not photos of real participants, and they are not evidence that any co-design or user test has taken place. If the images are published, each one must be labelled "AI-generated concept illustration".

## 1. Design direction taken from the images

The images show the same direction throughout:
- A tablet or phone with a short menu of large choices, each with an icon and a short label.
- A clear "Network offline" state.
- Crisis notices in a fixed shape: what is happening, what to do now (a checklist), and when the next update comes.
- A "Read aloud" and a "Simple text" button.
- A printed emergency plan beside the screen.
- Ordinary emergency equipment on the table: a battery or crank radio, a lantern, a power bank, a landline phone.
- Meetings with older people, wheelchair users, people with hearing aids and people with intellectual disabilities. In the images, these people take part in shaping the material.

One mismatch must be fixed before the images are used. The images expand PAI as "Personal AI". On 19 December 2026 the project lead decided that the name is **Personal Accessibility Initiative**, as in the repository and the Mozilla application. Images and older internal documents that say "Personal AI" (the source register of 19 December 2026; other internal files in the project folder have not been checked) must be corrected before they are shown to others. The images' screen texts are also in English, whereas the Danish version must be in Danish (U13).

## 2. Requirements

Each requirement names the goal it serves and its basis.
- **Standard** means a published standard or guidance.
- **Goal** means the project lead's C1–C5.
- **Direction** means the concept images. A requirement based on direction is a hypothesis to be tested, not a finding.

| No. | Requirement | Goal | Basis | How it is tested |
|---|---|---|---|---|
| U1 | **Few choices at a time.** A screen shows no more than six choices. The crisis start screen shows four: *I am OK*, *Help wanted*, *What is happening?*, *Who can I contact?* | C2, C4 | direction; W3C cognitive accessibility guidance ([COGA](https://www.w3.org/WAI/cognitive/)) | task completion without help (RC5) |
| U2 | **Large targets.** Every touch target is at least 44 × 44 CSS px, which is the WCAG 2.5.5 enhanced level. The AA minimum in 2.5.8 is 24 × 24 ([W3C](https://www.w3.org/WAI/WCAG22/Understanding/target-size-minimum)). | C2 | standard | automated check plus a test with users who have tremor |
| U3 | **Icon and text together.** An icon is never shown alone, and text is never the only cue. | C2, C5 | Easy-to-read rule: pictures next to the text they explain ([Inclusion Europe](https://www.inclusion-europe.eu/wp-content/uploads/2017/06/EN_Information_for_all.pdf)) | comprehension test |
| U4 | **Easy-read Danish.** Short sentences, one idea per sentence, active wording, no jargon or percentages, left-aligned, sans-serif at least 14 pt on paper. Text is checked with people with intellectual disabilities. | all | Inclusion Europe easy-to-read rules | review panel |
| U5 | **Read aloud on every screen, offline.** One button reads the screen aloud with an open-source speech engine that runs on the device. The engine is still to be chosen, and its licence must be checked in its own repository. | C2, C5 | direction; register section 12 | test with blind and low-literacy users |
| U6 | **Clear network state.** A fixed band at the top says, in words and with an icon, whether the normal network works. When it does not, the band names the pathway in use, such as "Nødforbindelse via nabo-radio". | C3 | direction; LR-002 | comprehension test |
| U7 | **One action per preset message, with an honest state.** A message is sent with one action. It then shows *stored*, *sent*, *relayed*, *delivered*, *read* or *answered*, and never more than is known. | C2, C4 | goal; the existing simulator already separates these states | simulation (done in P-002 to P-005), then usability test |
| U8 | **Three trust states for authority messages.** *Verified*, *not verifiable* and *rejected* differ in colour, icon, word and sound. A message that is not verifiable must never look like a verified one. The sender's name is shown in plain words. | C5 | goal; P-003 | test vectors (done in P-003), then a comprehension test |
| U9 | **Confirmation from more than one channel.** When the same signed message has arrived by two pathways, the screen says so, for example "Also received via radio". | C5 | LR-001: after the Hawaii false alarm, most people sought confirmation elsewhere | comprehension test |
| U10 | **Fixed notice shape.** Every authority notice has a headline, *What is happening*, *What to do now* (at most three ticks) and *Next update*. | C5 | direction; maps to the CAP fields headline, description, instruction and expires | review against CAP 1.2 |
| U11 | **Contact chain.** *Who can I contact?* shows the person's own chain, such as family, a neighbour or the help point, set up before the crisis. | C1, C3 | direction; goal | setup test |
| U12 | **Health data stays private.** *Missing medicine* and similar messages are never shown on a lock screen or sent in clear text. The screen says who will see the message. | C2 | goal; register section 8 | review and test vectors |
| U13 | **Language.** Danish by default. English and the languages S!RENEN supports can be chosen. | C5 | [S!RENEN](https://www.brs.dk/en/sirenen) sends in Danish and English | review |
| U14 | **Works with assistive technology.** The interface works with screen readers, switch control, system text size up to 200 %, high contrast, and both screen orientations. | all | WCAG 2.2 AA and [EN 301 549 V3.2.1](https://www.etsi.org/human-factors-accessibility/en-301-549-v3-the-harmonized-european-standard-for-ict-accessibility); [WCAG2Mobile](https://www.w3.org/TR/wcag2mobile/) (draft note) | automated checks plus tests with NV Access and the platform screen readers |
| U15 | **Paper twin.** Every crisis screen has a printable version, including the emergency plan with contacts, medicine list and next steps. A signed authority notice can be printed with a QR code (LR-002 test T1). | C3, C5 | direction; LR-002 | print and scan test |
| U16 | **Not only a tablet.** The same four choices exist on a phone, on a tablet, and on a stand-alone button device without a screen, where light and sound show the state. | C2, C3 | goal; LR-002 recommended combination | prototype comparison |
| U17 | **A help-point page in any browser, with no app.** A help point runs its own Wi-Fi and serves a local web page. Phones that connect to it open that page by themselves, as a sign-in page does. The page offers the same four choices as U1 and the U10 notices. It needs no internet, no account and no installed app. Authority notices are shown with their signature checked in the browser where the browser can do so (see §3). The page also says where the nearest help point and neighbourhood point are. | C1, C2, C3, C5 | Berlin's Katastrophenschutz-Leuchttürme (LR-003): the public used the points' Wi-Fi with any browser | bench test with phones the project already has; then a usability test |

## 3. U17 assessed against the other requirements

LR-003 found U17 to be the strongest single idea from neighbouring fields: a citizen who has not installed anything before the crisis can still be reached. That matters most for the people PAI is for, who are the least likely to have installed and kept up an app.

**What supports it**
- No installation, update or account is needed, so it serves C3 for people who did nothing in advance.
- The page can carry U1, U3, U4, U10, U11 (as a look-up at the point), U13 and U16 (any phone or tablet with a browser) unchanged.
- The browser can check the signatures itself. Web Cryptography supports Ed25519 verification in Chrome and Edge from version 137, in Firefox from 129, and in Safari and Safari on iOS from 17.0 ([caniuse](https://caniuse.com/mdn-api_subtlecrypto_verify_ed25519), stored copy of 18 December 2026). The capsule format of P-003 could therefore be verified on the phone, not only at the help point. This has not yet been tested.
- It needs no change to the power or country settings of any radio. The Wi-Fi rules limit range to tens of metres, so the page serves the area of the help point only (CONCEPT.md).

**Where it conflicts, and how this draft resolves it**
| Requirement | Conflict | Resolution in this draft |
|---|---|---|
| U8 (three trust states) | **This is the most serious conflict.** The page itself comes over Wi-Fi. A false access point with the same name could serve a false page that *draws* a "verified" mark. Wi-Fi Enhanced Open (OWE) encrypts an open network without a password ([Wi-Fi Alliance](https://www.wi-fi.org/node/35475)). The Wi-Fi Alliance page describes confidentiality, not authentication. My reading, which is unverified, is that OWE does not stop a false access point. | A browser page may show a notice, but its "verified" mark must not be the only check. The page shows the notice's short code (P-007), which a PAI app or a second help point can check. Printed notices at the point carry the same signed QR code (U15). Whether a page served by the point can be trusted at all needs a threat analysis in THREAT_MODEL.md before any field test. |
| U12 (health data stays private) | A *Missing medicine* message sent from a browser page would cross an open radio link. | The page sends health messages only encrypted to the help point's key, in the browser (X25519 and AES-GCM, as in the capsule). Clear-text health messages are refused, as in the capsule code. Browser support for X25519 has not been checked. |
| U5 (read aloud, offline) | A browser page relies on the phone's own speech voices. Whether these work offline depends on the device and has not been checked. | U5 stays required for the app. On the page, read-aloud is offered where the device supports it, and the U15 paper twin is the fallback. |
| U7 (honest state) | Delivery states beyond *received by the help point* need the PAI network behind the point. | The page shows only what the point knows: *received here*, then *passed on* once it is passed on. |
| U14 (assistive technology) | A page can meet WCAG 2.2 AA, but the automatic opening of sign-in pages behaves differently on Android and iOS and with screen readers. | Test with the platform screen readers on the phones in the bench test. |

**What U17 needs before it can be called a design decision**
1. A threat analysis of false access points and false pages (U8).
2. A bench test on phones the project already has: does the sign-in page open by itself, and does Ed25519 verification work offline in the browser?
3. A protocol registered in advance, like P-001, before any test with users.

## 4. What this does not claim

- No requirement here has been tested with users. The images do not show a real test.
- The target of six choices, the four start choices and the notice shape are design hypotheses. They come from the images and from guidance, not from measurements.
- Co-design with older people, disabled people and their organisations (for example Ældre Sagen and Danske Handicaporganisationer, both named in the register) is planned in [RESEARCH_PLAN.md](../RESEARCH_PLAN.md) (R5). It needs consent procedures and, where required, ethics approval first.

## 5. Next steps

1. Draw low-fidelity screens for U1, U6, U7, U8 and U10 as static HTML in the repository. This uses no user data and no purchases.
2. Add automated checks for U2 and U14 to CI with an open-source accessibility checker. Its licence must be checked first.
3. Prepare a co-design protocol, to be registered in advance like P-001, for sessions with older and disabled participants.
