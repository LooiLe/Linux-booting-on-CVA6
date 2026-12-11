# QUASAR CVA6 hardware audit

## 2026-12-11 — SHA3 v3 first physical boot corroboration

The operator confirms programming the approved SHA3 v3 deployment bitstream. The UART records one boot hart (hart 0), OpenSBI firmware executing at `0x80000000`, an S-mode handoff to `0x80200000`, a 25 MHz ACLINT timer, U-Boot reporting 1 GiB DDR, and Linux 7.1.10 reaching a Buildroot root shell. OpenSBI reports base ISA `rv64imafdcb`, extension `zihpm` and eight PMP entries. Linux reports base ISA `acdfim`. Treat these strings as runtime reports. They do not establish extension-wide instruction conformance. The ROM's `a0 = 0` and `a1 = 0x11a00` are offline disassembly results. The physical log reports OpenSBI's outgoing S-mode argument `0x82200000` at a different handoff. FPGA configuration indicators, DDR calibration status and the reset event itself were not captured. [First-shell evidence](boot-validation.md#2026-12-11--boot-001b2-first-linux-to-shell)

## 2026-12-10 — BOOT-001B.1 programming history and reset

The project owner approved the recovered bitstream for **BOOT-001 — SHA3 v3 hardware compatibility boot using the upstream CVA6 SDK**. This designation applies to the eventual physical run and its results. Physical authorization and evidence remain pending. [Engineering decision](engineering-decisions.md#2026-12-10--sha3-v3-approved-for-the-first-sdk-compatibility-run)

- **Recovered file identity.** BOOT-001B.0 verified the SHA3 v3 implementation bitstream against the deployment package, SHA-256 `cc6cb2ea8ee118ab946f59c622069d040102f046dff4c6ff553643e9aa042863`. The ROM reconstructed from the generated RTL matched both saved implementation netlists. The verified SDK SD image matches the recovered design's nominal early boot contract. [Offline build record](#2026-12-10--boot-001b0-recovered-build-and-offline-preflight)
- **Operator history.** The operator reports using Vivado Hardware Manager **Program Device** on 2026-12-09 (Singapore) to load the named SHA3 v3 `.bit` directly into the FPGA. Exact time and subsequent operations before shutdown are unknown. The operator reports the board is now powered off. That power-off cleared the direct volatile load. JP5 and any pre-existing configuration flash image are unconfirmed. The board currently has no live image, and its next power-on image is unknown.
- **Saved session evidence.** The SHA3 v3 `hw_1/hw.xml` names `xc7k325t_0` and the run-relative `impl_1/ariane_xilinx.bit`. The available Vivado journals and logs in the scoped host directories contain no successful FPGA or configuration-memory programming record for the reported event. The run log's `write_bitstream` timestamp refers to file generation. The session XML is a selected-file record. Neither independently verifies a successful load or a future power-on image. [Digilent reference manual, configuration and power behavior](https://digilent.com/reference/_media/reference/programmable-logic/genesys-2/genesys2_rm.pdf#page=8)
- **Configuration-preserving reset for the recovered build.** Digilent Figure 15 maps active-low **CPU RESET** (BTN1) to FPGA pin R19. The run-selected `constraints/genesys-2.xdc:2` maps R19 to `cpu_resetn`. The recovered top (`ariane_xilinx_sha3_v3.sv:291–293,327–332,788–790,1364–1371,1452`) routes reset to the clock generator and DDR MIG. The PLL-lock-qualified reset generator holds the core and SoC in reset, and the core starts at the mapped Boot ROM when released. The saved functional netlist also connects the R19 input path to the clock generator and MIG. This resets processor/SoC and DDR controller state while retaining an already loaded FPGA design. DDR contents and live calibration are outside that guarantee. The separate **PROG** button (BTN2) clears the FPGA configuration and can trigger reload from the mode selected by the jumpers. Button behavior was established from records, with no physical reset performed. [Digilent general-purpose I/O](https://digilent.com/reference/_media/reference/programmable-logic/genesys-2/genesys2_rm.pdf#page=21) · [Digilent configuration reset](https://digilent.com/reference/_media/reference/programmable-logic/genesys-2/genesys2_rm.pdf#page=8)

## 2026-12-10 — BOOT-001B.0 recovered build and offline preflight

### Artifact provenance

Use `R = C:\Work\CVA6_V1\cva6`, `F = R\corev_apu\fpga` and `P = F\build_sha3_v3` when reading the local paths below. These records describe the recovered SHA3 v3 build. The pinned OpenHW reference is the comparison in [upstream audit](upstream-cva6-audit.md). SHA3 v3 and the separate QUASAR ML-DSA build are distinct. The project target remains baseline upstream Linux.

- **Verified artifact.** `P\ariane_sha3_v3.runs\impl_1\ariane_xilinx.bit`, `P\work-fpga\ariane_sha3_v3_xilinx.bit` and the extracted BOOT-001 package bitstream are identical, 11,443,738 bytes, SHA-256 `cc6cb2ea8ee118ab946f59c622069d040102f046dff4c6ff553643e9aa042863`. The file header identifies `ariane_xilinx`, `7k325tffg900`, Vivado 2025.2, and 2026-11-10 at 05:57:16. The exported copy's filesystem timestamp is approximately 05:57 that day.
- **Run records.** `P\ariane_sha3_v3.xpr:2,11,46` identifies Vivado 2025.2, `xc7k325tffg900-2` and `digilentinc.com:genesys2:part0:1.1`. `synth_1\ariane_xilinx.tcl:84–123,140–144,180,336–438,455–520` ties the generated input list to that project, includes the global `genesysii.svh` (`GENESYSII`, `KINTEX7`, 64-bit data), loads Vivado IP and XDC files and runs `synth_design -top ariane_xilinx -part xc7k325tffg900-2 -global_retiming on` without a `-generic` or `-verilog_define` override at that invocation. The selected top applies its own configuration function. `synth_1\runme.log:24,151–152,29318` confirms the top, ROM and synthesis completion. `impl_1\ariane_xilinx.tcl:127–136` opens `ariane_xilinx_routed.dcp` and writes the matching bitstream. `impl_1\runme.log:821,826,848` confirms build 6299465 and bit generation. The current `F\scripts\build_cva6_genesys2_sha3_v3.tcl:39–84`, `prologue_sha3_v3.tcl`, `run_sha3_v3.tcl`, `add_sources_sha3_v3.tcl` and `src_flist_windows.tcl` describe the flow. Use the generated run Tcl for the historical file list.
- **Physical design reports.** `impl_1\ariane_xilinx_timing_summary_routed.rpt:79,349–370` reports +0.177 ns WNS, +0.040 ns WHS, zero failing endpoints for the reported constraints and 33 unconstrained internal endpoints flagged under Check Timing. `ariane_xilinx_utilization_placed.rpt:35,40,107,123` reports 91,205 LUTs, 61,702 registers, 54 BRAM tiles and 27 DSPs. Synthesis diagnostics include Ethernet RAM and constraint warnings. These are build reports. DDR calibration, SD signaling and timing margins on the physical board remain unmeasured.
- **Source revision scope.** The current `R` checkout is `81245a47fad8fe1a5d562d953ef2662e099def76` with local edits to the tracked `scripts/prologue.tcl`, `scripts/run.tcl` and MIG `tcl/run.tcl`. The SHA3 v3 RTL and generated ROM are outside its tracked revision even though the synthesis inputs name them. Observed gitlinks include HPDcache `e8f072e117ed3282950d4d1e975f462b173f0de0`, CVFPU `3eb6afeab2cb33f7d8689222955d0171aeb3a801`, RISC-V debug `e19d69efe7d7e4da6c25ed91d5e7f501ab52dd68` and PLIC `5b5c5a4c1c15c3d7bb833071d344b2c2bc5f599d`. All 18 observed submodule revisions are listed in the local inventory directory. The saved run does not pin an immutable source-tree snapshot.

### Recovered hardware compared with the inspected upstream reference

| Subsystem | Finding and classification |
| --- | --- |
| CPU, privilege and memory translation | **Matching for the Linux baseline.** `R\core\include\cv64a6_imafdc_sv39_config_pkg.sv:13–30,68–74,93–130` selects RV64, A/F/D/C and B, Zcb and Zkn, eight PMP entries, MMU, S/U support and performance counters. The core provides M-mode and I/M. H and V are disabled. `build_config_pkg.sv:29–30,206–207` gives a 27-bit VPN and three levels (Sv39). `F\src\sha3_v3\ariane_xilinx_sha3_v3.sv:202–212,432,782–794` disables Zicond, sets one non-idempotent range below DDR and wires one hart with ID 0. F and D support the SDK's `lp64d` calling convention. |
| Named ISA differences | **Modified versus the inspected revision.** The selected package disables Zicbom and enables Zicntr/Zihpm. The newer inspected reference enables Zicbom. `R\core\decoder.sv:873–894,909–926,1190–1218` shows carry-less multiply and Zkn-gated permutations, AES and SHA decoding. `compressed_decoder.sv:153,562,583` gates Zcb behavior. The SDK does not require Zicbom in the inspected ELF flags. Exact extension conformance and execution-path coverage remain unverified. |
| DDR3 and clocks | **Matching nominal boot settings.** `ariane_soc_pkg_sha3_v3.sv:39–70` decodes 1 GiB at `0x80000000` through `0xbfffffff`. The selected MIG records name MT41J256M16, 32-bit DDR3, 1.25 ns memory clock period, 4:1 PHY ratio and 200 MHz reference/input. The routed report shows 200 MHz clock-generator input, 50 MHz core and two 125 MHz Ethernet clocks, one in quadrature. The CLINT flip-flop divides the core clock by two for a nominal 25 MHz timebase. |
| Reset and Boot ROM | **Matching layout.** The top connects boot address `0x10000` and the XLEN64 ROM branch. The address map decodes 64 KiB there. The ROM’s generated behavior is described below. |
| UART | **Matching nominal settings.** APB UART at `0x10000000`, four-byte register spacing and PLIC source 1. ROM init uses 50 MHz and 115200 baud. The two DTBs use shift 2 and width 4. The ROM tree names `ns16550a`, and the SDK tree names `ns16750`/`ns16550`. Actual serial traffic and register-access behavior remain untested. |
| CLINT and PLIC | **Matching standard interrupts, modified for SHA3.** CLINT `0x02000000`, PLIC `0x0c000000`, 30 external sources, hart 0 machine/supervisor external contexts. UART, SPI, Ethernet and timer retain sources 1, 2, 3 and 4–7. The SHA3 wrapper routes output-available and done to `irq_sources[7:8]`, PLIC IDs 8 and 9. See `ariane_peripherals_xilinx_sha3_v3.sv:68–71,175–189,283,485,567,834–886`. |
| SPI and SD | **Matching nominal settings.** Xilinx AXI Quad SPI at `0x20000000`, standard SPI with one chip select. The `.xci` has SCK ratio 4. The functional netlist wires `ext_spi_clk` directly to the 50 MHz core clock, consistent with the DT's 12.5 MHz SPI ceiling. Card init and reads on the board remain unverified. |
| SHA3 datapath and device tree | **Modified.** The FPGA address map adds 4 KiB at `0x50000000`. The top routes it to an AXI-to-AXI-Lite bridge and SHA3 wrapper on the peripheral clock/reset, with the two IRQs above. The selected top and source list show a memory-mapped accelerator. No SHA3-specific custom instruction, CPU-pipeline attachment or separate SHA3 clock/reset was found in the inspected build integration. The recovered and SDK device trees both lack a SHA3 node. Linux need not discover the accelerator during baseline boot. Keep runtime testing focused on the boot-critical devices. |

### Executable Boot ROM and SDK compatibility

`F\src\bootrom\bootrom_64.sv` is the generated RTL named in the run. The original ROM ELF was unavailable in the scoped build and ROM directories. Reverse the 1,386 packed-array literals and emit each 64-bit value in little-endian order to recover 11,088 bytes. Reconstruction from the four 16-bit RAMB36E1 INIT lanes in both the saved `work-fpga` functional and timing netlists matched all 11,088 bytes. The derived ROM SHA-256 is `c9db4c2810840d4a04fe0eb87b27ffa4e805baee9a3803e50a70cc8bcd356134`. xPack objdump disassembled the binary at VMA `0x10000` using `-D -b binary -m riscv:rv64 -M no-aliases --adjust-vma=0x10000`.

- Reset at `0x10000` checks `mhartid`, initializes the hart-0 stack at `0x84000000` and calls main at `0x11730`. The actual ROM initializes UART for 50 MHz/115200, polls RX for an update request, and selects SPI/SD if the poll expires. The loader at `0x10be4` reads the GPT and, at `0x10eb4–0x10ec8`, copies the first entry's inclusive LBA range to the supplied destination. The verified card image has the raw FW_PAYLOAD in that first entry at LBAs 34–5085. Keep TX idle through the ROM prompt.
- On SD success, `0x10ecc` preserves the zero SD-copy result and the success epilogue at `0x10c38` returns that zero in `a0`. Main tests it at `0x117d4`, loads `a1 = 0x11a00`, and jumps to `0x80000000` at `0x117e8` without rereading `mhartid`. This produces `a0 = 0` on the successful SD path, which matches the single wired hart. The separate startup continuation at `0x10078–0x1008c` explicitly reads `mhartid` into `a0` and supplies the same FDT. This is executable evidence for the recovered build.
- The 3,058-byte FDT at ROM offset `0x1a00` matches `F\src\bootrom\cv64a6.dtb` exactly (SHA-256 `189061df02f847d11bf53c083e69cea456300dea02595ce1f8b4af246bff02b3`). It describes hart 0, RV64 IMAFDC/Sv39, 50/25 MHz clocks, DDR, UART, CLINT, PLIC and SD, and uses legacy `eth,ariane-bare-dev` and `riscv,isa`. The 7,461-byte SDK FDT uses `eth,cva6-bare-dev`, a split `riscv,isa-extensions` property and a different UART compatible list. The primary boot addresses and clocks agree. OpenSBI receives the ROM FDT, so exercise legacy-FDT probe behavior during the first controlled boot. Linux is expected to receive the FIT FDT later.
- `readelf -h -A` on packaged OpenSBI and U-Boot declares RV64 IMAFDC, Zicsr/Zifencei and the associated multiply, atomic and compressed subsets. OpenSBI's ELF flags are soft-float and U-Boot's are double-float. The kernel ELF has soft-float flags, and `objdump -d` shows `pack` in kernel text. BusyBox, the dynamic loader, libc and sshd from the revised CPIO declare `lp64d`, Zicntr/Zihpm, Zcb/Zbc and Zkn with Zbkb, Zbkc, Zbkx, Zknd, Zkne and Zknh. Disassembly shows actual Zcb loads/stores in each, including `c.lbu` at `0xeea` in the loader. OpenSBI text contains `cycle` and `instret` CSR reads. These samples establish instruction presence. Boot-path reachability and physical execution were not tested, and `misa` alone cannot resolve named Z-extension support. The recovered build is a plausible SDK match without an identified blocking accelerator change. The older ROM FDT and physical operation remain first-boot checks.

The image's first GPT entry matched all 2,586,376 bytes of `fw_payload.bin` followed by 248 zero padding bytes. OpenSBI v1.7 has legacy ISA parsing and driver matches for the ROM FDT's UART, CLINT timer and PLIC compatibles. The packaged OpenSBI ELF contains the corresponding strings. The ROM's legacy ISA property omits the named extensions used in the SDK userspace. The RTL and SDK FDT provide separate evidence for those extensions. [OpenSBI ISA parsing](https://github.com/riscv-software-src/opensbi/blob/v1.7/lib/utils/fdt/fdt_helper.c#L399-L427) · [UART driver](https://github.com/riscv-software-src/opensbi/blob/v1.7/lib/utils/serial/fdt_serial_uart8250.c#L27-L34) · [CLINT timer driver](https://github.com/riscv-software-src/opensbi/blob/v1.7/lib/utils/timer/fdt_timer_mtimer.c#L145-L153) · [PLIC driver](https://github.com/riscv-software-src/opensbi/blob/v1.7/lib/utils/irqchip/fdt_irqchip_plic.c#L90-L97)

### Debug configuration and active image evidence

The five `F\ariane*.cfg` candidates are self-contained. `ariane.cfg` and `ariane-win.cfg` best fit the one-hart build and the historical bare-metal documentation. They use FTDI `0403:6010`, channel 0, 1 MHz JTAG, `layout_init 0x0018 0x001b`, nTRST `-ndata 0x0010`, one `riscv.cpu` TAP with IR length 5 and `-coreid 0`. They set 120-second timeouts, set `riscv set_prefer_sba off` despite the comment, and attempt virtual address translation under `catch`. The Windows variant uses legacy underscore GDB commands. The multi-hart file selects `-rtos riscv` instead of an explicit core; PMOD alternatives select Olimex `15ba:002b` or `15ba:002a` with different masks and both nSRST and nTRST mappings. The stock `digilent_jtag_smt2.cfg` is a different FTDI device (`0403:6014`), with `layout_init 0x20e8 0x3feb` and nSRST `0x2000`. It supplies only the adapter and the historical local `target/cva6.cfg` remains absent.

The five candidates call `init` and `halt` immediately, with no explicit `reset_config` or custom reset/attach handlers. Stock defaults apply where no override is present, including TCP 3333 and the default GDB attach halt. No file is proven to be the historical effective launch configuration for this particular bitstream. Verify adapter identity and review reset/attach behavior under a separately authorized debug procedure before any launch. [OpenOCD CPU configuration](https://openocd.org/doc/html/CPU-Configuration.html) · [OpenOCD GDB guide](https://openocd.org/doc/html/GDB-and-OpenOCD.html)

The operator reports that the SHA3 v3 implementation bitstream is the file used to program this board. `P\ariane_sha3_v3.hw\hw_1\hw.xml` selects the same run-relative file, which corroborates the configured programming target. The scoped journals and session XML yielded no successful programming event with device identity and power history. Ask for the last successful programming transcript or operator record, hash the path it names, and establish whether programming or power changed afterward. This is the least invasive way to strengthen the active-image attribution. DONE means configuration completed and hardware IDCODE identifies the device family/part. The recovered file shows header `UserID=0xffffffff` and no explicit AXSS/USR_ACCESS write in its parsed configuration packets. No build-unique identifier was established. Future configuration verification/readback would require separately approved JTAG access, compatible settings and a reference image. A readback frame stream is compared with a matching vendor reference/mask. It is not the original `.bit` container. CPU debugger attach and MMIO reads may change execution or peripheral state. [AMD bitstream identification](https://docs.amd.com/v/u/en-US/xapp1232-bitstream-id-with-usr_access) · [AMD Vivado programming and debug](https://docs.amd.com/api/khub/documents/eddhTmmFhRv3PyYEtOEObQ/content)

### Evidence proposed for transfer

The local review inventory `build/boot-001b0-analysis/hardware-evidence-inventory.tsv` records exact absolute paths, byte counts, UTC timestamps, SHA-256 and priority. It includes the selected CPU and decoder inputs, XDC, XPR and both generated run Tcl files, project creation scripts, seven SHA3 RTL files, the generated ROM and DTB plus the DTS template, ten IP setting files, candidate OpenOCD scripts, and timing/build records. The observed submodule list and reconstructed ROM disassembly are in the same ignored directory. For a later approved transfer, prioritize the configuration and run Tcl, the ROM/FDT and source list, the SHA3 RTL, the reviewed OpenOCD configs and condensed log excerpts, plus the engineering records in `docs/`. The two large implementation netlists, duplicate bitstreams and hardware-session XML are recorded for reference. The generated `.bin`, `.dtb`, `.log`, `.jou` and `.dcp` have independent ignore rules, and `build/` ignores the whole local review directory. Standalone XPR, Tcl, RTL or config files may need explicit protection from accidental staging outside that directory.

Check workplace source and IP ownership, authorization to use the personal computer as a destination and to include each file in the private repository, plus licenses and confidentiality rules. Review text excerpts for identifying paths, host/device identifiers and credentials. Use only the approved transfer channel and the minimum files needed. No evidence files were copied to a transfer bundle or staged for Git.

## 2026-12-10 — work-computer bitstream provenance

**Verified file evidence.** `Get-FileHash -Algorithm SHA256` returned `cc6cb2ea8ee118ab946f59c622069d040102f046dff4c6ff553643e9aa042863` for both the package's recovered `hardware/ariane_xilinx.bit` and `C:\Work\CVA6_V1\cva6\corev_apu\fpga\build_sha3_v3\ariane_sha3_v3.runs\impl_1\ariane_xilinx.bit`. The other four `ariane_xilinx.bit` files in the two inspected `CVA6_V1` and `CVA6_SOC` FPGA directories did not match.

**Locally inspected records.** In that SHA3 v3 build directory, `ariane_sha3_v3.xpr:2,11,46,505,512,1877,2290,2297` identifies Vivado 2025.2, the Genesys II part and profile, and SHA3 v3 design sources. The associated `ariane_sha3_v3.runs/impl_1/runme.log:821,826,848` lists build 6299465 and logs successful `write_bitstream` for `ariane_xilinx.bit`. The implementation run also contains `vivado.jou`, Tcl and DCPs. These records link the recovered file to the SHA3 v3 build. The exact source revision and identity of the board's active image remain unresolved. Keep the recovered file out of baseline programming plans until a matching upstream image is identified.

`C:\Work\CVA6_V1\cva6\corev_apu\fpga\ariane.cfg` and `ariane-win.cfg` are readable OpenOCD candidates with FTDI and RISC-V target declarations. Installed OpenOCD 0.12.0 has `interface/ftdi/digilent_jtag_smt2.cfg`. Its installed scripts lack the `target/cva6.cfg` named in the historical guide. The effective configuration for the active board remains unconfirmed. No adapter connection was attempted.

## 2026-12-09 — initial transfer audit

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
