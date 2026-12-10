# Boot validation and experimental results

## Recorded runs

| Date | Evidence class | Setup | Result |
| --- | --- | --- | --- |
| 2026-12-09 | Verified build log | Pinned Genesys II RV64 SDK in Ubuntu WSL2 | Deliberate SIGINT during kernel compilation, exit 130. Intermediate build and firmware outputs were retained. |
| 2026-12-10 | Verified build artifact | Same pinned SDK and incremental build | Exit 0. RISC-V firmware, embedded U-Boot, FIT components and both GPT partitions verified offline. See the [SDK build report](sdk-build-report.md) for commands, sizes and checksums. |
| 2026-12-10 | Locally inspected source and build artifacts | Upstream reference source compared with the generated software | Documented the reset, SD load, UART, ABI/ISA, ELF placement and the ROM's hart-ID handoff caveat. See the [compatibility audit](hardware-audit.md#2026-12-10--first-boot-compatibility-audit). |

**Physical observations:** None recorded for the baseline Linux boot. The project owner's confirmation that the board uses upstream OpenHW CVA6 is user-confirmed project information.

## First board run

The run is pending. First recover the original Vivado/ROM/OpenOCD inputs if accessible, or document their absence. Review the effective debug configuration and authorize any board-side test separately. The [hardware audit](hardware-audit.md#2026-12-10--first-boot-compatibility-audit) contains the staged procedure, expected registers and read-only snapshot commands. Use this record for actual observations.

| Stage | Evidence to record |
| --- | --- |
| Boot ROM | Board and image identity, console capture from reset, SD/GPT load result and firmware base. |
| OpenSBI | Banner or entry snapshot, observed privilege, hart ID, FDT pointer and console behavior. |
| U-Boot | SPI MMC detection, access to partition 2, FIT verification and kernel handoff. |
| Linux | Kernel banner, SBI and timer initialization, memory map, and trap details if applicable. |
| Userspace | Init or shell reached, observed ISA information and any illegal-instruction diagnostics. |

For each run record the date, hardware and bitstream identification, SDK and SD-image hash, commands or procedure, complete log location, last successful stage, and observed failure or result. Label any untested explanation as an assumption. Link to evidence instead of copying raw logs into the record.


## 2026-12-10 — BOOT-001A.3 offline validation

The staged derivative passed CPIO metadata/record comparison, init and dynamic-loader checks, scoped credential checks, FIT structure and component hashes, FAT readback and primary/backup GPT checks. The original raw OpenSBI/U-Boot firmware, kernel and DTB matched, and both partition ranges stayed the same. See the [build report](sdk-build-report.md) for original and revised hashes. Target-side SSH key generation, boot behavior and compatibility with the active FPGA remain unobserved.
