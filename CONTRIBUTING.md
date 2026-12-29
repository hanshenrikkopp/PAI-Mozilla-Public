# Contributing to PAI

Thank you for your interest. PAI is an early research preview, so the most useful contributions right now are:

- **Questions and critique** of the research questions, methods and assumptions (open an issue).
- **Accessibility feedback**, especially from people who use assistive technology or find digital services hard to use.
- **Pointers to related work** we have missed (see [docs/RELATED_WORK.md](docs/RELATED_WORK.md)).
- **Independent reproduction** of the tests on your own machine, including reports where something fails.
- **Small code improvements** to the demonstrator, with tests.

## Ground rules

- Use synthetic data only. Never submit real personal data, real messages, credentials or real emergency information.
- Do not overstate results. Passing tests show that a model behaves as specified, nothing more.
- Report negative and blocked results; they are part of the research record.
- Every change ends with a written closing check, sized to what the change can affect. For a small fix, one line is enough. See [RESEARCH_STANDARDS.md](RESEARCH_STANDARDS.md#5-closing-check).
- Be kind and constructive. See the [Code of Conduct](CODE_OF_CONDUCT.md).

## Making a change

1. Open an issue first for anything larger than a typo, so we can agree on the approach.
2. Fork the repository and create a branch.
3. Run the tests from the repository root: `python -m unittest discover -s demo -v`.
4. Open a pull request that explains what changed and why.

## Licensing of contributions

By submitting a contribution you agree that code is licensed under [Apache-2.0](LICENSE) and documentation under [CC BY 4.0](LICENSE-docs), the same terms as the rest of this repository.
