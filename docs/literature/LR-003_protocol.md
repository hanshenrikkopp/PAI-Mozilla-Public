# LR-003: Existing solutions to learn from or reuse, protocol

- **Status:** registered 19 December 2026, before the searches.
- **Type:** a structured scoping review of technologies and of solutions from neighbouring fields. No measurements are made.
- **Requested by:** the project lead. He asked for a broad search, across research areas, for solutions that PAI can learn from or reuse. The search starts from his source register (sections 5 and 9).

## 1. Questions
1. **Technologies.** The technologies are the 19 named in section 9 of the register, which are listed in section 2. For each one:
   - What can it do?
   - Under which licence?
   - How mature is it?
   - Can an older or vulnerable person use it without help?
   - What can PAI reuse instead of building, and where does it agree with or contradict PAI's own choices?
2. **Neighbouring fields.** Which solutions to the same problems exist in these fields?
   - emergency and disaster communication;
   - humanitarian technology, including the Red Cross and Red Crescent movement and the UN;
   - civil and military emergency communication;
   - human–computer interaction and accessibility;
   - cognition and behaviour in crises;
   - development research on communication without infrastructure.

   For each solution: what problem does it solve, how, what worked, what failed, and what can PAI take over?
3. **Research APIs.** Which of the research APIs in section 5 of the register can be used from this environment, and which need a key or are blocked?

## 2. Sources
- **Technologies:** the official documentation, specification or source repository of each technology. Licences are read in the project's own licence file.
- **Neighbouring fields:**
  - peer-reviewed studies found through Crossref, OpenAlex, arXiv and Europe PMC;
  - reports from IFRC, ICRC, UN OCHA and the Emergency Telecommunications Cluster.

  Each claim is checked in the original document.
- **Research APIs:** each API is called with one harmless test query. No key is requested, and no account is created.

## 3. Rules
- A finding is reported only with its source. Project and manufacturer claims are marked as such.
- Failures and shutdowns are reported as carefully as successes.
- When a source contradicts a PAI choice, the contradiction is stated in the review.
- Every paper the review relies on is read in full where a lawful copy exists. Any paper not read in full is marked "(not read in full)".

## 4. Output
- `docs/literature/LR-003_solutions.md`, containing:
  - a technology table;
  - a table of solutions from neighbouring fields;
  - what PAI should reuse, adapt or avoid;
  - the next steps.
- `docs/literature/SOURCE_STATUS.md`, which lists each register link used, the date it was checked, and whether it was verified.

## 5. Known limitations
- The searches are run by the same party that designs PAI.
- Some publishers and APIs are blocked from this environment. That is recorded, not worked around.
