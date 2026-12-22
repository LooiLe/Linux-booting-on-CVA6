# DEMO-002E-R2-DIAG-001 — Target illegal instruction

Work computer, repository `b5dfdf27e7feffb12305773d3e7543ad2581bf3e`. The five existing R2 documentation paths and the unrelated preparation plan were preserved. See the [R2 record](demo-002e-r2-validation.md) for the exact host sender command and original capture identities.

## Confirmed failure evidence

Both closed logs matched their recorded sizes and hashes. The preflight log was 1,679 bytes, SHA-256 `9674fd39077de391d98f6683a05c51dc3ab95f32e259c59930b81820bd562fd4`. The failure log was 1,575 bytes, SHA-256 `b12396eef42e654bccc9403b163a894f9ed2fbcb45d0cfd35b27da197cf7cf33`. The latter preserves the entire emitted register dump locally.

The sender ran `uname -m && uname -r && [ "$(uname -m)" = riscv64 ] && [ "$(uname -r)" = 7.1.10 ] && ls -l /lib/ld-linux-riscv64-lp64d.so.1 /lib/libc.so.6`. The kernel reported synchronous exception cause `0x2`, illegal instruction, on CPU 0 for `ls` PID 2786, UID 0, followed by signal 4 code 1. The shell printed `Illegal instruction` and returned to the root prompt. The trap is directly evidenced by the kernel diagnostic.

| Field | Captured value |
| --- | --- |
| Fault PC and EPC | `0x0000003f8c6afffe` |
| Library mapping | `libc.so.6[ceffe,3f8c5e1000+14c000]` |
| Return address | `0x0000003f8c6b3b5e` |
| Stack pointer | `0x0000003fd16bbb70` |
| Status | `0x0000000200004020` |
| Trap value printed as badaddr | `0x00000000f822b69f` |
| Kernel instruction dump | `Code: Unable to access instruction at 0x0000003f8c6affea.` |

## Approved deployment comparison

The original deployment's 10,199,717-byte `images/rootfs.cpio.gz` matched SHA-256 `a85956dbb0cdfb06236a14afd35ce2839f62ae400b0b0ebe39fba989f0295e31`, the same initramfs digest verified during Stage E original-FIT autoboot. The three members were extracted locally from the verified archive without executing them. [SDK report](sdk-build-report.md) · [Stage E](demo-002d-validation.md#stage-e--original-fit-rollback)

| Archive member | Bytes | SHA-256 |
| --- | ---: | --- |
| `lib/libc.so.6` | 1,384,472 | `3ba0c4d4ef6350942c22b813f6c65bacb7168f3ae429c0c37d767ac0bac6ed01` |
| `lib/ld-linux-riscv64-lp64d.so.1` | 168,120 | `c7b447803532611f1bc5c5601291c5601f2dcfa3e10fb2c5ee93884199df10fb` |
| `bin/busybox` | 797,344 | `9c53d99c2d9d2ad401fccf3d5fb13af7c7c9af90985f370fc4f02f55bff098b8` |

Archive `bin/ls` is a symlink to `busybox`. This describes deployment content. The live shell's path resolution requires a target observation. xPack GNU RISC-V readelf and objdump 2.45 identified all three as ELF64 little-endian RISC-V, with RVC and the double-float ABI. BusyBox uses `/lib/ld-linux-riscv64-lp64d.so.1`. All three advertise the RV64 IMAFDC base and Z extensions including Zca, Zcb, Zcd and Zkn. Earlier Stage E boot output reported base ISA and ELF capabilities `acdfim`. The recovered SHA3 v3 run configuration selects C and its source compressed decoder implements `c.addi16sp`. That static source finding does not establish the bytes decoded during this trap. [Recovered build](hardware-audit.md)

The difference between the captured PC and mapping start is `0xceffe`, matching the offset printed by the kernel. The verified libc's first executable PT_LOAD starts at file offset 0 and virtual address 0, with a file extent of `0x14b998` which rounds to the printed `0x14c000` mapping length. Under that mapping, `0xceffe` is both the ELF virtual address and file offset, in `.text` at the entry of `__nss_group_lookup2@@GLIBC_PRIVATE`. Static disassembly shows `0x7139`, `c.addi16sp sp,-64`, followed by `0xf822`, `c.sdsp s0,48(sp)` at the next page. The two file halfwords read together are `0xf8227139`. The trap value `0xf822b69f` shares the upper halfword and differs in the lower halfword. The kernel could not dump the instruction bytes, so the actual fetched sequence remains unconfirmed. The saved RTL source populates tval from decoder input when enabled and uses the compressed halfword on the compressed path. That gives context for the discrepancy without independently proving live bitstream identity or trap-value semantics.

## Interpretation and next step

The expected instruction is standard compressed stack adjustment, supported by the documented configuration. An unsupported extension in that known file instruction is therefore unsupported as an explanation. The discrepancy raises a question about the bytes presented to or reported by the decoder. Runtime code, instruction fetch, trap reporting and live configuration identity have not been independently verified. Memory corruption, global ISA incompatibility and hardware failure remain unproven.

A single separately authorized CPU reset can later test whether the symptom persists across a fresh baseline boot. Preserve the current boot evidence first. Record the new boot ID and kernel, then run one exact bounded check with a fresh capture. Treat success as evidence of a changed outcome after reset, and recurrence as repeatability evidence. Neither outcome alone establishes a cause. No reset or transfer retry was attempted here.

## Bounded target inspection

On 22 December 2026 SGT the operator explicitly approved read-only inspection and confirmed the idle original Linux shell and disconnected Ethernet. COM3 was opened exclusively at 115200 baud, 8N1 and no flow control. Shell builtins read the six requested procfs files and resolved command paths. A single read-only `dmesg` invocation preserved the kernel buffer and returned zero. It showed the original PID 2786 SIGILL and the same trap fields. No new SIGILL was observed.

| Source | Observation |
| --- | --- |
| `/proc/cpuinfo` | Processor 0, hart 0, `eth,cva6`, Sv39. The kernel advertises `rv64imafdc` with `zca`, `zcb` and `zcd` among the reported extensions. |
| `/proc/version` | Linux 7.1.10, Buildroot RISC-V GCC 14.4.0, GNU Binutils 2.45.1. |
| `/proc/cmdline` | `earlycon console=ttyS0,115200n8`. |
| `/proc/uptime` | 81,234.74 s uptime and 75,745.09 s cumulative idle at inspection. |
| `/proc/meminfo` | 1,018,096 kB total and 981,680 kB available at inspection. |
| `/proc/sys/kernel/random/boot_id` | `e7882f5e-2c75-46ca-a845-caeca777c4e6`. |
| Shell resolution | `type ls` and `command -v ls` resolved to `/bin/ls`. The target built-in symlink test passed. The verified archive points `/bin/ls` to BusyBox. Live symlink destination was not dereferenced. |

The live ISA advertisement supports the static conclusion that compressed stack adjustment is within the expected ISA. It cannot reconcile the logged trap value with approved libc bytes. The board remained at the original root prompt. No reproduction, transfer, reset or recovery was attempted. COM3 and the log were closed.

Local UART capture `logs/DEMO-002E-R2-DIAG-001-20261222-100119-075.log` is 10,851 bytes, SHA-256 `2e935b6ff829208b7f82b6be0ef5d151ec5e3aa374fea455091dc6b2295b61cd`.

## Single CPU RESET follow-up

On 22 December 2026 SGT, after one authorized BTN1 reset, the original FIT autoboot completed uninterrupted. U-Boot read 13,476,736 bytes in 56.289 s and verified the kernel, initramfs and device tree hashes. Buildroot reached a root prompt on Linux 7.1.10. The fresh boot ID was 9b44184f-1b11-4d65-a5fd-27ebd842c593, differing from e7882f5e-2c75-46ca-a845-caeca777c4e6 before reset.

The exact loader-check command from the original failure was run once, with a shell suffix to record its exit status. It returned riscv64 and 7.1.10, listed the 168,120-byte loader and 1,384,472-byte libc, and exited zero. No SIGILL appeared in this run. The changed outcome establishes that the fault did not recur on this one fresh boot. The root cause remains undetermined.

Closed local capture logs/DEMO-002E-R2-DIAG-reset-20261222-100304-680.log is 15,329 bytes, SHA-256 c4f73dcc022c0123c8297d96123999738d533f7e9b77fd3c83b626e5a6948e93. COM3 was released and the board left at the root prompt. This controlled diagnostic stopped there. A separately authorized retry later passed transfer, default execution and display pause. The stepped target exited zero, while wrapped shell echo caused a false dashboard error. The offline parser correction does not resolve the earlier SIGILL cause. [R2 retry](demo-002e-r2-validation.md) · [Parser fix](demo-002e-r2-parser-fix.md)
