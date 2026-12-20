# Offline research demonstrator: "Hvad betyder mit brev?"

A single HTML file, `pai_brevhjaelper_demo.html`, that runs the P-016 rules (S1) and grounded answer (S4r) in the browser. Open it by double-clicking. It needs no server, no internet and no installation.

**This is a research demonstrator. It has not been tried with users.** Its example notices are synthetic (P-016 development set, D001–D011). It must not be used for real decisions. No claim about usability or accessibility for any user group follows from it. Testing it with people needs the protocol in `docs/protocols/P-018_accessibility_multimodal.md`, ethics review and consent.

## What it shows
- The same answer in four forms: a short headline, an icon, key facts (deadline, amount) in large type, and the exact sentences from the notice that support each statement (highlighted in the notice).
- Three simple action choices: read the answer aloud, show where it says so in the notice, and "I am in doubt, what do I do?".
- Display controls: larger and smaller text, high contrast, extra letter, word and line spacing.
- Read-aloud uses the browser's speech synthesis **only with a Danish voice that the system marks as local** (`localService`). If none is installed, the button is disabled and the page says why. Network voices are never used, so the text does not leave the computer. Whether a given Windows, macOS, iOS or Android device has a local Danish voice has not been checked.
- A Content-Security-Policy blocks all network requests from the page.

## Reproduce and test
```
python3 assistant/demo/dump_expected.py      # Python outputs for 262 notices (P-016 dev+test, P-001)
node assistant/demo/test_parity.js           # JS port must match field by field
python3 assistant/demo/build_demo.py         # builds pai_brevhjaelper_demo.html from template.html + pai_rules.js
```
Parity on 20 December 2026: 262 notices × 2 systems, 0 field differences (Node 22). A headless Chrome run checked that five examples give the expected headline, facts and quotes, and that the read-aloud button is disabled when no local Danish voice exists. An automated axe-core 4.14.1 check (WCAG 2.0/2.1/2.2 A and AA rules plus best practice; `axe_check.js`, run with puppeteer-core and Chrome) first found one serious problem (the A−/A+ buttons had an accessible name that did not contain their visible text). After the fix: 0 violations in three states (start, answer shown, answer shown with high contrast, extra spacing and larger text), and no network request from the page. Automated rules find only part of the accessibility problems. No screen reader, keyboard-only, zoom or mobile test by a person has been done.

## Known gaps
- The rules generalise poorly (P-016: 44 of 145 answerable test notices got "Jeg er ikke sikker"). The demonstrator inherits that.
- Icons are not validated with users. The 🔊 symbol relies on the system font.
- Not checked against WCAG 2.2 by an independent tester.
