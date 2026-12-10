# Engineering decisions

This record explains why the project chose its current direction. See [engineering progress](progress.md) for current actions and the [boot validation record](boot-validation.md) for results.

| Decision | Reason and evidence | Revisit when |
| --- | --- | --- |
| Boot the upstream OpenHW CVA6 Genesys II baseline first, then evaluate ML-DSA integration separately. | The project owner confirmed upstream CVA6 is active. A baseline boot will make later accelerator-specific changes easier to isolate. The [upstream audit](upstream-cva6-audit.md) and [fork audit](rtl-audit.md) record both source lines of investigation. | Baseline Linux boot is demonstrated, or the project owner changes the target. |
| Use the pinned Genesys II RV64 SDK and its generic OpenSBI `FW_PAYLOAD` with bundled U-Boot as the reference software baseline. | The upstream SDK documents the board and its GPT-to-FIT flow. The exact pins, successful build and offline verification are in the [SDK build report](sdk-build-report.md). | The active board's implemented ISA or ROM handoff proves incompatible. Evaluate a matching SDK or software configuration before proposing RTL changes. |
| Keep source provenance and board validation distinct. | The original Vivado build and ROM are missing. The reference C jump sets the FDT pointer without explicitly setting the hart ID, and the built userspace declares additional ISA extensions. See the [first-boot compatibility audit](hardware-audit.md#2026-12-10--first-boot-compatibility-audit). | Original build records or an authorized, reproducible board observation establish the relevant behavior. |
| Use the repository as the shared record for both ChatGPT workflows. | Lessons and engineering reports serve different purposes. A common [project context](project-context.md) points each workflow to maintained evidence and milestones. | The collaboration workflow or source of record changes. |

When a decision changes, record the date, reason, supporting evidence and which earlier decision it supersedes.


## 2026-12-10 — package fresh SSH host identities at runtime

Remove the SDK overlay's four host keypairs only from a separate CPIO derivative. The installed `S50sshd` already calls `ssh-keygen -A`; retaining it preserves the SDK startup and SSH configuration. Preserve all other initramfs records and the original SDK artifacts. First boot may take longer and the volatile rootfs can generate a new identity on reboot. Authentication settings, including the inherited empty root password field, are unchanged. Revisit the lab login and SSH configuration separately if needed. See [verification evidence](sdk-build-report.md#2026-12-10--boot-001a3-deployment-derivative).
