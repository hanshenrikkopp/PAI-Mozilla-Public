# PAI Connect: user-interface requirements (draft)

- **Status:** draft v0.1, 19 December 2026. No user has tested any of this.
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

## 3. What this does not claim

- No requirement here has been tested with users. The images do not show a real test.
- The target of six choices, the four start choices and the notice shape are design hypotheses. They come from the images and from guidance, not from measurements.
- Co-design with older people, disabled people and their organisations (for example Ældre Sagen and Danske Handicaporganisationer, both named in the register) is planned in [RESEARCH_PLAN.md](../RESEARCH_PLAN.md) (R5). It needs consent procedures and, where required, ethics approval first.

## 4. Next steps

1. Draw low-fidelity screens for U1, U6, U7, U8 and U10 as static HTML in the repository. This uses no user data and no purchases.
2. Add automated checks for U2 and U14 to CI with an open-source accessibility checker. Its licence must be checked first.
3. Prepare a co-design protocol, to be registered in advance like P-001, for sessions with older and disabled participants.
