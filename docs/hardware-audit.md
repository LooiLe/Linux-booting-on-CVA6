# QUASAR CVA6 hardware audit

Audited 2026-12-09 after fast-forwarding clean local `main` to `76c604da767e4c9bf84741dbe7cc812e176faaaa` from `origin/main`. The transfer added the three files listed below. Git LFS listed no tracked objects. The inventory included hidden and ignored working-tree paths outside Git's internal directory.

## Synchronized files

| File | Evidence |
| --- | --- |
| [firmware/baremetal/linker.ld](../firmware/baremetal/linker.ld) | Benchmark link addresses, sections and stack symbol |
| [firmware/baremetal/start.S](../firmware/baremetal/start.S) | RISC-V-style benchmark entry stub |
| [scripts/commands.txt](../scripts/commands.txt) | Documented Vivado, benchmark, OpenOCD and GDB workflow |

## Confirmed source-code and run-guide findings

- `firmware/baremetal/linker.ld:1–10` sets the ELF entry symbol to `_start` and defines an RWX linker region named `DRAM` at `0x80000000` with length 64 KiB (exclusive end `0x80010000`). This describes the benchmark's software allocation. The board's physical DRAM base, capacity and usable range still require independent hardware evidence.
- `firmware/baremetal/linker.ld:12–34` places `.text` (keeping `.text.init` first), `.rodata`, `.data` and `.bss` in that region. It defines BSS bounds, aligns the location counter to 16 bytes, and sets `_stack_top` to `0x80010000`. The script defines a top-of-stack address without reserving a distinct stack section.
- `firmware/baremetal/start.S:1–10` exports `_start` in `.text.init`, loads `sp` from `_stack_top`, calls `main`, and loops if `main` returns. The stub contains no BSS clear, data copy, global-pointer initialization, hart dispatch or privilege setup. The linker entry symbol and the startup code establish the intended benchmark entry, while the hardware reset PC remains unknown.
- `scripts/commands.txt:7–20` documents Vivado 2025.2.1 and programming `~/Downloads/ariane_xilinx.bit` into the device identified by Vivado as `xc7k325t_0`. The name and target are from the guide. An actual bitstream, its file size, SHA-256 and header metadata are unavailable.
- `scripts/commands.txt:23–32,63–68` documents running Make in `ml-dsa_run_cva6/` with 4,096-, 64- or 16,384-byte payloads, and separate host verification via `make run_host` or `make ENABLE_XKCP=0 run_host`. The Makefile, library source and build flags are missing.
- `scripts/commands.txt:35–39` specifies `openocd -f interface/ftdi/digilent_jtag_smt2.cfg -f target/cva6.cfg` or `openocd -f openocd.cfg`, with GDB on TCP port 3333. The configs themselves are missing, so adapter settings, JTAG TAP configuration, hart selection and reset behavior cannot be audited.
- `scripts/commands.txt:42–60` opens `hash_bench.elf` with `gdb-multiarch`, or `build/hash_bench.elf` with `riscv64-unknown-elf-gdb`. It directs the operator to run `target remote :3333`, `load`, and `continue`, then interrupt the completion loop and inspect `g_results`. The guide supplies no explicit reset or PC-setting command. The ELF is absent, so its architecture, entry address, ELF class and ABI remain unverified. When the file is available, inspect it with a RISC-V-capable `readelf -h -A` for machine and ISA attributes and `readelf -l` for load addresses. The debugger name alone cannot establish the ELF architecture.

## Missing files and hardware information

| Missing evidence | Information still needed |
| --- | --- |
| `ariane_xilinx.bit` | Filename confirmed from the actual artifact, size, SHA-256, header fields and source revision associated with the build |
| `digilent_jtag_smt2.cfg`, `cva6.cfg`, or project `openocd.cfg` | Effective adapter, TAP, hart/debug and reset configuration |
| Bare-metal library and benchmark sources, Makefile and `hash_bench.elf` | Benchmark build flags, accelerator access, the ELF machine type and actual load/entry addresses |
| CVA6 RTL, selected configuration packages and SoC top-level | XLEN, implemented ISA extensions, hart count and IDs, privilege modes, MMU enablement and translation modes |
| SoC address decoding and DDR controller configuration | Verified DRAM base, available capacity, reserved regions and safe firmware/payload load ranges |
| Boot ROM sources and reset wiring | Hardware reset PC, ROM base, reset flow and handoff path |
| Peripheral RTL or register map | UART base, type, register layout, input clock and baud rate. CLINT or equivalent timer/IPI implementation, address and timebase. PLIC base, contexts and interrupt routing. SD controller/interface and boot capability. ML-DSA accelerator base and register map |
| Device-tree sources or compiled device tree | CPU, memory and peripheral descriptions for the customised SoC, and how an FDT would be passed to firmware |
| FPGA constraints and build scripts | Board pin and clock wiring, IP configuration, top-level parameters and reproducible build provenance |

The repository ignore rules match typical `*.bit`, `*.elf` and `build/` paths. This explains how those paths could be omitted by a normal Git add. The available files do not establish why the work-computer transfer omitted them.

## Reference implementation assumptions

No standard OpenHW configuration values were used to fill hardware gaps. The benchmark DRAM label, the Vivado device name and the RISC-V debugger name are clues to the intended workflow. They do not establish CVA6 parameters, privilege modes, an MMU scheme or the physical address map.

## Experimentally verified findings

The file inventory and Git revision were checked on the local machine. No on-board results were established. The Vivado, OpenOCD and GDB guide was inspected as text, and no FPGA programming, debug session, benchmark execution or Linux boot was performed.

## Week 4 Lesson 3 handoff

The benchmark provides a candidate debug workflow and evidence that its software was intended to link at `0x80000000`. Obtain the hardware sources tied to the programmed image and the exact debug configuration first. Establish how the initial hart reaches M-mode firmware, the supported ISA and privilege modes, a safe executable RAM range, and the console, timer and IPI configuration. Establish the hart IDs and FDT source or handoff before selecting an OpenSBI platform configuration. Verify interrupt routing and the intended next-stage entry and memory reservations before planning an S-mode payload. SD-card availability and the ML-DSA accelerator mapping remain separate board inventory gaps.

OpenSBI build and target execution are pending. Hardware changes and Linux implementation are outside this audit.


## 2026-12-09 follow-up — bitstream and host ELF available

This follow-up supersedes the earlier entries that list the bitstream and benchmark ELF as absent. Local main is now at `6b7455831b469fc9cfc857f343d2d9934d3a940b`. The transfer added the bitstream and changed ignore rules. Both changed files matched their Git blobs. The host ELF was added by the preceding commit. See the [complete handoff](lesson-3-handoff.md) for the synchronized inventory, outstanding files and next steps.

## 3. FPGA bitstream

Binary-header inspection of `hardware/ariane_xilinx.bit` found:

- SHA-256 `cc6cb2ea8ee118ab946f59c622069d040102f046dff4c6ff553643e9aa042863`.
- Tag `a` design field `ariane_xilinx;UserID=0XFFFFFFFF;Version=2025.2;SW_CRC=b982370d`.
- Tag `b` target part `7k325tffg900`. The run guide names Vivado device `xc7k325t_0` at `scripts/commands.txt:13–17`.
- Tags `c` and `d` header timestamp `2026/11/10 05:57:16`, with timezone unspecified.
- Tag `e` payload is 11,443,612 bytes beginning at byte offset 126. The declared payload ends at the actual file end. The SW_CRC value is reported metadata.

The bitstream header identifies the design name, Vivado version and target part. No Vivado manifest, build log, RTL revision or on-board experiment established its source provenance or runtime behavior.

## 4. Processor configuration

The customised CVA6 XLEN (RV32/RV64), ISA extensions, privilege support, MMU enablement and translation modes, hart count and IDs, and processor clock are unknown. The header has no such fields. The RISC-V debugger command in `scripts/commands.txt:44–45` documents workflow intent. The transferred ELF describes the host architecture only. No OpenHW reference configuration was substituted for the missing design evidence.

## 5. Memory map

| Region or parameter | Finding and status |
| --- | --- |
| Benchmark linker region | `firmware/baremetal/linker.ld:1–15` defines entry symbol `_start` and an RWX region of 64 KiB at `0x80000000`, ending at `0x80010000` exclusive. Source-confirmed software placement. |
| Sections, stack and BSS | `linker.ld:12–34` keeps `.text.init` first, then places code, read-only data, initialized data and BSS in the same region. It defines `__bss_start` and `__bss_end`, aligns the location counter to 16 bytes and defines `_stack_top = 0x80010000`. No separate stack section is reserved. Source-confirmed. |
| Physical DRAM | Actual base, decoded span and usable capacity are unknown. The 64 KiB linker region describes the software allocation. |
| Reset, Boot ROM and reserved regions | Reset PC, ROM base and size, reset flow and reserved memory remain unknown. Address decoding, ROM source and DT are missing. |

## 6. Peripherals

The SoC and peripheral integration files are missing. There is no evidence to distinguish address constants or nominal interfaces from enabled hardware in this FPGA image.

| Peripheral | Evidence still required |
| --- | --- |
| UART | Base, register layout and stride, access width, input clock, baud and enablement |
| CLINT or equivalent | MMIO ranges, timebase, timer interrupts and software interrupt/IPI support |
| PLIC or equivalent | Base, sources, contexts and routing to harts and privilege modes |
| SPI, SD, GPIO and Ethernet | Presence, pin wiring, controller enablement, MMIO and interrupts |
| ML-DSA accelerator | RTL integration, decoded base, bus interface, register layout and interrupt routing, if used |

## 7. Bare-metal implementation

- **Startup.** `firmware/baremetal/start.S:1–10` exports `_start` in `.text.init`, loads `sp` from `_stack_top`, calls `main`, then loops if it returns. The stub has no BSS clearing, initialized-data copy, global-pointer setup, hart dispatch or privilege setup. The symbol is a software entry, with the hardware reset PC unknown.
- **Build.** `scripts/commands.txt:23–32` documents benchmark Make invocations for 4,096-, 64- and 16,384-byte payloads. Lines 63–68 document separate host builds. The Makefile and bare-metal library are missing, so target compiler flags, including `-march` and `-mabi`, remain unknown.
- **Debug.** `scripts/commands.txt:35–39` calls for `interface/ftdi/digilent_jtag_smt2.cfg` and `target/cva6.cfg` or a project `openocd.cfg`, with GDB on port 3333. Lines 42–60 document `target remote :3333`, `load`, `continue`, then interrupting the completion loop and inspecting `g_results`. Actual TAP, hart and reset settings are unavailable. The guide provides no explicit reset or PC-setting step. The workflow was read as text.
- **ELF.** Static ELF-header inspection of `firmware/baremetal/hash_bench.elf` confirms little-endian ELF64, x86-64 (`e_machine=62`), type `ET_DYN`, entry field `0x1650`, and interpreter `/lib64/ld-linux-x86-64.so.2`. SHA-256 is `ef5f04db230dcb61e38d6208bed59168ceeb7c51d6ce0f38e1b828ad28be64c6`.

| ELF PT_LOAD VAddr and PAddr fields | File bytes | Memory bytes | Access |
| --- | ---: | ---: | --- |
| `0x0` | `0xc10` | `0xc10` | R |
| `0x1000` | `0x17389` | `0x17389` | RX |
| `0x19000` | `0x27e0` | `0x27e0` | R |
| `0x1cb70` | `0x4a0` | `0xe90` | RW |

These are host ELF segment fields. The file does not exercise the RISC-V linker region at `0x80000000` and cannot be loaded for CVA6 execution. A hardware placement comparison requires both the actual RISC-V ELF and the verified physical map.

## 8. Preliminary OpenSBI assessment

**Evaluate the generic platform first.** Upstream `docs/platform/generic.md` describes an FDT-driven platform. It is a candidate if the verified board can supply an accurate FDT and the selected OpenSBI revision supports the described console, timer and, where required, IPI hardware. There is no suitable DTB or DTS in this transfer. Platform selection remains provisional. [OpenSBI generic platform documentation](https://github.com/riscv-software-src/opensbi/blob/master/docs/platform/generic.md)

The firmware variant depends on the actual loader and next-stage arrangement. Upstream `docs/firmware/fw.md` describes the normal incoming hart ID and FDT pointer in `a0` and `a1`, respectively, and different ways to provide the next-stage entry. Before choosing a firmware address, establish the reset-to-M-mode path, RAM and reserved ranges, boot hart, FDT placement, next-stage placement and handoff mode. The benchmark linker origin alone is insufficient. [OpenSBI firmware documentation](https://github.com/riscv-software-src/opensbi/blob/master/docs/firmware/fw.md)

Likely preparation includes authoring or correcting a device tree and ensuring the loader passes it correctly. A missing compatible driver or hardware quirk could require an OpenSBI driver extension or generic-platform override. There is no current evidence requiring a dedicated customised platform port or RTL changes.


## 2026-12-10 — first-boot compatibility audit

The project owner confirmed the current board uses upstream OpenHW CVA6. This audit compared the local upstream reference at `58429edca5a3aefe9496ee814cdf8d6234dff618` with the built SDK at `267794dfa2e217461719511297f6a57a4e7eb939`. It established software requirements and source expectations. No board connection or register access was attempted.

### Provenance search

Searched accessible Windows project, Downloads, Desktop, Documents, OneDrive and temporary paths, and WSL `/home`, `/opt` and the standard OpenOCD share location. Only the recovered bitstream and the two previously audited RTL clones matched the CVA6 design names. No original Vivado project, run log, generated FPGA ROM, build-selected configuration package or matching OpenOCD scripts were located. The name-matching OpenOCD configs belong to Synology DS109 in U-Boot source trees. `scripts/commands.txt:35–50` identifies the expected FTDI adapter, `target/cva6.cfg` or `openocd.cfg`, and TCP 3333. It gives no evidence for the effective TAP, reset or attach behavior.

Rechecked `hardware/ariane_xilinx.bit` SHA-256 `cc6cb2ea8ee118ab946f59c622069d040102f046dff4c6ff553643e9aa042863`. The header identifies `ariane_xilinx`, `7k325tffg900`, Vivado 2025.2 and 2026-11-10. The inspected upstream commit postdates that header. The original checkout, precise target and build options, ROM payload and correspondence between this file and the active board image remain unknown. Recover the original Vivado run directory or manifest, source and submodule IDs, exact build command, generated ROM/DTB, and effective OpenOCD configuration from the build machine.

### Binary requirements versus reference RTL

Inspected the existing WSL build with `readelf -h -A -W`, `readelf -l -W`, `readelf -SW`, and the saved Kbuild commands. Paths below are relative to `/home/looile/quasar-cva6-sdk-267794d`.

| Stage | Confirmed evidence | Compatibility implication |
| --- | --- | --- |
| OpenSBI | `install64_genesys2/fw_payload.elf` is RV64 ET_DYN, soft-float ABI flag, and declares IMAFDC, Zicsr, Zifencei, Zmmul, Zaamo, Zalrsc, Zca and Zcd. | Needs M-mode, matching hart/DTB and working console/timer. |
| U-Boot | `build64_genesys2/build/uboot-2026.04/u-boot` declares the same ISA attributes, double-float ABI flag and entry `0x80200000`. SDK `configs/genesys2/uboot64_defconfig:8,11,16–17,29–35` selects S-mode, SPI MMC and FIT load buffer `0x90000000`. | Needs S-mode/SBI, DDR and a readable second SD partition. |
| Linux | `build64_genesys2/build/linux-7.1.10/vmlinux` is RV64. Its linked virtual entry is `0xffffffff80000000`. The FIT physical load/entry is `0x80200000`. Saved `init/.main.o.cmd` uses `rv64imac_zicsr_zifencei/lp64`; `arch/riscv/kernel/.head.o.cmd` carries `rv64imafdcv_zicsr_zifencei/lp64`. The build enables MMU and SBI. `arch/riscv/kernel/head.S:435–459` guards the vector register reset by M-mode build and MISA checks. The SDK DT does not advertise V. | Needs S-mode, SBI, a usable Sv39 mapping and faithful DT. The assembler flag and CONFIG_RISCV_ISA_V alone do not establish a mandatory V requirement. |
| Userspace | In `build64_genesys2/target/`, `bin/busybox`, `usr/sbin/sshd`, `lib/libc.so.6` and `lib/ld-linux-riscv64-lp64d.so.1` declare the wider RV64 ISA including Zicntr, Zihpm, Zcb, Zbc and the Zkn aggregate and constituent extensions. BusyBox and sshd have double-float ABI flags. | Confirm U-mode, F/D context support and the wider ISA before treating userspace as compatible. ELF attributes are declared requirements and do not prove each extension is executed on every path. |

Reference CPU values come from `../cva6/config/target/fpga_linux_cv64a6/rtl_cfg_pkg.sv:38–66,92–96`, `../cva6/core/include/build_config_pkg.sv:198–207` and `../cva6/corev_apu/fpga/src/ariane_xilinx.sv:202–210,785–797`. They describe RV64, M/S/U, Sv39, hart 0, F/D/C/A and flags for B, Zcb and Zkn, with V disabled. Actual hardware ISA and privilege support remain unverified. MISA provides XLEN and single-letter bits. For named Z extensions, use build-selected configuration and decoder evidence, plus an authorized instruction test later if needed. A MISA read cannot establish the full Z extension set.

### Reset, loader and console

- **Source-confirmed reference.** `../cva6/corev_apu/fpga/src/ariane_xilinx.sv:793–794` wires reset fetch to `ROMBase` and hart ID 0. The map at `../cva6/corev_apu/tb/ariane_soc_pkg.sv:38–68` gives ROM `0x10000`, DDR `0x80000000` and UART `0x10000000`. `../cva6/core/csr_regfile.sv:3032` resets the core to M-mode. These values apply to the inspected source, not a measured board.
- **Source-confirmed reference.** In `../cva6/corev_apu/fpga/src/bootrom/src/gpt.c:25,63,97–99`, the reader checks LBA 1 and the first GPT entry and copies its raw blocks. `src/main.c:82,103–106` loads to `0x80000000` and its successful C branch sets `a1` to the embedded DTB before jumping. That branch has no explicit `a0` assignment. `startup.S:12–18` sets the ROM stack to `0x84000000` and has a separate return path that sets both `a0` from `mhartid` and `a1` from `_dtb`. Incoming `a0=0` and the actual FDT cannot be inferred for the already-built image from this source.
- **SDK-verified.** The SD image contains the flat firmware in GPT partition 1 and the FIT in the FAT filesystem in partition 2. OpenSBI generic's `platform/generic/platform.c:135–148` interprets incoming arguments as boot hart ID and FDT; the SDK profile relies on the ROM FDT for OpenSBI. The FIT carries its own later Linux DTB.
- **UART source expectation.** `../cva6/corev_apu/fpga/src/bootrom/Makefile:18–23` selects 50 MHz and 115200 baud. `src/uart.c:62–72` configures 8N1 and byte access, `src/uart.h:9–21` gives the four-byte stride, and `../cva6/corev_apu/fpga/src/ariane_peripherals_xilinx.sv:269–281` uses address bits `[4:2]`. The ROM DT uses `ns16550a` and `reg-io-width=4`; the SDK DT at `../cva6-sdk/configs/genesys2/cv64a6_imafdc_sv39.dts:76–84` lists `ns16750`/`ns16550`, shift 2 and width 4. Actual UART identity, rate and effective access width remain board checks. A passive transcript does not require reading UART MMIO, whose reads can consume data.

### Staged procedure for a later authorized board session

1. **Prerequisite.** Obtain and review the effective adapter and target configs, including their attach/reset/halt hooks, before launching OpenOCD. Use passive terminal capture at the verified board UART, initially 115200 8N1, no flow control. Keep terminal TX idle so the reference ROM does not select serial update.
2. **Boot ROM and ISA.** At an independently authorized, already-halted snapshot, check reported PC against the expected ROM region, capture `mhartid`, `misa` and available privilege/debug state. A normal live PC may be beyond the reset vector. Do not infer current privilege from mstatus.MPP; it stores a previous privilege. Use debugger-exposed privilege or DCSR.prv when supported. Avoid MMIO reads, and record unsupported GDB register names as unavailable.
3. **OpenSBI boundary.** At a separately arranged snapshot at the first instruction of firmware, verify PC `0x80000000`, M-mode, `a0=0`, and `a1` nonzero, eight-byte aligned and in readable memory. Read the FDT header as bytes and expect `d0 0d fe ed`. Validate the big-endian totalsize and the full readable range before any dump. Inspect CPUs/hart 0, memory, console, timer and interrupt topology offline. On UART capture the OpenSBI banner and next-stage address. A snapshot at this exact boundary requires an authorized debugging run; this audit did not create one.
4. **U-Boot.** Expect S-mode U-Boot at `0x80200000`, SPI MMC detection, the second GPT partition, and FIT verification. The linked U-Boot ELF already uses `0x80200000`. For later relocated U-Boot symbols, use the observed relocation address.
5. **Linux and userspace.** Record the kernel banner, console, memory map, SBI, timers, trap reports and init. On a successful later boot capture `dmesg`, `cat /proc/cpuinfo`, `cat /proc/cmdline` and `uname -a`. Treat DT and kernel-reported extensions as corroboration for the design. An illegal instruction requires its PC, disassembly, stage and trap context before changing SDK ISA settings.

Offline commands in the SDK output directory:

```sh
readelf -h -l -A -W fw_payload.elf
readelf -SW fw_payload.elf
../build64_genesys2/host/bin/mkimage -l fitImage.itb
```

GDB symbols and snapshot queries for an already-authorized debug connection, from the output directory:

```gdb
symbol-file fw_payload.elf -o 0x80000000
info address _start
info registers pc a0 a1
info registers mhartid misa mstatus dcsr
x/4i $pc
```

Only after checking the address and confirming it is safe readable memory, use `x/8bx $a1` to inspect the incoming FDT header. `symbol-file -o` offsets all ELF section symbols and loads host-side symbols. It does not transfer bytes. For the actual firmware, PT_LOAD addresses `0x0`, `0x40000` and `0x200000` correspond to `0x80000000`, `0x80040000` and `0x80200000` under the reference ROM placement. Use the observed base if it differs. This audit authorizes no target loading, writes, breakpoints, resets, halt or resume operations. [GDB symbol-file documentation](https://sourceware.org/gdb/current/onlinedocs/gdb.html/Files.html)

**Disposition.** The SDK software and reference source agree on the intended early boot path. The original build provenance, live ISA and privilege state, actual reset vector and ROM/SD behavior, incoming OpenSBI arguments, and live UART remain open. No FPGA change, SD write, hardware experiment, rebuild or push occurred.
