# QUASAR CVA6 bring-up — Week 4 Lesson 3 handoff

Week 4 Lesson 3, OpenSBI implementation, has not started. Linux has yet to boot on the customised system. This is a file-based audit. No board experiment was performed.

## 1. Repository synchronization

Local `main` fast-forwarded from `db4e6a0962928e55cf89fd53f2b5dfb03b21d1b4` to `6b7455831b469fc9cfc857f343d2d9934d3a940b` and matches `origin/main`. The pull added `hardware/ariane_xilinx.bit` and updated `.gitignore`. Both working-tree files matched their Git blobs. No Git LFS objects or pointer-only artifacts were found. The audit and progress files matched their pre-pull hashes before the audit updates. The three documentation changes are local and uncommitted.

## 2. Project artifact inventory

| Available file | Local size | Evidence |
| --- | ---: | --- |
| `hardware/ariane_xilinx.bit` | 11,443,738 bytes | Tracked Vivado bitstream |
| `firmware/baremetal/hash_bench.elf` | 126,176 bytes | Tracked x86-64 host benchmark |
| `firmware/baremetal/linker.ld` | 493 bytes | Bare-metal linker script |
| `firmware/baremetal/start.S` | 104 bytes | Bare-metal startup assembly |
| `scripts/commands.txt` | 2,223 bytes | Programming, build and debug guide |

No OpenOCD configs, target RISC-V ELF, bare-metal library, Makefile, CVA6 packages, SoC address definitions, top-level/peripheral/ML-DSA RTL, Boot ROM source, DT files, XDC constraints or Vivado Tcl build scripts were present. The scan included hidden and ignored paths. The guide and project documentation were present alongside the artifacts, plus Git configuration and directory placeholders.

The synced `.gitignore:42,55–61,107–109` allows the transferred bitstream, restores the global `*.bin` ignore rule and allows DTBs under `hardware/device-tree/`. There is no global `*.elf` or `*.bit` ignore rule at this revision. A parent `build/` or Vivado `*.runs/` can still exclude files beneath it. No missing artifact was found as an ignored local copy.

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

## 9. Remaining uncertainties

Obtain the RTL and configuration revision, Vivado run manifest or build log tied to the bitstream, clock and DDR settings, SoC decode and interrupt map, Boot ROM/reset wiring, device tree, effective OpenOCD configs, target Makefile, bare-metal library and RISC-V benchmark ELF. Header and ELF findings were verified from bytes. Source-level findings describe the transferred source. No hardware validation or OpenHW reference assumptions were used to fill unknowns.

## 10. Recommended next steps

1. Match the bitstream hash to its build records and recover the exact RTL, FPGA constraints and build settings.
2. Derive the processor, reset, DRAM, clock, timer, console and interrupt configuration from that design. Use authorized on-board checks to corroborate them when available.
3. Inspect the actual RISC-V benchmark ELF and compare its entry and load ranges to the verified hardware map and linker script. Recover the matching OpenOCD working configuration.
4. Confirm the DT and boot handoff, then choose the OpenSBI platform, firmware variant and non-overlapping firmware, FDT and payload ranges. OpenSBI build and execution remain pending.
