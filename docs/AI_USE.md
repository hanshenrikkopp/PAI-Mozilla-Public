# Use of AI tools

PAI is led by one person, who sets the research direction, makes the decisions and is responsible for the content. AI tools are used as assistants, in line with the expectation in the European Code of Conduct for Research Integrity (ALLEA, revised edition 2023) that their use is disclosed.

## How AI tools were used
- **Writing and editing:** drafting and translating text, structuring documents.
- **Code:** the demonstrator, simulator, notice assistant, evaluation scripts, the PAI Connect code (capsule, trust checks, radio simulations, QR and sound experiments) and their tests were written with AI coding assistants (including OpenAI Codex and Anthropic Claude) under the project lead's direction.
- **Protocols and runs:** the evaluation protocols P-002 to P-008 were drafted, committed, run and reported by an AI coding assistant (Claude Code) at the project lead's request. Each protocol was committed before its code and run, but by the same assistant, sometimes minutes earlier. The commit order documents the sequence of work; it is not independent, time-stamped registration.
- **Literature reviews and policy drafts:** LR-001 to LR-003, the source status file, the concept and enterprise-layer documents and the Danish decision paper were researched and drafted by an AI assistant at the project lead's request, using the project lead's source register. No human expert has checked them. Legal points that rest on an AI legal-research tool (LexBot) are marked as such.
- **Quality checks:** the [quality report of 19 December 2026](QA_REPORT_2026-12-19.md) was carried out by an AI assistant. A further check using a separate AI system was planned. Neither constitutes independent expert review.
- **Test material:** the synthetic notices in `assistant/notices/` were written with an AI assistant.
- **Review:** AI assistants were used to re-run tests, check hashes and review the repository against the letter of intent.
- **Running evaluations:** the P-001 model runs were started by an AI coding assistant (Claude Code) on the project lead's computer, after the project lead had approved each installation. The assistant did not change the code, prompt or test sets, and all output is published unedited.

## What this means for the evidence
- Tests written with the same tools that wrote the code are not independent verification. This is why every result in this repository is labelled internal.
- The same applies to attacks and checks: in P-003, P-007 and P-008 the same assistant wrote the attacks and the verifier. A result such as "0 false verifications" shows that the logic matches its specification, not that it is secure.
- AI tools can make mistakes. Numbers in the documentation are produced by scripts in the repository so they can be re-checked, not copied by hand.
- AI tools were not given personal data for this repository.
