# Research standards and scientific integrity

Version 1.1, 23 December 2026. The same page is kept in PAI-Mozilla-Public, PAI-Research (in Danish) and PAI-Mozilla-Fellowship.

> **Trust must be the result of critical verification — never a prerequisite for it.**
> Tillid skal være resultatet af kritisk efterprøvning – aldrig en forudsætning for den.

## 1. What this page says, and what it does not

PAI measures its research against four external sources and a set of its own rules. This page shows which ones, in which version, and how they are used.

- PAI is **not certified** under any of them and does not claim full compliance.
- PAI is **not approved, endorsed or reviewed** by NASA, the European Commission or any Danish authority, and has no affiliation with them.
- PAI is not on the Danish Agency for Higher Education and Science's list of institutions that have adopted the Danish Code of Conduct (read 23 December 2026). PAI uses the Code voluntarily.

## 2. Sources

<!-- standards-table begin -->
| ID | Version | Dato / Date | SHA-256 | Original |
|---|---|---|---|---|
| DK-2026 | 2026 | 2026-01-29 | `375073fc19308d1898deffd99c2930dcc3a40462dccd964b237ad563d33c088d` | [web](https://ufsn.dk/publikationer/2026/januar/det-danske-kodeks-for-integritet-i-forskning/) · [PDF](https://ufsn.dk/media/fpxbef14/kodeksforskningintegritet_06012026_www-1.pdf) |
| DK-2026-EN | 2026 | 2026-01-29 | `0a851970fb5e1f34b50bde6892b7fba5b43d230f9179df10d329bb6a807f56db` | [web](https://ufsn.dk/english/publications/2026/januar/danish-code-of-conduct-for-research-integrity/) · [PDF](https://ufsn.dk/media/5iejum3i/kodeksforskningintegritet_06012026_www_uk-1.pdf) |
| EU-2026 | 4 | 2026-10-16 | `0935796ec133fea77d609ad2d9bb25dfdd7e37f8ca15ca0c8dde60521f63fe0d` | [web](https://research-and-innovation.ec.europa.eu/news/all-research-and-innovation-news/era-living-guidelines-responsible-use-generative-ai-research-updated-2026-10-16_en) · [PDF](https://research-and-innovation.ec.europa.eu/document/download/2b6cf7e5-36ac-41cb-aab5-0d32050143dc_en?filename=ec_rtd_ai-guidelines.pdf) |
| NASA-STD-7009B | B | 2024-03-05 | `7b95a2065325dc3035c35ce110557d817555d3f22210ce5f6ce0bb2fb4ccd8b4` | [web](https://standards.nasa.gov/standard/nasa/nasa-std-7009) · [PDF](https://standards.nasa.gov/sites/default/files/standards/NASA/B/1/NASA-STD-7009B-Final-3-5-2024.pdf) |
| NASA-HDBK-7009B | B | 2026-02-03 | `dda7ef5ef938a021b6eca6a0bc74faf5a0cd27f609f4dcba1ecec7ca5f67af31` | [web](https://standards.nasa.gov/standard/nasa/nasa-hdbk-7009) · [PDF](https://standards.nasa.gov/system/files/tmp/NASA-HDBK-7009B_Final%2002-03-2026.pdf) |
| PAI-REGEL | 0.2 | 2026-12-23 | – | – |
<!-- standards-table end -->

`DK-2026-EN` is the English edition of `DK-2026`. `PAI-REGEL` ("PAI rule") is PAI's own framework, RIVV: Research Integrity, Verification and Validation. It is a candidate and is not published here.

The sources were opened on the publishers' own websites on 23 December 2026, and the checksums are of the files found there. A checksum shows whether a file has changed. It does not show that PAI follows it.

| ID | What it is | Does it bind PAI? | Used for |
|---|---|---|---|
| DK-2026 | The Danish Code of Conduct for Research Integrity, a code with recommendations | No. The Code says it is not legally binding. The Danish Act on Research Misconduct (no. 383 of 26 April 2017) refers to it, and mainly covers research with public funding or at public institutions | All research |
| EU-2026 | ERA Living Guidelines on the responsible use of generative AI in research, fourth version | No. The guidelines say they are non-binding. Laws take precedence | All use of AI |
| NASA-STD-7009B | NASA technical standard for models and simulations | No. It applies in NASA work where a programme or contract calls for it. PAI uses it as a voluntary yardstick | Simulations |
| NASA-HDBK-7009B | NASA handbook that explains how to apply NASA-STD-7009B | No. It is guidance and sets no requirements of its own | Help with simulations and AI in models |
| PAI-REGEL | PAI's own rules | Yes, once the project lead has approved them | Where PAI asks more of itself than the sources do |

Notes on versions:
- **DK-2026:** the agency's page says the Code was updated in 2025. Both editions were published on 29 January 2026, so PAI cites 2026.
- **NASA-HDBK-7009B:** the cover, the signature and NASA's page give 3 February 2026. The document's own history says 24 September 2025, and most pages still carry the word "DRAFT". PAI uses the approval date.
- **NASA-STD-7009B:** NASA's page also shows "Change 1" from 2016. It belongs to the earlier revision A.

## 3. Requirement, guidance or PAI rule?

A text in PAI that refers to a source must say which of these it means:

1. **Requirement in a standard:** the numbered "shall" statements in NASA-STD-7009B, written as M&S 17, for example. Revision B has 43 of them. PAI assesses each one separately in its register.
2. **Recommendation or guidance:** DK-2026, EU-2026, NASA-HDBK-7009B and the "should" statements in NASA-STD-7009B.
3. **PAI rule:** PAI's own requirement. It must never be presented as coming from an external source.

Laws, such as data protection rules, stand above all three.

## 4. How PAI works, and what is missing

| Principle | Source | Today | Missing |
|---|---|---|---|
| **Human responsibility.** People answer for the research. AI is a tool and never an author | EU-2026, recommendation 1; DK-2026, II.5 | The project lead approves publication, merging and external contact | Fixed points where a person with subject knowledge confirms choices of method |
| **Open use of AI.** Say what AI did and how it was checked | EU-2026, recommendation 2; DK-2026, II.4 | Described in [docs/AI_USE.md](docs/AI_USE.md) | A rule for which prompts, logs and model versions are kept |
| **Critical verification.** Look for errors before trusting a result, and publish negative results | DK-2026, I and II.4; M&S 15 | Automatic checks, listed in [docs/CHECKS.md](docs/CHECKS.md). Negative results and corrections are kept | The checks were largely made by the same AI-assisted project that made the results |
| **Reproducibility.** Others can repeat the work | DK-2026, II.2 and II.3 | Code, raw data and environment files are public for the public experiments | Nobody outside the project has repeated them. The language-model test needs the same model and hardware |
| **Validation.** Compare models with reality | M&S 17 and 18 | Nothing yet. The radio results come from simulations | Measurements with real radios, and tests with people |
| **Independent review.** Someone without a stake checks the work | DK-2026, II.1; PAI rule | Nothing yet. Checks by AI do not count as independent | A named reviewer with relevant skills and no conflict of interest |

## 5. Closing check

This is a PAI rule. **Every change gets a closing check, and every check is written down.** There are no exceptions. The size of the check follows what the change can affect:

| Change | Closing check | Written in |
|---|---|---|
| **Small:** spelling, layout or a link. No claim, number, method, source or conclusion is affected | One line: what was changed, and that none of the six points is affected | Commit message or pull request |
| **Ordinary:** text or code that can affect a claim, a number or the description of a method | The points that are affected are answered. The others are marked "not affected" | Pull request |
| **Major:** new or changed results, methods, data, sources or public claims, and the end of every work order | All six points are answered in full | Pull request or final report |

If in doubt, use the larger check. "Not done" is a valid answer. An empty field is not.

1. **Versions:** are the sources used still the current ones? Open the publisher's page, and compare version, date and checksum with section 2.
2. **Requirements:** which sources apply to this work, and where is the evidence?
3. **AI and people:** what did AI do, who checked it, and which decisions did a person make?
4. **Reproducibility:** are code version, data, environment, commands and deviations recorded?
5. **Claims:** does each claim match its evidence? Does the text avoid claiming certification, approval, affiliation or full compliance?
6. **Validation:** what has not been measured, tried with people or reviewed by an independent party?

## 6. Keeping this page up to date

PAI's register of standards is kept in PAI-Research, which is private. A new version of a source is entered there first, and the table in section 2 is then copied unchanged to all three repositories. Earlier versions stay in the Git history. A new version of a standard does not change earlier results.

Other sources used in PAI, such as the European Code of Conduct (ALLEA, 2023), the ACM SIGSOFT Empirical Standards, PRISMA-ScR, FAIR and WCAG 2.2, were not checked again for this version. They are registered for a later systematic check of version and relevance.
