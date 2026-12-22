# QUASAR CVA6 project context

Start here when opening a Codex session or refreshing either ChatGPT conversation. Use the [chat handoff](chat-handoff.md) for a short snapshot and the live sources below for current checkpoints and evidence.

## Objective and current baseline

The approved first experiment is **BOOT-001 — SHA3 v3 hardware compatibility boot using the upstream CVA6 SDK** on the Digilent Genesys II at TUMCREATE. The operator reports directly programming the recovered SHA3 v3 bitstream and subsequently powering off the board. A pristine upstream hardware baseline and customised QUASAR ML-DSA integration are separate milestones. [Programming history](hardware-audit.md#2026-12-10--boot-001b1-programming-history-and-reset) · [Engineering decision](engineering-decisions.md#2026-12-10--sha3-v3-approved-for-the-first-sdk-compatibility-run)

The pinned Genesys II RV64 SDK and deployment image passed offline verification. BOOT-001B.2 reached a Buildroot root shell on Linux 7.1.10 on 2026-12-11. The operator confirmed one CPU RESET repeat and APP-001B ran a native Linux application. Further reset and cold-boot testing are deferred. Full image-length SD readback remains open. Week 4 Lesson 3 is in progress based on the last recorded learning status. [Boot validation](boot-validation.md#2026-12-11--boot-001b2-first-linux-to-shell) · [Application validation](app-001b-validation.md)

DEMO-001C passed the original controlled experiment, and DEMO-001P.2 passed the separate instrumented presentation on SHA3 v3 CVA6. The live PuTTY display check remains open. Secure Linux boot follows the presentation. The trust model and signature algorithm await supervisor clarification. Cryptographic benchmarking and accelerator integration are deferred. [Original target validation](demo-001c-validation.md) · [Presentation validation](demo-001p2-validation.md) · [Engineering decisions](engineering-decisions.md)

DEMO-002D verified original-FIT rollback after a tracing-kernel experiment. DEMO-002E passed offline dashboard import of the physical scheduler evidence. DEMO-002E-R2 passed the corrected physical live dashboard retest and the recorded handoff. The recorded trace and live UART use independent clocks. Actual projector readability remains deferred. [R2 validation](demo-002e-r2-validation.md) [Physical validation](demo-002d-validation.md) · [Dashboard integration](demo-002e-validation.md)

## Authoritative live sources

| Source | Responsibility |
| --- | --- |
| [Living Project Progress](https://docs.google.com/document/d/1CjZ7DD1mNPoJZTq-MaRuKRwnAv2qnLeZMOq4MrcPh7Y/edit) | Shared learning, engineering and documentation checkpoints. Lessons maintains learning progress. Reports maintains engineering and documentation checkpoints and links them to repository evidence. |
| [LaTeX technical manual](../manual/README.md) | Approved internship research and implementation narrative, including chapter structure. |
| [Engineering repository](https://github.com/LooiLe/Linux-booting-on-CVA6) | Codex maintains the authoritative engineering Markdown here. Both ChatGPT conversations retrieve the current committed records directly from GitHub. |

## Documentation categories

| Category | Role |
| --- | --- |
| Internship technical research and implementation manual | The project owner's live internship deliverable. Its own table of contents governs internship chapter mapping. Use the LaTeX source in `manual/`. |
| Official OpenHW CVA6 documentation | Upstream technical reference material. Cite its own revision, chapter or section when using it. Its chapter structure belongs to the OpenHW documentation. |
| Internal repository Markdown | Authoritative engineering evidence, decisions and validation, plus historical handoffs and learning references. Use Living Project Progress for current learning and engineering checkpoints. |

## Where to find and update facts

| Question | Project record |
| --- | --- |
| What is finished, blocked or next? | [Engineering progress](progress.md) |
| What was verified about the hardware, and what evidence is missing? | [Hardware audit](hardware-audit.md) |
| What do upstream documents and the inspected source say? | [Upstream CVA6 and SDK audit](upstream-cva6-audit.md) |
| Which SDK revision, command, outputs and checks define the software baseline? | [SDK build report](sdk-build-report.md) |
| Why did the project choose this baseline and test sequence? | [Engineering decisions](engineering-decisions.md) |
| What was learned, and which manual sections are relevant? | [Live learning checkpoint](https://docs.google.com/document/d/1CjZ7DD1mNPoJZTq-MaRuKRwnAv2qnLeZMOq4MrcPh7Y/edit) · [Repository learning history and reference reading](learning-progress.md) · [LaTeX technical manual](../manual/README.md) |
| What happened in a board or offline validation run? | [Boot validation record](boot-validation.md) |
| What has the separate ML-DSA design implemented? | [Comparative QUASAR fork audit](rtl-audit.md) |

## Evidence labels

| Label | What it supports |
| --- | --- |
| Official reference | What a named upstream manual or specification documents. Cite the version and section. |
| Locally inspected source | What code at a specific revision configures or does. Cite the path, lines and build target. |
| Verified build artifact | What inspection of a named binary, image or build log established. Record the command and result. |
| User-confirmed | Project information reported directly by the project owner, such as approval of SHA3 v3 for BOOT-001. Record operator-reported programming history with its attribution. |
| Physical observation | A recorded measurement, transcript or debug snapshot from identified hardware. Record the setup and observation. |
| Assumption or unresolved | A proposed setting or a gap. State the evidence needed to resolve it. |

A reference source finding applies to the active FPGA only once build provenance or hardware evidence establishes that connection.

## Synchronization protocol

1. **After a Codex engineering task**, update [repository engineering progress](progress.md) when status changes, and update the detailed evidence record. In the handoff, identify the commit used and list uncommitted findings by path so the reports chat can distinguish local work from what GitHub shows.
2. **After a ChatGPT lesson**, the Lessons conversation updates its checkpoint in [Living Project Progress](https://docs.google.com/document/d/1CjZ7DD1mNPoJZTq-MaRuKRwnAv2qnLeZMOq4MrcPh7Y/edit) with the lesson outcome, open questions and relevant manual references. Update learning completion only when the lesson meets its own completion criteria.
3. **When making or revising an engineering decision**, record the choice, justification and supporting evidence in [engineering decisions](engineering-decisions.md). Identify what would cause the decision to be revisited.
4. **When recording evidence**, label official references and locally inspected source separately from physical hardware observations. Put actual board results and their setup in [boot validation](boot-validation.md) and link to detailed evidence.
5. **After an engineering checkpoint changes**, the Reports conversation updates its checkpoint in [Living Project Progress](https://docs.google.com/document/d/1CjZ7DD1mNPoJZTq-MaRuKRwnAv2qnLeZMOq4MrcPh7Y/edit) and cites the committed evidence. Label any Codex handoff findings that are still local.
6. **When either conversation resumes**, read Living Project Progress and retrieve the relevant current committed Markdown from GitHub. Routine manual Markdown uploads are no longer required. Use the [chat handoff](chat-handoff.md) as a snapshot and resolve stale statements against the detailed records.

7. **When engineering work affects the manual**, update the relevant sections in `manual/` and Appendix D when new experimental evidence is available. Codex builds and reviews the PDF. Reports records the documentation checkpoint in Living Project Progress and cites the published revision when available.

## Chat handoffs

- **Lessons:** Prepare technical content and documentation tasks using repository evidence and the relevant manual sections. Record lesson outcomes in the live learning checkpoint.
- **Reports and Codex communication:** Review committed engineering evidence and manual updates, maintain the live engineering and documentation checkpoints, and relay approved decisions or new observations to Codex for evidence tracking.
- **Codex:** Investigate, implement, test and maintain repository records. Report the relevant commit, local paths, changed manual sections, PDF path, compilation, visual checks and synchronization status. Read [AGENTS.md](../AGENTS.md) for repository working practices.
