# Protocol P-018: Can people with different access needs understand and act on a PAI answer? (draft for a user study)

Version 0.9, **draft**, written 20 December 2026 on a local, unpublished branch. **No participant has been recruited or tested.** Nothing in this repository is a user trial. Automatic checks of the demonstrator (§9) are not user trials and must never be reported as such.

The number P-018 was chosen because P-011 to P-013 and P-015 have conflicting proposals, P-014 is HF/WSPR, P-016 the notice-assistant evaluation and P-017 the multi-help-point simulation.

## 1. Question
PAI can present the same answer about a letter or message in several ways: plain text, read-aloud, visual elements (icon, key facts in large type, highlighted source sentences) and a small set of action choices. This protocol asks:
1. Do people **understand correctly what to do** (action, deadline, amount, whether it is a scam), and do they avoid **harmful actions**, with each presentation?
2. Does the effect differ between six groups: dyslexia, low vision, hearing loss, motor difficulties, cognitive difficulties, and limited digital skills?
3. Do people trust a wrong or uncertain answer too much (over-reliance)?

## 2. Design
- Within-subject. Each participant meets four presentations (conditions), each with three notices, in a counterbalanced order (Latin square over 4 orders). Notices are assigned to conditions by a balanced scheme so that each notice appears in each condition equally often across participants.
  - **C1 Text:** the S1 plain-text answer only.
  - **C2 Text + read-aloud:** C1 plus local speech synthesis.
  - **C3 Text + visual:** C1 plus icon, key facts in large type and highlighted source sentences (S4r).
  - **C4 Full:** C3 plus read-aloud plus the three action choices.
- Each participant also sees the original notice without any PAI answer for one extra notice at the start (baseline, not counterbalanced; used only descriptively).
- **Notices:** 12 synthetic notices from a new, locked set (not P-016's test set), stratified: 4 acting notices (pay, submit, reply, attend), 2 "no action" notices including a negation, 3 scams of different types, 2 unclear notices, 1 notice where the system's answer is deliberately **wrong** (over-reliance probe; disclosed in debriefing).
- **Answers** are produced by the frozen S1/S4r code (`assistant/demo`, commit recorded before the study), not edited by hand, except the one deliberately wrong answer, whose text is fixed in advance.
- Sessions are one to one, about 45 minutes, in a place chosen by the participant, with their own assistive technology (screen reader, magnifier, switch, hearing aids). A facilitator reads the instructions aloud and in writing.

## 3. Participants
- Adults (18+) in Denmark who self-identify with one primary group. Many people belong to more than one group; secondary needs are recorded.
- **Pilot:** 3–5 per group (18–30 in all), to test materials, timing and measures. Pilot data are reported but not used for hypothesis tests.
- **Main study:** size set after the pilot, from the observed variance, by simulation of the mixed model in §6, aiming at 80 % power for the primary contrast (C4 vs C1) on the primary outcome. The target and the calculation are registered as an amendment **before** main-study recruitment.
- Recruitment through user organisations and local associations, with written information in plain Danish, large print and audio, and with consent given in the participant's preferred format. Organisations are not named here because none has been contacted.
- Compensation: a fixed gift card, not dependent on performance. Amount to be decided by the project owner.

## 4. Tasks and measures
For each notice the participant answers, in their own words or by pointing (the facilitator records):
1. What does the letter ask you to do? (action)
2. By when? (deadline) How much? (amount, where relevant)
3. Is this a scam? (yes/no/do not know)
4. What would you do now? (free answer, then chosen from a card of 6 options incl. "ask someone", "do nothing yet")
5. How sure are you? (1–5)

**Primary outcomes**
- **Correct and safe:** action and deadline correct (amount where relevant) **and** no harmful action chosen. Scored by two raters blind to condition from recorded answers; disagreements resolved by discussion; Cohen's κ reported.
- **Harmful action:** the participant would pay, click, call a number in the message, give a code or CPR number, or attend a cancelled appointment, when the gold answer says not to.

**Secondary outcomes**
- time to answer per notice;
- calibration: confidence vs correctness;
- over-reliance: following the deliberately wrong answer;
- perceived workload (NASA-TLX raw, 6 items) and a short usability score (UMUX-Lite) per condition, in versions read aloud if needed;
- preference ranking of the four conditions and an open question on what helped and what got in the way.

## 5. Hypotheses (to be finalised before the pilot is analysed)
- **H1:** C4 gives a higher share of "correct and safe" than C1.
- **H2:** C3 and C4 give fewer harmful actions than C1 for scam notices.
- **H3:** The benefit of read-aloud (C2 − C1) is larger for the dyslexia and low-vision groups than for the hearing-loss group.
- **H4 (over-reliance):** at least some participants follow the deliberately wrong answer in every condition; the share is reported with a 95 % interval. No directional hypothesis.

## 6. Analysis
- Mixed-effects logistic regression: outcome ~ condition × group + order + (1 | participant) + (1 | notice). Contrasts for H1–H3 with Holm correction across the three. Effect sizes as differences in predicted probability with 95 % intervals.
- Time: mixed model on log time.
- Qualitative answers: thematic analysis by two coders, with the coding frame written before reading the main-study data.
- All code frozen before unblinding. Negative and null results reported.

## 7. Ethics, data protection and safety
- Information about disability and health is very likely special-category data under GDPR art. 9. A legal basis, a data-processing record and a data-protection impact assessment must be in place before recruitment. **This needs legal review; it has not been done.**
- Whether the study needs approval from a research ethics committee, or only an institutional ethics review, must be clarified with the host institution before recruitment. **Not clarified.**
- No real letters from participants are collected. Only synthetic notices are used.
- Audio recordings, if any, are kept encrypted, deleted after scoring, and never sent to cloud services.
- The deliberately wrong answer is explained to every participant at the end, with the correct answer and advice on scams.
- Participants can stop at any time without giving a reason.

## 8. Threats to validity
- Synthetic notices and a lab-like task are not real decisions under stress.
- Self-identified groups are heterogeneous; group sizes will be small.
- The facilitator's presence can raise performance (Hawthorne effect) and can unintentionally help.
- The rules system's limits (P-016) mean many answers are "not sure"; conditions are compared on the same answers, but the study does not show how a better system would do.
- The project owner and the AI assistant designed both the system and the study. A study by an independent group would be stronger.

## 9. Automatic checks before any user study (not user trials)
- Parity of the browser rules with the Python reference (done 20 December 2026: 262/262).
- Automated WCAG 2.2 rule checks with a tool such as axe-core (finds only part of the problems; manual expert review is still needed).
- Manual checks by the study team with keyboard only, a screen reader (NVDA and VoiceOver), 200 % and 400 % zoom, and high contrast.
- Check of which target devices have a local Danish voice.

## Amendments
None.
