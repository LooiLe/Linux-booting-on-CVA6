# QUASAR CVA6 chat handoff

**Last updated:** 2026-12-11 (Singapore)

- **Approved first experiment:** **BOOT-001 — SHA3 v3 hardware compatibility boot using the upstream CVA6 SDK**. The pristine upstream hardware baseline and QUASAR ML-DSA integration remain separate milestones. [Engineering decision](engineering-decisions.md#2026-12-10--sha3-v3-approved-for-the-first-sdk-compatibility-run)
- **Baseline:** The pinned Genesys II RV64 SDK built generic OpenSBI with U-Boot as `FW_PAYLOAD`, Linux, and an SD image. The approved deployment package passed 40 checksums and all 41 file checks. [SDK build report](sdk-build-report.md) · [Git transfer record](boot-001a-git-transfer.md#2026-12-10--boot-001a2-work-computer-verification)
- **Latest engineering milestone:** BOOT-001B.2 reached an interactive Buildroot root shell on Linux 7.1.10. The operator confirmed programming the recovered SHA3 v3 bitstream. The log shows every bootloader stage, successful FIT component verification and execution of `/init`. DHCP supplied no lease and `cc` was unavailable. [Boot validation](boot-validation.md#2026-12-11--boot-001b2-first-linux-to-shell)
- **Evidence limits:** The card's GPT backup LBA and header CRC differ from the approved source. Its recorded partition ranges and FIT digests agree. Full SD readback and repeatability remain open. The UART capture and raw workplace build evidence remain local. [Boot validation](boot-validation.md#2026-12-11--boot-001b2-first-linux-to-shell)
- **Lesson status:** Weeks 1–3 and Week 4 Lessons 1–2 are complete. Week 4 Lesson 3, OpenSBI implementation, is in progress. The internship manual chapter mapping is provisional pending the latest manual. [Learning progress](learning-progress.md)
- **Next engineering action:** Reconcile card preparation and authorize a controlled repeat with a separate UART capture and read-only userspace survey. The first-shell write-up is local and uncommitted on the work computer. [Engineering progress](progress.md)

Start with [shared project context](project-context.md). For rationale and comparisons, see [engineering decisions](engineering-decisions.md), the [upstream reference audit](upstream-cva6-audit.md), and the [QUASAR fork audit](rtl-audit.md).

## 2026-12-11 — Technical manual migration approved

Use [manual/](../manual/README.md) for the approved manual and `docs/` for engineering evidence. The migration is in the personal checkout based on `0d57572022800f2c83488c44d25d7b0520c351fb`. It covers Chapters 1–14 and Appendices A–E. The local A4 PDF passed compilation, link and visual checks. Living Project Progress synchronization is tracked separately. [Migration verification](../manual/migration-review.md)

For later manual handoffs, record the reviewed commit and local paths, changed sections, PDF path, compilation results, visual checks and synchronization status.
