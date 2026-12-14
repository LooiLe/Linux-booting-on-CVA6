# Engineering decisions

This record explains why the project chose its current direction. See [engineering progress](progress.md) for current actions and the [boot validation record](boot-validation.md) for results.

## 2026-12-12 — Linux functionality demonstration and project order

The supervisor requested a Linux IPC and threading demonstration for the QUASAR presentation. Propose two anonymous pipes for framed request and response traffic between a client and a service with two POSIX worker threads. The deployment configuration disables both POSIX message queues and System V IPC. Pipes and finite poll waits are available in the inspected kernel and SDK. Review the design before implementation and revisit the IPC choice if the approved deployment configuration or requirements change. [DEMO-001A evidence and acceptance matrix](demo-001-design.md)

The agreed order is Linux functionality demo, QUASAR team presentation, secure Linux boot, then deferred cryptographic benchmarking and accelerator integration. ML-DSA secure boot is anticipated. The supervisor still needs to confirm its scope and algorithm before an architecture is selected.

## Prior decisions

| Decision | Reason and evidence | Revisit when |
| --- | --- | --- |
| Boot the upstream OpenHW CVA6 Genesys II baseline first, then evaluate ML-DSA integration separately. | The project owner confirmed upstream CVA6 is active. A baseline boot will make later accelerator-specific changes easier to isolate. The [upstream audit](upstream-cva6-audit.md) and [fork audit](rtl-audit.md) record both source lines of investigation. | Baseline Linux boot is demonstrated, or the project owner changes the target. |
| Use the pinned Genesys II RV64 SDK and its generic OpenSBI `FW_PAYLOAD` with bundled U-Boot as the reference software baseline. | The upstream SDK documents the board and its GPT-to-FIT flow. The exact pins, successful build and offline verification are in the [SDK build report](sdk-build-report.md). | The active board's implemented ISA or ROM handoff proves incompatible. Evaluate a matching SDK or software configuration before proposing RTL changes. |
| Keep source provenance and board validation distinct. | The original Vivado build and ROM are missing. The reference C jump sets the FDT pointer without explicitly setting the hart ID, and the built userspace declares additional ISA extensions. See the [first-boot compatibility audit](hardware-audit.md#2026-12-10--first-boot-compatibility-audit). | Original build records or an authorized, reproducible board observation establish the relevant behavior. |
| Use the repository as the shared record for both ChatGPT workflows. | Lessons and engineering reports serve different purposes. A common [project context](project-context.md) points each workflow to maintained evidence and milestones. | The collaboration workflow or source of record changes. |

When a decision changes, record the date, reason, supporting evidence and which earlier decision it supersedes.


## 2026-12-10 — package fresh SSH host identities at runtime

Remove the SDK overlay's four host keypairs only from a separate CPIO derivative. The installed `S50sshd` already calls `ssh-keygen -A`; retaining it preserves the SDK startup and SSH configuration. Preserve all other initramfs records and the original SDK artifacts. First boot may take longer and the volatile rootfs can generate a new identity on reboot. Authentication settings, including the inherited empty root password field, are unchanged. Revisit the lab login and SSH configuration separately if needed. See [verification evidence](sdk-build-report.md#2026-12-10--boot-001a3-deployment-derivative).

## 2026-12-10 — preserve the baseline target after SHA3 v3 recovery

The offline evidence supports using the SHA3 v3 build for a separately authorized compatibility experiment if the project owner chooses it. Keep the first upstream-baseline milestone tied to a positively identified upstream image. Revisit after corroborating the active configuration or receiving explicit approval to evaluate SHA3 v3. Preserve the existing board state until the experiment is authorized. [Recovered hardware evidence](hardware-audit.md#2026-12-10--boot-001b0-recovered-build-and-offline-preflight)

## 2026-12-10 — SHA3 v3 approved for the first SDK compatibility run

The project owner approved **BOOT-001 — SHA3 v3 hardware compatibility boot using the upstream CVA6 SDK**. This run pairs the recovered Genesys II bitstream (SHA-256 `cc6cb2ea8ee118ab946f59c622069d040102f046dff4c6ff553643e9aa042863`) with the verified upstream OpenHW CVA6 SDK deployment. A successful result establishes compatibility for the SHA3 v3 hardware. The pristine upstream hardware baseline and QUASAR ML-DSA integration retain separate milestones.

The operator's earlier direct Vivado load ended at power-off. Approval covers selection of the hardware and software baseline. Power-on, target configuration, serial capture, and SD-card operations require separate authorization for the physical run.

| Approach | Benefit and limitation |
| --- | --- |
| Observe whatever powers up | Avoids deliberate FPGA programming. It is a reasonable first passive capture after an authorized power-on if a persistent image is expected. With unknown JP5 and media contents, the result may be ambiguous or the FPGA may remain unconfigured. |
| Direct-load the verified SHA3 v3 `.bit` | Reproduces the hardware file tied to the recovered ROM and SDK comparison, and gives the clearest identity for the compatibility run. It needs separate permission and the configuration is volatile. |
| Obtain or build a clean upstream bitstream | Provides a reproducible reference for the upstream hardware milestone when source, build, and artifact are pinned. It adds sourcing or build/verification work and requires separately authorized programming. |

Record the actual configuration method and bitstream identity with the run. [Programming history and reset](hardware-audit.md#2026-12-10--boot-001b1-programming-history-and-reset)
