# Personal Accessibility Initiative (PAI)

## Digital agency, accessible offline AI and communication resilience

Research preview, version 0.2 | 17 December 2026

### Research rationale

The Personal Accessibility Initiative (PAI) is an independent research and development initiative concerned with the conditions under which individuals can retain digital agency, particularly when access to conventional digital services is limited, disrupted or unavailable. The research brings together human-centred computing, accessible artificial intelligence, data sovereignty and communication resilience.

The central research question is whether locally executed, accessible AI and alternative communication mechanisms can strengthen individual autonomy without introducing new dependencies on centralised services. Particular attention is given to older people, people with disabilities, individuals with limited digital literacy and those otherwise at risk of digital exclusion. Accessibility is therefore a foundational design and evaluation requirement.

### Research programme

The initial research programme proposes the development of an independently usable, offline AI prototype operating on existing consumer devices. Using synthetic examples of important notices, the project will investigate whether local assistance improves comprehension, supports informed decision-making and communicates uncertainty appropriately. Evaluation will address accessibility, privacy, error rates, resource requirements and the practical limitations of local AI.

A complementary strand examines communication continuity during disruptions to internet and mobile infrastructure. This encompasses preparedness, user-controlled information sharing, the interpretation of message authenticity and delivery status, and accessible mechanisms for requesting assistance.

The research also considers a parallel enterprise pathway. Small and medium-sized enterprises may have an interest in maintaining their own communication capabilities while voluntarily contributing authorised relay capacity to their local communities. The study will examine whether limited interoperability between otherwise independent citizen and enterprise domains can improve communication resilience while preserving consent, access controls and data separation. The benefits and limitations of such arrangements remain empirical questions.

### Preliminary demonstrator and evaluation

The present demonstrator is a deterministic Python model using synthetic scenarios. It examines selected aspects of message acceptance, relay authorisation and the distinction between route availability and a stipulated endpoint receipt.

All 15 specified assertions passed in two separate runs within the same execution environment. These results establish consistency with the defined test conditions; they do not establish the performance, security or accessibility of a functioning communication system.

Subsequent research would extend this preliminary work through participatory design, implementation of local AI, controlled device and communication experiments, and evaluation of user comprehension and autonomy. Physical trials and independent review would be undertaken subject to feasibility, consent and appropriate safeguards. The initial experiments use no personal data or genuine emergency messages.

The research is intended to complement established emergency communication infrastructure. It does not purport to replace official warning systems or emergency services.

### Research independence and dissemination

PAI seeks to make the non-confidential results of the proposed research independently reproducible and usable without reliance on a proprietary PAI service. Anticipated outputs include documented experimental methods, reference implementations and transparent reporting of both positive and negative findings.

This repository contains the public research outline and the standalone synthetic demonstrator. Pre-existing intellectual property and confidential research remain outside its scope. An open-source licence has not yet been assigned to this preview; any future fellowship outputs would be released under appropriately agreed open licences following rights and safety review.

## Research documentation

- [People-centred seven-layer research model](docs/LAYER_MODEL.md)
- [Research questions, evaluation criteria and proposed twelve-month programme](docs/RESEARCH_PLAN.md)
- [Synthetic demonstrator and reproduction instructions](demo/README.md)
- [Experimental results and reproducibility record](evidence/candidate-v0.2-run.md)
- [Detailed synthetic test register](evidence/candidate-v0.2-register.csv)

## Status and provenance

This is an early-stage research preview, not a funded fellowship, a grant award, an operational product or an independently validated emergency communication system. Future development is contingent on research resources, participant consent, technical feasibility and review.

AI-assisted development and editorial tools have been used under the initiative's direction. The reported tests are internal and have not undergone independent peer review.
