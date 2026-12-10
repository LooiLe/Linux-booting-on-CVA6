# QUASAR CVA6 chat handoff

**Last updated:** 2026-12-10 (Singapore)

- **Objective:** Boot Linux on the existing upstream OpenHW CVA6 design on Digilent Genesys II. The customised QUASAR ML-DSA integration is a separate future task.
- **Baseline:** The project owner confirmed upstream OpenHW CVA6 is active. The pinned Genesys II RV64 SDK built generic OpenSBI with U-Boot as `FW_PAYLOAD`, Linux, and an SD image. Firmware, FIT and GPT contents passed offline verification. [SDK build report](sdk-build-report.md)
- **Latest engineering milestone:** BOOT-001A.3 complete deployment derivative passed offline verification. Original SDK host keypairs were excluded from the revised initramfs, and the startup script remains configured to create fresh keys. Git approval is pending. [SDK build report](sdk-build-report.md) · [Git transfer audit](boot-001a-git-transfer.md)
- **Blockers:** The original Vivado build records, effective CVA6 configuration, generated Boot ROM/FDT and OpenOCD configuration are missing. The active FPGA's ISA, ROM handoff, and compatibility with the SDK image remain unverified. [Hardware audit](hardware-audit.md#2026-12-10--first-boot-compatibility-audit)
- **Lesson status:** Weeks 1–3 and Week 4 Lessons 1–2 are complete. Week 4 Lesson 3, OpenSBI implementation, is in progress. The internship manual chapter mapping is provisional pending the latest manual. [Learning progress](learning-progress.md)
- **Next engineering action:** Confirm workplace transfer policy and approve the proposed Git commit. Retrieve and verify the package on the work computer. Board-side tests remain separate. [Boot validation](boot-validation.md)

Start with [shared project context](project-context.md). For rationale and comparisons, see [engineering decisions](engineering-decisions.md), the [upstream reference audit](upstream-cva6-audit.md), and the [QUASAR fork audit](rtl-audit.md).
