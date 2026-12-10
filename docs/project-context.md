# QUASAR CVA6 project context

Start here when opening a Codex session or refreshing either ChatGPT conversation. Use the [chat handoff](chat-handoff.md) for a short status snapshot and [engineering progress](progress.md) for the maintained status.

## Objective and current baseline

The approved first experiment is **BOOT-001 — SHA3 v3 hardware compatibility boot using the upstream CVA6 SDK** on the Digilent Genesys II at TUMCREATE. The operator reports directly programming the recovered SHA3 v3 bitstream and subsequently powering off the board. A pristine upstream hardware baseline and customised QUASAR ML-DSA integration are separate milestones. [Programming history](hardware-audit.md#2026-12-10--boot-001b1-programming-history-and-reset) · [Engineering decision](engineering-decisions.md#2026-12-10--sha3-v3-approved-for-the-first-sdk-compatibility-run)

The pinned Genesys II RV64 SDK build succeeded. The firmware, Linux FIT and SD image were verified offline. The active FPGA's exact source revision, ISA and Boot ROM handoff are still unverified. No successful board boot has been recorded. Week 4 Lesson 3 is in progress. See the [learning record](learning-progress.md) and [engineering progress](progress.md) for their respective milestones.

## Documentation categories

| Category | Role |
| --- | --- |
| Internship technical research and implementation manual | The project owner's internship deliverable. Its supplied edition, table of contents and chapter numbering govern the internship chapter mapping. The latest edition is pending. |
| Official OpenHW CVA6 documentation | Upstream technical reference material. Cite its own revision, chapter or section when using it. Its chapter structure belongs to the OpenHW documentation. |
| Internal repository Markdown | The shared records for engineering status, evidence, decisions, learning progress and validation. These files link to source material and can support the internship manual when it is available. |

## Where to find and update facts

| Question | Project record |
| --- | --- |
| What is finished, blocked or next? | [Engineering progress](progress.md) |
| What was verified about the hardware, and what evidence is missing? | [Hardware audit](hardware-audit.md) |
| What do upstream documents and the inspected source say? | [Upstream CVA6 and SDK audit](upstream-cva6-audit.md) |
| Which SDK revision, command, outputs and checks define the software baseline? | [SDK build report](sdk-build-report.md) |
| Why did the project choose this baseline and test sequence? | [Engineering decisions](engineering-decisions.md) |
| What was learned, and which manual sections are relevant? | [Learning progress and manual mapping](learning-progress.md) |
| What happened in a board or offline validation run? | [Boot validation record](boot-validation.md) |
| What has the separate ML-DSA design implemented? | [Comparative QUASAR fork audit](rtl-audit.md) |

## Evidence labels

| Label | What it supports |
| --- | --- |
| Official reference | What a named upstream manual or specification documents. Cite the version and section. |
| Locally inspected source | What code at a specific revision configures or does. Cite the path, lines and build target. |
| Verified build artifact | What inspection of a named binary, image or build log established. Record the command and result. |
| User-confirmed | Project information reported directly by the project owner. The upstream identity of the board is in this category. |
| Physical observation | A recorded measurement, transcript or debug snapshot from identified hardware. Record the setup and observation. |
| Assumption or unresolved | A proposed setting or a gap. State the evidence needed to resolve it. |

A reference source finding applies to the active FPGA only once build provenance or hardware evidence establishes that connection.

## Synchronization protocol

1. **After a Codex task**, update [engineering progress](progress.md) with the outcome, evidence links, blockers and next action. Update the detailed record that owns any new finding.
2. **After a ChatGPT lesson**, bring the lesson outcome back to the repository and update [learning progress](learning-progress.md) with the milestone, questions and applicable reading. Add internship manual chapter references once the latest manual is supplied.
3. **When making or revising an engineering decision**, record the choice, justification and supporting evidence in [engineering decisions](engineering-decisions.md). Identify what would cause the decision to be revisited.
4. **When recording evidence**, label official references and locally inspected source separately from physical hardware observations. Put actual board results and their setup in [boot validation](boot-validation.md) and link to detailed evidence.
5. **Before resuming either ChatGPT conversation**, use the current repository records and refresh uploaded copies when those records change. Update the [chat handoff](chat-handoff.md) and its date when the shared status changes. Resolve stale summaries using the authoritative records linked from the handoff.

## Chat handoffs

- **Lessons:** Share this entry point and the learning record. Add the current lesson’s source or evidence excerpts for explanations, quizzes and presentation work. Return completed milestones, open questions and manual mappings to Codex.
- **Reports and Codex communication:** Share this entry point and engineering progress. Include the decision or evidence record relevant to the question and return any approved decisions or new observations to Codex.
- **Codex:** Investigate, implement, test and maintain repository records. Update the relevant record and engineering progress after work that changes project status. Read [AGENTS.md](../AGENTS.md) for repository working practices.

These handoffs use a current copy of the Markdown in each conversation. There is no automatic synchronization between chats.
