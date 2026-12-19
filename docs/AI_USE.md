# Use of AI tools

PAI is led by one person, who sets the research direction, makes the decisions and is responsible for the content. AI tools are used as assistants, in line with the expectation in the European Code of Conduct for Research Integrity (ALLEA, revised edition 2023) that their use is disclosed.

## How AI tools were used
- **Writing and editing:** drafting and translating text, structuring documents.
- **Code:** the demonstrator, simulator, notice assistant, evaluation scripts and tests were written with AI coding assistants (including OpenAI Codex and Anthropic Claude) under the project lead's direction.
- **Test material:** the synthetic notices in `assistant/notices/` were written with an AI assistant.
- **Review:** AI assistants were used to re-run tests, check hashes and review the repository against the letter of intent.
- **Running evaluations:** the P-001 model runs were started by an AI coding assistant (Claude Code) on the project lead's computer, after the project lead had approved each installation. The assistant did not change the code, prompt or test sets, and all output is published unedited.

## What this means for the evidence
- Tests written with the same tools that wrote the code are not independent verification. This is why every result in this repository is labelled internal.
- AI tools can make mistakes. Numbers in the documentation are produced by scripts in the repository so they can be re-checked, not copied by hand.
- AI tools were not given personal data for this repository.
