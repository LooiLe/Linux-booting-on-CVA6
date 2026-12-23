# QUASAR CVA6 chat handoff

**Last updated:** 2026-12-21 (Singapore)

- **Approved first experiment:** **BOOT-001 — SHA3 v3 hardware compatibility boot using the upstream CVA6 SDK**. The pristine upstream hardware baseline and QUASAR ML-DSA integration remain separate milestones. [Engineering decision](engineering-decisions.md#2026-12-10--sha3-v3-approved-for-the-first-sdk-compatibility-run)
- **Baseline:** The pinned Genesys II RV64 SDK built generic OpenSBI with U-Boot as `FW_PAYLOAD`, Linux, and an SD image. The approved deployment package passed 40 checksums and all 41 file checks. [SDK build report](sdk-build-report.md) · [Git transfer record](boot-001a-git-transfer.md#2026-12-10--boot-001a2-work-computer-verification)
- **Latest engineering milestone:** DEMO-002E offline recorded scheduler replay passed against 493 physical switches and 492 complete intervals, with zero recorded loss. DEMO-002D remains the physical boot, application and rollback evidence. [Integration](demo-002e-validation.md) · [Physical validation](demo-002d-validation.md)
- **Evidence limits:** The physical card GPT differs from the generated source. DEMO-002C verified a full card backup and post-copy FIT, GPT and firmware readback. DEMO-002D verified processor-reset rollback. Cold-boot repeatability remains a separate check. Raw logs remain on the work computer. [Deployment evidence](demo-002c-deployment.md) · [Rollback](demo-002d-validation.md#stage-e--original-fit-rollback)
- **Lesson status:** Weeks 1–3 and Week 4 Lessons 1–2 are complete. Week 4 Lesson 3, OpenSBI implementation, is in progress. Use the approved LaTeX source for chapter mapping. [Learning progress](learning-progress.md) · [Manual](../manual/README.md)
- **Host comparison:** DEMO-001B supplies the WSL measurements and ELF checks. The physical CVA6 measurements are recorded separately. [Host validation](demo-001b-host-validation.md)
- **Documentation checkpoint:** DOC-002 is published at `497bf9b566a8a2280c855a4814d79c18197be441`. The refined DEMO-001V.1R stage dashboard and its manual addendum await visual review and transfer approval. [Manual QA record](doc-002-manual-qa.md) · [Dashboard design and QA](demo-001v-design.md)
- **Next engineering action:** Verify dashboard serial ownership, live progress and readability on the work-computer presentation display under a separate authorized session. Keep the PuTTY procedure and DEMO-001C fallback. [Physical terminal validation](demo-001p2-validation.md)

- **Current DEMO-002 checkpoint:** Stages A–E passed. The board is back at the original Linux 7.1.10 root prompt, with the alternate FIT still on the prepared card. The accepted trace and interval CSV are available in the published portable bundle. The preview and original UART capture remain on the work computer. [Physical validation](demo-002d-validation.md)
- **Next experiment:** Rehearse recorded playback on the actual presentation display after separate authorization. Keep the physical scheduler source label and the UART fallback visible in their respective views. DEMO-002E manual compilation and affected-page visual QA passed on the personal computer. Work-computer R2 stopped after a target illegal instruction during transfer preflight. The board returned to the original Linux shell. Offline analysis mapped the PC to a supported compressed instruction in the approved libc. Approved read-only inspection confirmed the ISA advertisement and preserved the original kernel diagnostic. The separately approved reset and exact loader check passed. The authorized retry validated default playback and display pause. A wrapped shell echo caused a false error in the stepped dashboard test, despite target exit zero. The corrected physical retest passed default, stepped, manual Advance and recorded-view handoff. Actual projector readability remains deferred. [Parser fix](demo-002e-r2-parser-fix.md) [Diagnosis](demo-002e-r2-diagnosis.md) [R2 validation](demo-002e-r2-validation.md) [Integration and manual QA](demo-002e-validation.md)

- **Portable replay:** The published seven-file bundle passed DEMO-002E-R3 checksum and import checks on the personal computer. Chrome F11 passed. Actual presentation-display and audience-distance readability checks are deferred. [Portable package](../evidence/demo-002d/scheduler/README.md) · [Validation](demo-002e-validation.md#demo-002e-r3--personal-computer-portable-replay)

Start with [shared project context](project-context.md). For rationale and comparisons, see [engineering decisions](engineering-decisions.md), the [upstream reference audit](upstream-cva6-audit.md), and the [QUASAR fork audit](rtl-audit.md).

## 2026-12-11 — Technical manual migration approved

Use [manual/](../manual/README.md) for the approved manual and `docs/` for engineering evidence. The migration is in the personal checkout based on `0d57572022800f2c83488c44d25d7b0520c351fb`. It covers Chapters 1–14 and Appendices A–E. The local A4 PDF passed compilation, link and visual checks. Living Project Progress synchronization is tracked separately. [Migration verification](../manual/migration-review.md)

For later manual handoffs, record the reviewed commit and local paths, changed sections, PDF path, compilation results, visual checks and synchronization status.

## DEMO-002F IPC inspector

Host-side IPC inspection and presentation readability changes are documented in [the DEMO-002F record](demo-002f-ipc-inspector.md). Validation uses mocked serial input and recorded scheduler evidence. The accepted R2 physical result remains in effect. The new inspector awaits a separately authorized physical rehearsal.
