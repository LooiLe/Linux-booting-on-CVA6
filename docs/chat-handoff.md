# QUASAR CVA6 chat handoff

**Last updated:** 2026-12-10 (Singapore)

- **Approved first experiment:** **BOOT-001 — SHA3 v3 hardware compatibility boot using the upstream CVA6 SDK**. The pristine upstream hardware baseline and QUASAR ML-DSA integration remain separate milestones. [Engineering decision](engineering-decisions.md#2026-12-10--sha3-v3-approved-for-the-first-sdk-compatibility-run)
- **Baseline:** The pinned Genesys II RV64 SDK built generic OpenSBI with U-Boot as `FW_PAYLOAD`, Linux, and an SD image. The approved deployment package passed 40 checksums and all 41 file checks. [SDK build report](sdk-build-report.md) · [Git transfer record](boot-001a-git-transfer.md#2026-12-10--boot-001a2-work-computer-verification)
- **Latest engineering milestone:** BOOT-001B.0 matched the recovered bitstream to SHA3 v3 and matched its executable ROM with both saved netlists. The ROM passes zero in `a0` and the embedded FDT address in `a1` on successful SD load. Static ISA checks support the nominal boot contract. [Hardware audit](hardware-audit.md#2026-12-10--boot-001b0-recovered-build-and-offline-preflight)
- **Latest hardware status:** The operator reports a direct Vivado **Program Device** load of SHA3 v3 on 2026-12-09 and a later power-off. There is no live load to preserve. BOOT-001B.1 verified the configuration-preserving **CPU RESET** path from board documentation and the recovered build. [Programming history and reset](hardware-audit.md#2026-12-10--boot-001b1-programming-history-and-reset)
- **Lesson status:** Weeks 1–3 and Week 4 Lessons 1–2 are complete. Week 4 Lesson 3, OpenSBI implementation, is in progress. Use the [approved LaTeX manual](../manual/README.md) for internship chapter mapping. [Learning progress](learning-progress.md)
- **Next engineering action:** Confirm the configuration source, supervisor-approved card, workplace-approved writer, and physical-run authorization. The approved synchronization covers seven documentation files. The 29-file hardware evidence proposal remains local. [Engineering progress](progress.md) · [BOOT-001B.2 entry conditions](boot-validation.md#2026-12-10--boot-001b2-entry-conditions)

Start with [shared project context](project-context.md). For rationale and comparisons, see [engineering decisions](engineering-decisions.md), the [upstream reference audit](upstream-cva6-audit.md), and the [QUASAR fork audit](rtl-audit.md).

## 2026-12-11 — Technical manual migration approved

Use [manual/](../manual/README.md) for the approved manual and `docs/` for engineering evidence. The migration is in the personal checkout based on `0d57572022800f2c83488c44d25d7b0520c351fb`. It covers Chapters 1–14 and Appendices A–E. The local A4 PDF passed compilation, link and visual checks. Living Project Progress synchronization is tracked separately. [Migration verification](../manual/migration-review.md)

For later manual handoffs, record the reviewed commit and local paths, changed sections, PDF path, compilation results, visual checks and synchronization status.
