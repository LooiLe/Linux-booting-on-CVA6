# QUASAR CVA6 chat handoff

**Last updated:** 2026-12-14 (Singapore)

- **Approved first experiment:** **BOOT-001 — SHA3 v3 hardware compatibility boot using the upstream CVA6 SDK**. The pristine upstream hardware baseline and QUASAR ML-DSA integration remain separate milestones. [Engineering decision](engineering-decisions.md#2026-12-10--sha3-v3-approved-for-the-first-sdk-compatibility-run)
- **Baseline:** The pinned Genesys II RV64 SDK built generic OpenSBI with U-Boot as `FW_PAYLOAD`, Linux, and an SD image. The approved deployment package passed 40 checksums and all 41 file checks. [SDK build report](sdk-build-report.md) · [Git transfer record](boot-001a-git-transfer.md#2026-12-10--boot-001a2-work-computer-verification)
- **Latest engineering milestone:** DEMO-001C passed on SHA3 v3 Linux 7.1.10. Verified UART delivery, IPC, worker progress on one online CPU, timeout behavior and clean shutdown. [Target validation](demo-001c-validation.md)
- **Evidence limits:** The card's GPT backup LBA and header CRC differ from the approved source. The partition ranges and FIT digests agree. Full SD readback remains open. The operator confirmed one CPU RESET repeat boot. Further reset and cold-boot testing are deferred. Raw logs remain on the work computer. [Boot validation](boot-validation.md#2026-12-11--boot-001b2-first-linux-to-shell)
- **Lesson status:** Weeks 1–3 and Week 4 Lessons 1–2 are complete. Week 4 Lesson 3, OpenSBI implementation, is in progress. Use the approved LaTeX source for chapter mapping. [Learning progress](learning-progress.md) · [Manual](../manual/README.md)
- **Host comparison:** DEMO-001B supplies the WSL measurements and ELF checks. The physical CVA6 measurements are recorded separately. [Host validation](demo-001b-host-validation.md)
- **Documentation checkpoint:** DOC-001 is published at `b8feefd23055fcf44a5f802ec5ee688172e57ce0`. The DEMO-001P implementation, transfer package and manual addendum are local. [Manual QA record](doc-001-manual-qa.md) · [Presentation validation](demo-001p-host-validation.md)
- **Next engineering action:** DEMO-001P.2 runtime passed on physical CVA6. Assess live PuTTY readability on the presentation display, then rehearse with the verified ELF and keep DEMO-001C as fallback. Work-computer UART captures remain local and the manual updates await personal-computer compilation and visual QA. [Physical validation](demo-001p2-validation.md)

Start with [shared project context](project-context.md). For rationale and comparisons, see [engineering decisions](engineering-decisions.md), the [upstream reference audit](upstream-cva6-audit.md), and the [QUASAR fork audit](rtl-audit.md).

## 2026-12-11 — Technical manual migration approved

Use [manual/](../manual/README.md) for the approved manual and `docs/` for engineering evidence. The migration is in the personal checkout based on `0d57572022800f2c83488c44d25d7b0520c351fb`. It covers Chapters 1–14 and Appendices A–E. The local A4 PDF passed compilation, link and visual checks. Living Project Progress synchronization is tracked separately. [Migration verification](../manual/migration-review.md)

For later manual handoffs, record the reviewed commit and local paths, changed sections, PDF path, compilation results, visual checks and synchronization status.
