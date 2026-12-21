# Protocol register

The single list of protocol numbers. A number is assigned only when the protocol file is committed. Proposals that have no file yet carry a working name, not a number. Created 19 December 2026; existing protocols keep their numbers and text.

"Registered" here means: committed to this repository before the code and the run, by the same party and usually in the same AI-assisted session. It is not independent pre-registration (see each protocol's correction notes).

## Registered protocols

| ID | Question (short) | Protocol commit | Code frozen | Evidence | Type | Result in one line |
|---|---|---|---|---|---|---|
| [P-001](P-001_local_llm_evaluation.md) | Small local LLM against rules for explaining notices | in PR #14 (sets locked at `1f3d42c`) | – | [evidence/llm](../../evidence/llm/) | local model run on synthetic notices | negative: confidently wrong 6 vs 0 and 2 vs 0 |
| [P-002](P-002_simulated_radio_channel.md) | Sending strategies on a simulated LoRa channel | `ede6042` (+ amendment 1) | `1017055` | [evidence/sim/P-002](../../evidence/sim/P-002/2026-12-19_run1/README.md) | simulation | receipts and the help point's duty cycle are the bottleneck |
| [P-003](P-003_trust_in_authority_messages.md) | Authority messages checked against stored certificates | `d2eabb9` (+ amendment 1) | `4ad350c` | [evidence/trust/P-003](../../evidence/trust/P-003/2026-12-19_run1/README.md) | synthetic | 0 of 300 false messages verified |
| [P-004](P-004_enterprise_relays.md) | Businesses as relay stations | `6dffd78` | `b858a6c` | [evidence/sim/P-004](../../evidence/sim/P-004/2026-12-19_run1/README.md) | simulation | negative under the registered bar |
| [P-005](P-005_selective_relays_separate_layers.md) | Selective relays, separate business channel | `240e248` | `2895222` | [evidence/sim/P-005](../../evidence/sim/P-005/2026-12-19_run1/README.md) | simulation | meets the design goal at SF7 only |
| P-006 | 434 MHz channels and MeshCore-style roles | – | – | – | – | **reserved, no file**. The branch `claude/p006-qr-capsule` holds the P-007 registration and is misnamed |
| [P-007](P-007_capsule_as_qr.md) | Signed capsule as a QR code | `b77a489` | `ecc8205` | [evidence/sim/P-007](../../evidence/sim/P-007/2026-12-19_run1/README.md) | simulation, synthetic images | no setting met the robustness rule; 0 false verifications |
| [P-008](P-008_capsule_over_sound.md) | Signed capsule as sound through broadcast audio coding | `8fa6d70` (+ amendment 1) | `8f3bbbf` | [evidence/sim/P-008](../../evidence/sim/P-008/2026-12-19_run1/README.md) | simulation | one-frame messages pass MP2 and AAC; two-frame bundle fragile |
| [P-009](P-009_adaptive_spreading_factor.md) | Adaptive spreading factor per household | `a4e84f5` | `720749a` | [evidence/sim/P-009](../../evidence/sim/P-009/2026-12-19_run1/README.md) | simulation | verdict "no": matched in 11 of 12 cells, not all |
| [P-010](P-010_collective_receipts_and_scale.md) | Collective receipts, 100 to 1,000 households | `9ee8543` | `911eea7` | [evidence/sim/P-010](../../evidence/sim/P-010/2026-12-19_run1/README.md) | simulation | helped in 16 of 24 comparisons; nothing holds at 1,000 |
| P-011 – P-013 | – | – | – | – | – | **not assigned.** No protocol has these numbers |
| P-014 | Short HF paths in Denmark from existing WSPR data | `0075e7f` | `6cd9ba4` | in PR #35 | analysis of existing observations | **held back** in PR #35 until its method and data rights are settled |
| P-015 | – | – | – | – | – | **not assigned.** Earlier notes proposed it with conflicting meanings; no protocol has this number |
| [P-016](P-016_notice_assistant_eval_v2.md) | Notice assistant v2: separate harm measures, locked test set, four approaches | `abbe47c` (sets `c540878`) | `418c531` | [evidence/eval2](../../evidence/eval2/README.md) | rule systems on synthetic notices; model systems pending | S1 rules: 0 misleading instructions (S0: 18) on 160 locked notices, but only 36 of 80 held-out phrasings fully correct; 4 gold labels found wrong after the run (locked set v2 not changed); on the corrected set v2.1, 116 instead of 112 fully correct (S1, S4r) |
| [P-017](P-017_multiple_help_points_equity.md) | Several help points per 1,000 households and the worst-placed households | `4e2ad66` (+ amendment 1 `0aaec55`) | `648891f` | [evidence/sim/P-017](../../evidence/sim/P-017/2026-12-20_run1/README.md) | simulation | 4 help points: 99.8 % delivery, 98.9 % receipts in the dense area, assuming separate channels; H2b not supported |
| [P-018](P-018_accessibility_multimodal.md) | Understanding and acting on a PAI answer with different access needs | `56cc66f` | – | – | **draft for a user study, not run** | no participants; needs ethics review, consent procedure and data protection before any use |
| [P-019](P-019_notice_assistant_robustness.md) | Notice assistant robustness, manipulation and harm taxonomy (v3 sets) | `e5ea145` (sets `28561e2`) | `2e58355` | [evidence/eval3](../../evidence/eval3/README.md) | rule systems on synthetic notices; model systems pending | S1b: 252 of 336 fully correct, 0 harmful, but 50 % on held-out families, more false scam alarms (51 vs 34), and no gain over S1 on the P-016 set |
| [P-020](P-020_shared_channel_failures_duration.md) | Help points on a shared channel, failed and false help points, uneven demand, 24 h to 7 days | `3d118cf` (+ amendment 1 in `719f9b3`) | `719f9b3` | [evidence/sim/P-020](../../evidence/sim/P-020/2026-12-20_run1/README.md) | simulation | P-017's dense-area result survives one shared channel and 50 % failed help points; in the sparse area 4 help points give 78–84 % delivery |
| P-021 | HF band comparison with single-band stations | – | – | – | – | **draft only, not registered, not in this branch.** It builds on P-014 and stays with PR #35 until P-014's method and data rights are settled |

Literature reviews have their own series: [LR-001](../literature/LR-001_protocol.md), [LR-002](../literature/LR-002_protocol.md), [LR-003](../literature/LR-003_protocol.md).

## Proposals without a number

Earlier notes used numbers P-009 to P-015 for different proposals. Those numbers are not valid. The proposals are listed here by working name; each gets the next free number when its file is committed.

| Working name | Idea | From |
|---|---|---|
| Suppression k ≥ 2 | Trickle-style counting: a relay stays silent only after hearing at least two receipts (RFC 6206; Ni et al. 1999) | LR-001 |
| Cross-SF collective receipts | One receipt that serves several spreading factors, more receivers (businesses), spread send times | P-010 |
| Orthogonality and multi-gateway | Relax the full SF orthogonality of P-009/P-010; more help points | Van den Abeele et al. 2017 |
| Scale and terrain | 1,000–5,000 nodes; Danish terrain and buildings (ITU-R P.1812 or ITM) | P-002 to P-005 |
| TESLA-style trust | Hash chain with delayed key disclosure and a rare post-quantum root signature | LR-001 |
| Revocation and hybrid PQ anchor | How fast a revocation spreads; post-quantum signatures only on anchors and certificates | identity notes |
| Local AI v2 | Rules plus a local model that rewrites with checks, on a notice set written by someone else | P-001 |
| Bench tests | QR and sound with real phones, a microphone and an HE-AAC chain; U17 page on real phones | P-007, P-008, U17 |
| HF follow-up | Stations that stay on one band for the whole hour | P-014 |
| Speech | Offline Danish speech-to-text and text-to-speech | UI requirement U5 |

## Integration note, 20 December 2026

P-016 to P-020 were written on local branches and integrated locally for review on `integration/approval-2026-12-20`; nothing has been pushed. Protocol texts that name those branches describe where the work was done, and are not edited.

*Update 20 December 2026 (evening):* this work was published on `main` through [PR #36](https://github.com/hanshenrikkopp/PAI-Mozilla-Public/pull/36) (`902dd82`). "Nothing has been pushed" above and in the protocol and evidence texts describes the state when they were written.

**Commit times (UTC; Danish time is UTC+1).** Protocol → sets or code → run: P-016 22:49 → 22:50 (sets) → 22:55 (code) → 22:56 on 19 December; P-017 23:04 → 23:05 → 23:11 on 19 December; P-019 08:39 → 08:42 (sets) → 08:45 (code) → 08:46 on 20 December; P-020 08:52 → 08:56 → 09:07 on 20 December. As for P-007 to P-010, the order is shown but this is not independent pre-registration: protocol, code, data and analysis were written by the same AI-assisted party within minutes.

**Dates in names.** P-016's protocol says "19–20 December" and its evidence folders say `2026-12-20`, but every P-016 commit is from 19 December (UTC and Danish time). P-017 and P-018 were committed on 19 December UTC, which is 20 December in Danish time, so their "20 December" is correct in Danish time only. Folder names are not changed.

**P-017 and P-020 commit hashes.** They were first committed on top of the P-014 work (PR #35). To keep PR #35 separate, they were cherry-picked unchanged (`git cherry-pick -x`) onto this branch; every file is byte-identical to the original. The protocol texts and evidence READMEs name the original commits. Mapping:

| Step | Original commit (in the local bundle, on top of PR #35) | Commit on this branch |
|---|---|---|
| P-017 protocol v1.0 | `bf7f997` | `4e2ad66` |
| P-017 amendment 1 | `5edaf66` | `0aaec55` |
| P-017 code freeze | `bbbcbff` | `648891f` |
| P-017 run 1 | `c932384` | `d19cec8` |
| P-020 protocol v1.0 | `e088c4e` | `3d118cf` |
| P-020 code freeze, amendment 1 | `63afb05` | `719f9b3` |
| P-020 run 1 and identity PoC | `f9cbec9` | `dd1a646` |

Author dates are kept by the cherry-pick; only the committer dates are new. Re-running P-017 and P-020 from this branch gives the published results (see the research log).

**How to check that protocols came before code (added 21 December 2026).** For P-001 to P-005, the protocol, code freeze and run commits are in this repository's public history; for P-014 they are in pull request #35. For P-007 to P-010 they are in the closed pull requests #29, #30, #33 and #34. P-016 to P-020 were developed on a private branch whose synthetic test letters contained realistic-looking account and phone numbers. They were published as one sanitized commit (PR #36) with those numbers replaced by zeros (v3 → v3.1); this sanitization left every P-019 score identical. Separately, P-016's test set was corrected from v2 to v2.1 (four gold labels: T012, T024, T060, T072). That correction is not part of the sanitization and changes the fully correct count of S1 and S4r from 112 to 116 of 160, with no change in misleading instructions; the registered result on the locked set v2 stays 112. The original commit order, with UTC times, is kept in a private traceability register and can be shown to a reviewer under confidentiality. Git commit order is an internal record, not an independent timestamp. Future confirmatory studies will be timestamped separately, for example on OSF, before a locked test set is opened.

**Proposals taken up since 19 December.** "Local AI v2" became P-016 and P-019 (model-based systems still pending). "More help points" (from P-010) became P-017 and P-020. "Revocation and hybrid PQ anchor" has an exploratory proof of concept without a protocol ([evidence/trust/2026-12-20_offline_id_poc](../../evidence/trust/2026-12-20_offline_id_poc/README.md)). "HF follow-up" is the P-021 draft, held with PR #35. The others are unchanged.
