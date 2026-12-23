# Linux bring-up progress

Last updated 2026-12-21.

## Current engineering status

**APP-001B passed on 2026-12-11.** The SHA3 v3 board ran the verified RV64 Linux `hello` application from `/tmp`, printed `Hello from CVA6 Linux!` and returned exit status zero. [Application validation](app-001b-validation.md)

The active experimental baseline is **BOOT-001 — SHA3 v3 hardware compatibility boot using the upstream CVA6 SDK**. A pristine upstream hardware baseline and the QUASAR ML-DSA integration remain separate milestones. [Engineering decision](engineering-decisions.md#2026-12-10--sha3-v3-approved-for-the-first-sdk-compatibility-run)

| Area | Status and evidence |
| --- | --- |
| Reference software | Complete offline. The pinned RV64 SDK built generic OpenSBI, U-Boot, Linux and a final SD image. Firmware, FIT and GPT contents were verified. See the [SDK build report](sdk-build-report.md). |
| Work-computer deployment | BOOT-001A.2 retrieved approved commit `40f04fe1573745d1a76b3587393e9cce9100ce7f`. The ZIP, all 40 manifest hashes and all 41 extracted files passed. See the [transfer record](boot-001a-git-transfer.md#2026-12-10--boot-001a2-work-computer-verification). |
| Hardware compatibility | BOOT-001B.0 verified ROM bytes against two saved netlists. BOOT-001B.2 demonstrated the early boot chain on the operator-confirmed SHA3 v3 load. The pristine upstream hardware milestone stays open. [Hardware audit](hardware-audit.md#2026-12-10--boot-001b0-recovered-build-and-offline-preflight) · [Physical evidence](boot-validation.md#2026-12-11--boot-001b2-first-linux-to-shell) |
| Board boot | **First Linux-to-shell checkpoint passed.** Linux 7.1.10 reached an interactive Buildroot root shell on 2026-12-11. The operator confirmed one CPU RESET repeat boot. Further reset and cold-boot tests are deferred. The full SD write/readback record remains open. [Boot validation](boot-validation.md#2026-12-11--boot-001b2-first-linux-to-shell) |
| Linux functionality demo | **DEMO-001C passed on physical SHA3 v3 CVA6.** IPC, two-worker progress, timeouts, cancellation, and clean shutdown were observed in separate UART captures. [Target validation](demo-001c-validation.md) |
| Presentation manual | DOC-002 reconciles the committed DEMO-001P.2 evidence with the final pre-presentation manual. The DOC-002 source changes await approval. [QA record](doc-002-manual-qa.md) |
| Live presentation mode | **DEMO-001P.2 runtime passed on physical CVA6.** Default mode took 66.225 s, both workers advanced, all five poll tests passed and stepped mode exited cleanly. Live PuTTY projection check remains pending. [Physical validation](demo-001p2-validation.md) |
| Host dashboard | DEMO-001V.1R uses Platform, IPC and Workers, with side-by-side worker plots and a labelled CPU-turn example in synthetic replay. DEMO-002E imports the verified DEMO-002D switch sequence as a separate recorded source. It retains half-speed replay and live display pause with UART capture. Physical dashboard validation awaits separate authorization. [Dashboard design and QA](demo-001v-design.md) |
| Learning | Weeks 1–3 and Week 4 Lessons 1–2 are complete. Week 4 Lesson 3 is in progress. See [learning progress](learning-progress.md). |

## Blockers and next engineering action

After retrieving the dashboard commit, rehearse the dashboard on the work computer in a separately authorized COM3 session. Check the actual presentation display and retain the validated PuTTY and DEMO-001C fallbacks. Secure Linux boot follows the presentation. [Dashboard design and QA](demo-001v-design.md) · [Physical validation](demo-001p2-validation.md)

Reconcile the SD writer, verification and GPT metadata difference before asserting byte-for-byte card provenance. Retain APP-001B logs and raw hardware evidence on the work computer. Further board testing requires separate authorization. [Boot validation](boot-validation.md#2026-12-11--boot-001b2-first-linux-to-shell) · [Application validation](app-001b-validation.md)

## DEMO-002 scheduler tracing

- **DEMO-002A accepted.** The operator observed Linux 7.1.10 on CPU 0 with no tracefs registration or sched_switch event. The offline audit established the minimal tracing configuration and dual-FIT approach. [Tracing plan](demo-002-tracing-plan.md)
- **DEMO-002B accepted.** The isolated RV64 kernel built in 240 s with exit zero. The alternate FIT retained the approved DTB and sanitized initramfs, and the disposable FAT coexistence test passed. [Build report](demo-002b-build-report.md)
- **DEMO-002C accepted.** The personal computer verified a full physical backup against an independent read, added only the alternate FIT, verified both FITs and unchanged GPT and raw firmware, and safely ejected the card. Windows measured 6,166,528 bytes free after the copy. The physical GPT difference from the generated source remains documented. [Deployment report](demo-002c-deployment.md)
- **DEMO-002D passed.** The tracing kernel booted on the SHA3 v3 Genesys II, all six regression invocations exited zero, and the scheduler run preserved 493 switches with zero loss. An authorized CPU reset restored original FIT autoboot and the Linux 7.1.10 root shell. [Physical validation](demo-002d-validation.md)
- **DEMO-002E offline integration passed.** The dashboard reconstructed 493 switches and 492 complete intervals with source and CSV agreement. Browser controls and layout passed at both requested resolutions. The personal-computer DEMO-002E manual build produced 77 A4 pages and passed affected-page visual QA. Projector rehearsal remains pending. The authorized R2 live rehearsal stopped during transfer preflight after target ls received SIGILL. Offline analysis mapped the PC to a supported compressed instruction in the approved libc. The actual fetched bytes and cause remain unconfirmed. Approved read-only inspection preserved the original kernel diagnostic and confirmed the ISA advertisement. The authorized retry completed the transfer, default run and display-pause test. The stepped target completed, but its command echo triggered a false dashboard error. The corrected retest passed both live runs, all three manual Advance controls, and the recorded-view handoff. Projector readability remains deferred. [Parser fix](demo-002e-r2-parser-fix.md) · [Diagnosis](demo-002e-r2-diagnosis.md) [R2 validation](demo-002e-r2-validation.md) [Integration and manual QA](demo-002e-validation.md)

- **DEMO-002E-R3 portable replay passed on the personal computer.** All seven published inputs matched the manifest. The dashboard reproduced the accepted CPU 0 recording and verified the 3.038 ms Worker B interval preceding the switch to Worker A. Desktop Chrome F11 passed. The newly compiled committed manual passed affected-page review. The next action is an audience-distance readability check on the actual presentation display. [Validation and QA](demo-002e-validation.md#demo-002e-r3--personal-computer-portable-replay)

## Dated history

The following entries retain what was known and planned at the time.

### DEMO-001B synchronization review

Verified live private `main`, reproduced the demo ELF from the proposed source, and independently recovered it from the UART chunks with and without Linux build tools. The combined source and documentation inventory was prepared for approval. [DEMO-001B record](demo-001b-host-validation.md)

### 2026-12-14 — DEMO-001B implementation and host validation

Implemented the launcher, two-pipe protocol, two-worker service and interactive and scripted modes. Passed native Linux tests and verified the stripped RV64 ELF, versioned dependencies and byte-exact UART reconstruction. Board validation remains pending. [DEMO-001B record](demo-001b-host-validation.md)

### 2026-12-12 — DEMO-001A capability audit and design

Matched the generated Linux configuration and kernel image to the deployment copies and verified SDK linkage for the candidate Linux APIs. Recorded a two-pipe design and acceptance tests for worker progress, timed waits, deadlines and shutdown. The API probe was cross-linked and inspected offline. Implementation and target validation are pending. [DEMO-001A record](demo-001-design.md)

## 2026-12-11 — BOOT-001B.2 first physical Linux-to-shell

The operator confirmed programming the approved SHA3 v3 bitstream, booting automatically without CPU RESET, and using balenaEtcher for the SD write. The UART capture directly records ROM SPI/SD and GPT loading, OpenSBI, U-Boot and all three FIT digest checks, Linux 7.1.10, `/init` and the Buildroot root shell. Runtime SSH host-key generation and startup were logged. DHCP supplied no lease and `cc` was unavailable. The GPT backup LBA and header CRC differ from the source image, while partition ranges/GUIDs and FIT component hashes agree. No Etcher verification result was retained. The stopped 15,373-byte capture matches its reported SHA-256. [Evidence and limitations](boot-validation.md#2026-12-11--boot-001b2-first-linux-to-shell)

## 2026-12-10 — BOOT-001B.0 offline preflight

Traced the recovered bitstream to the SHA3 v3 implementation and verified the reconstructed ROM against both saved simulation netlists. On SD success the ROM loads GPT entry 1 into DDR at `0x80000000` and transfers control with zero in `a0` and the embedded FDT at `0x11a00` in `a1`. The operator named the matching file used to flash the board. The actual active image, first boot and card preparation remain pending. [Hardware evidence](hardware-audit.md#2026-12-10--boot-001b0-recovered-build-and-offline-preflight) · [Host readiness](boot-validation.md#2026-12-10--boot-001b0-non-invasive-readiness)


## 2026-12-09 transfer and hardware audit

Fast-forwarded local main to 76c604da767e4c9bf84741dbe7cc812e176faaaa. The transfer supplied the bare-metal linker script, startup assembly and experiment run guide. No LFS objects were tracked.

The linker defines a 64 KiB benchmark region at 0x80000000. The physical memory map, CVA6 build configuration, bitstream metadata and benchmark ELF machine type are still unverified. No FPGA or software execution was performed.

Week 4 Lesson 3 remains next. Before building OpenSBI, obtain the missing board and debug artifacts and verify the reset and M-mode entry, RAM bounds, hart and ISA configuration, console and timer/IPI details. See the [hardware audit](hardware-audit.md) for source locations and the full handoff.


## 2026-12-09 follow-up — bitstream synchronized

Local main matches origin/main at `6b7455831b469fc9cfc857f343d2d9934d3a940b`. Static inspection of `hardware/ariane_xilinx.bit` identified Vivado 2025.2 and FPGA part `7k325tffg900`. The build-to-RTL relationship remains unknown. The transferred `firmware/baremetal/hash_bench.elf` is x86-64. The target RISC-V executable, hardware design, Boot ROM and device tree are still missing.

Week 4 Lesson 3 has yet to start. Evaluate the generic OpenSBI platform once the actual hardware map, FDT and reset-to-M-mode handoff are established. See the [hardware audit](hardware-audit.md) and [Lesson 3 handoff](lesson-3-handoff.md). No on-board experiment or OpenSBI build was performed.


## 2026-12-09 — Week 4 Lesson 3 RTL investigation

Lesson 3 source investigation has started. The separate cva6-mldsa checkout at `94192db3c8a5b40838070402c19b260535789153` documents the default Genesys II single-hart RV64/Sv39 configuration, the 50 MHz fabric clock, 1 GiB DDR3 decode and Boot ROM handoff. See the [RTL audit](rtl-audit.md) for source locations, submodule pins and differences to verify in the device tree.

OpenSBI generic is the preliminary candidate. Confirm the recovered bitstream's build provenance, the actual ROM handoff (especially the hart ID), UART access width and device-tree mappings before fixing firmware placement. OpenSBI implementation and board testing are pending.


## 2026-12-09 — upstream baseline correction

The project owner confirms that the current Genesys II board uses upstream OpenHW CVA6. The immediate objective is baseline Linux boot before integrating ML-DSA. This supersedes older notes that described the active board as the QUASAR fork. The [fork audit](rtl-audit.md) is preserved for future comparative work.

The [upstream audit](upstream-cva6-audit.md) records the inspected RTL and SDK pins, reference hardware settings and SDK chain from Boot ROM through OpenSBI FW_PAYLOAD, U-Boot and Linux. The original bitstream build revision remains unknown. Reuse the SDK as the baseline, subject to confirming the board's actual ISA and boot handoff. No build, card write or board test was performed.


## 2026-12-09 — reference SDK build paused

The pinned RV64 Genesys II SDK ran in Ubuntu 24.04 WSL2 on ext4. Buildroot passed host checks and built the RISC-V cross-toolchain, U-Boot 2026.04 and generic OpenSBI 1.7. The first build was deliberately interrupted during Linux 7.1.10 compilation at about 18:06 SGT. Exit 130 and an empty SDK process group confirmed the stop. No source or build compatibility error had been observed.

Downloads, intermediate files and the four generated firmware outputs are preserved. Resume from `/home/looile/quasar-cva6-sdk-267794d` with `make XLEN=64 BOARD=genesys2`. Kernel completion, rootfs, FIT and SD-image packaging, and final artifact verification remain pending. See the [build report](sdk-build-report.md) for the exact logged resume command and partial ELF results.

## 2026-12-10 — reference SDK build and image inspection complete

The pinned Genesys II RV64 SDK resumed in Ubuntu WSL2 and completed with exit code 0. The output directory is `/home/looile/quasar-cva6-sdk-267794d/install64_genesys2/`. Verified the RISC-V OpenSBI firmware ELF and U-Boot payload, FIT contents and Linux entry, and the final SD image's GPT and partition contents. See the [SDK build report](sdk-build-report.md) for artifact sizes, checksums, and the resume log.

The next board-side milestone remains a separately authorized baseline boot check after confirming the FPGA image's ISA and Boot ROM handoff. This successful reference build does not establish FPGA compatibility.


## 2026-12-10 — first-boot compatibility audit

Reviewed the built OpenSBI, U-Boot, Linux and userspace against the upstream Genesys II reference. OpenSBI/U-Boot declare the base RV64 extensions; userspace declares extra bit-manipulation and crypto extensions. Original bitstream build records, generated ROM and effective OpenOCD configuration were not located. The source ROM C handoff sets the FDT pointer and leaves the explicit hart-ID setup to a separate assembly path, so the active handoff remains a board check.

See the [hardware audit](hardware-audit.md#2026-12-10--first-boot-compatibility-audit) for provenance, ELF relocation, staged UART/debug checks and exact evidence. Offline compatibility investigation is complete. Hardware confirmation and first Linux boot are pending. The bitstream and the successful SDK build were preserved.

## 2026-12-10 — shared documentation organized

Added [shared project context](project-context.md), [engineering decisions](engineering-decisions.md), [learning progress and manual mapping](learning-progress.md), and [boot validation](boot-validation.md). Updated README and AGENTS guidance to point both ChatGPT workflows to the maintained records. Existing technical evidence remains in the hardware, fork, upstream and SDK reports.

## 2026-12-10 — BOOT-001A deployment preparation

Rechecked the pinned SDK and Buildroot revisions, all nine SDK output sizes and hashes, and the recovered FPGA bitstream hash. They matched the recorded baseline. The local BOOT-001 deployment package is a partial handoff: the initramfs includes private SSH host keys, so it and the FIT, FAT and SD images containing it were excluded under the transfer restriction. Original SDK files remain on the personal computer. A credential-free image or explicit instructions for handling the embedded keys are required before the deployment is complete. Board compatibility and physical boot remain pending.

The verified partial ZIP was pushed with the project owner's approval to the private GitHub repository as commit `e5fb1d5`. The ZIP is the transfer snapshot. The extracted folder and repository documentation edits remain local. The transfer does not resolve the missing autonomous boot image.

## 2026-12-10 — BOOT-001A.1 Git transfer audit

Confirmed GitHub `main` still points to `e5fb1d5e021daa7b853f3cbceb37be4ad1c963d4` and the repository is private. Verified all 35 checksummed files, all 36 ZIP members, and the exact committed archive bytes. The archive transfers through ordinary Git. The extracted contents stay local to avoid duplicate tracking. See the [transfer audit](boot-001a-git-transfer.md) for per-file sizes and ignore rules. The complete boot image remains blocked by the embedded private keys. No new commit or push was performed.


## 2026-12-10 — BOOT-001A.3 complete deployment derivative

Regenerated the initramfs, FIT, FAT and SD image in a separate staging directory. Removed only the four SDK-provided SSH host keypairs; preserved remaining CPIO records and kept the original SDK outputs unchanged. The existing SSH startup generates missing keys at runtime. Verified payloads, FIT integrity, FAT readback and both GPT partitions offline. The revised SD image SHA-256 is `44c5a933ccba3224695d29a1ea75c9ad26341c1cd4b13e13f9657d9052c51ea8`. The [build report](sdk-build-report.md) records the original and revised hashes. The complete ZIP is prepared locally. Explicit commit/push approval and workplace transfer confirmation are pending. BOOT-001B and physical boot remain pending.

## DEMO-002F IPC inspector

Host-side IPC inspection and presentation readability changes are documented in [the DEMO-002F record](demo-002f-ipc-inspector.md). Validation uses mocked serial input and recorded scheduler evidence. The accepted R2 physical result remains in effect. The new inspector awaits a separately authorized physical rehearsal.
