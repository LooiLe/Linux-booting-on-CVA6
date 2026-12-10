# QUASAR CVA6 RTL audit — Week 4 Lesson 3

## Scope and revision

The customised [cva6-mldsa source repository](https://github.com/quasar-NRF/cva6-mldsa/tree/94192db3c8a5b40838070402c19b260535789153) was cloned into the sibling directory `../cva6-mldsa` after the local search found no existing checkout. The clean checkout is `master` at `94192db3c8a5b40838070402c19b260535789153`. The pins below come from the superproject's Git index. The dependency working trees were left uninitialized, so findings about their integration refer to parent RTL and templates.

| Submodule path | Pinned revision |
| --- | --- |
| `core/cache_subsystem/hpdcache` | `b25a1605f5bb1719046e372b0acad3ca9cb7ff42` |
| `core/cvfpu` | `a74d99a32bd11ce0b05a82b0d6d26f98df3bba65` |
| `corev_apu/axi_mem_if` | `b494701501886ad71ba0c128560cc371610bcf1a` |
| `corev_apu/fpga/src/ML-DSA-OSH` | `f1070c9f2cbc30801824eb094e198459e4744fe2` |
| `corev_apu/fpga/src/apb` | `77ddf073f194d44b9119949d2421be59789e69ae` |
| `corev_apu/fpga/src/apb_node` | `157e5f00a37440d53f2e5b3aabfc9d454530e688` |
| `corev_apu/fpga/src/apb_timer` | `6c84f69d2e92bd766f609b5dd47ece723359bd24` |
| `corev_apu/fpga/src/apb_uart` | `6c7dde3d749ac8274377745c105da8c8b8cd27c6` |
| `corev_apu/fpga/src/ariane-ethernet` | `6a5436bf110f83ebb13119dbd82650ccd8f947c9` |
| `corev_apu/fpga/src/axi2apb` | `53e7b9f1b16e3f4d4aadc8fbf880d05879f54fe8` |
| `corev_apu/fpga/src/axi_slice` | `aae8ca49dcfbfa8e44e1938a2e4a768db83006cb` |
| `corev_apu/fpga/src/gpio` | `7f5e7b50a3d275fcbdae156ed14b7236ad5d7c0b` |
| `corev_apu/register_interface` | `73de8e51b79f416350229b1d2420b2c527e002b8` |
| `corev_apu/riscv-dbg` | `e19d69efe7d7e4da6c25ed91d5e7f501ab52dd68` |
| `corev_apu/rv_plic` | `5b5c5a4c1c15c3d7bb833071d344b2c2bc5f599d` |
| `corev_apu/tb/common_verification` | `a1e569119cdf2d25cecceee4016acd98030f6886` |
| `docs/riscv-isa/riscv-isa-manual` | `4f277ff8ea8c0fc9394dfccd1da0ace34b1aef68` |
| `verif/core-v-verif` | `b3149ab0da3ac8bf2179e24595a4b7a860b668ff` |
| `verif/sim/dv` | `7e54b678ab7499040336255550cdbd99ae887431` |

All hardware descriptions below are static findings for the checked-in default Genesys II design. Build-time overrides and the configuration of the recovered bitstream remain unverified. No experiment was performed.

## CPU and FPGA selection

- `Makefile:49–54,81–84,112–120` defaults to `genesys2`, `PLAT_XILINX`, part `xc7k325tffg900-2`, 20 ns and target `cv64a6_imafdc_sv39`. `corev_apu/fpga/src/genesysii.svh:14–16` selects the Genesys II/Kintex-7 branch. `corev_apu/fpga/src/ariane_xilinx.sv:210–220` builds the core configuration from the selected package.
- `core/include/cv64a6_imafdc_sv39_config_pkg.sv:13–30,68–74,93–118` configures XLEN 64, A/F/D/C, B, Zcb and counters, with H and V disabled. The package enables Zicond, and the FPGA wrapper explicitly clears it at `corev_apu/fpga/src/ariane_xilinx.sv:210–216`. The wrapper also declares the address range below `DRAMBase` non-idempotent. `core/csr_regfile.sv:322–337` includes base I and M and reports S/U according to configuration. The default has M/S/U modes, eight PMP entries and an enabled MMU. `core/include/build_config_pkg.sv:30,183–192` selects three-level Sv39 for RV64. The DT template advertises `rv64imafdc`; it does not enumerate every configured feature. The RTL's B flag alone does not establish a complete list of ratified bit-manipulation subsets.
- `corev_apu/fpga/src/ariane_xilinx.sv:455–458,801–817` instantiates one CPU, hart ID 0, with one debug hart. Its boot address input is `ROMBase`. The default core and peripheral fabric clock is requested at 50 MHz by `corev_apu/fpga/xilinx/xlnx_clk_gen/tcl/run.tcl:26–38` and wired from clock output 1 at `ariane_xilinx.sv:1425–1436`. These are design settings; measured frequency and timing closure are unknown.

## SoC map and enabled blocks

Decode definitions come from `corev_apu/tb/ariane_soc_pkg.sv:45–82` and the instantiated rules in `corev_apu/fpga/src/ariane_xilinx.sv:366–379`. End addresses are exclusive (`vendor/pulp-platform/common_cells/src/addr_decode.sv:90–92`). Lengths below are literal decode sizes.

| Block | Base | Decode length | Genesys II integration |
| --- | ---: | ---: | --- |
| Debug | `0x00000000` | `0x1000` | RISC-V debug module, one hart |
| Boot ROM | `0x00010000` | `0x10000` | Reset fetch address, RV64 ROM selected |
| CLINT | `0x02000000` | `0xC0000` | Hart 0 software and timer interrupts |
| PLIC | `0x0C000000` | `0x03FFFFFF` | M/S contexts, 30 sources |
| UART | `0x10000000` | `0x1000` | AXI-to-APB UART |
| APB timer | `0x18000000` | `0x1000` | Two timers, four PLIC signals |
| SPI | `0x20000000` | `0x800000` | Xilinx AXI Quad SPI, SD over SPI |
| Ethernet | `0x30000000` | `0x10000` | Enabled RGMII |
| GPIO | `0x40000000` | `0x1000` | Enabled LEDs and DIP switches |
| ML-DSA | `0x50000000` | `0x1000` | AXI accelerator bridge |
| DDR3 | `0x80000000` | `0x40000000` | 1 GiB source design, end `0xC0000000` exclusive |
| HPS | `0xFF800000` | `0x800000` | Package constant for another target; absent from Xilinx decode |

`corev_apu/fpga/src/ariane_xilinx.sv:1143–1191` enables GPIO, SPI and Ethernet for Genesys II and connects the peripheral AXI ports. UART and APB timer are enabled by default in `corev_apu/fpga/src/ariane_peripherals_xilinx.sv:21–25`. The same file wires the AXI GPIO to LEDs and DIP switches at lines 711–735. The source decode can be larger than the register aperture described in the DT.

## DDR3 and software placement

`corev_apu/fpga/src/ariane_xilinx.sv:1328–1381,1448–1474` bridges the core clock domain to the Xilinx MIG UI clock and instantiates DDR3. `corev_apu/fpga/xilinx/xlnx_mig_7_ddr3/mig_genesys2.prj:20–45` specifies MT41J256M16-family DDR3, 32-bit data, 15 row/10 column/3 bank bits, 1.25 ns memory clock period, 4:1 PHY ratio, 200 MHz input and ECC disabled. The geometry, package decode and FPGA RV64 boot-ROM Makefile agree on 1 GiB. No DDR calibration or usable RAM range has been measured.

The bring-up repository's `firmware/baremetal/linker.ld:1–15,25–34` maps an RWX 64 KiB benchmark window at `0x80000000`, places BSS there and sets the stack top to `0x80010000`. This lies at the start of the RTL's DDR decode; it is a software layout, not the DDR capacity or reset vector. The target ELF remains missing. The transferred x86-64 host ELF cannot validate target placement. The Boot ROM also uses `0x80000000` for its loaded image and `0x84000000` as its initial stack pointer. Account for both when planning firmware, payload and FDT placement.

## Reset and firmware loading

- `corev_apu/fpga/src/ariane_xilinx.sv:801–817,994–1028` wires reset fetch to the Boot ROM window at `0x00010000` and selects `bootrom_64` for XLEN 64. The 64 KiB decode window is distinct from the generated ROM's actual payload length. `corev_apu/fpga/src/bootrom/linker.lds:1–15,33–37` places startup code first at `0x10000` and includes the DTB; the ELF entry directive names `main`, while hardware fetch is wired to the ROM base.
- `corev_apu/fpga/src/bootrom/startup.S:5–28` sets the stack to `0x84000000`, calls C, and contains a fallback that reads `mhartid` into `a0`, places the embedded DTB in `a1`, and jumps to DDR at `0x80000000`. `Makefile:323,826–827` and `corev_apu/fpga/src/bootrom/Makefile:32–37,45–59,69–78,88–102` generate the DTB and ROM RTL from assembly and C. The RV64 ROM uses `-march=rv64im_zicsr -mabi=lp64`; those are ROM build flags.
- `corev_apu/fpga/src/bootrom/src/main.c:19–40,44–76,94–106` implements serial update or SD boot. Both load into `0x80000000`. The SD branch reads GPT and copies the first partition's raw blocks (`corev_apu/fpga/src/bootrom/src/gpt.c:11–26,61–76,97–107`). The C success path sets `a1` and jumps directly without explicitly setting `a0`. It bypasses the assembly fallback's hart-ID setup, so the OpenSBI input convention needs verification or a corrected loader path. The observed source doesn't establish the ROM contents in the recovered bitstream.

## UART, interrupts and storage

- **UART.** `corev_apu/fpga/src/ariane_peripherals_xilinx.sv:205–214,269–290` connects `apb_uart` through an AXI-to-32-bit-APB bridge. It takes address bits `[4:2]`, giving a four-byte register stride. `corev_apu/fpga/src/bootrom/src/uart.h:9–21` gives base `0x10000000`, the RX/TX and divisor-low register at offset 0, interrupt enable/divisor-high at 4, FIFO control at 8, line control at 12 and line status at 20. `src/uart.c:62–72` initializes divisor and 8N1. The Genesys II default is 50 MHz with 115200 baud (`corev_apu/fpga/src/bootrom/Makefile:18–23`). The DT describes `ns16550a`, `reg-shift = 2` and `reg-io-width = 4` (`cv64a6.dts.in:74–82`), while ROM code uses byte accesses. Verify supported access width with the pinned UART implementation or hardware before choosing console properties.
- **CLINT.** `corev_apu/fpga/src/ariane_xilinx.sv:815–817,958–992` connects one CLINT to hart 0 timer and IPI inputs and divides the 50 MHz fabric clock by two. `corev_apu/clint/clint.sv:38–40,94–95,199–205,223` uses rising RTC edges for `mtime`, giving a nominal 25 MHz timebase. Registers are `msip` at `0x02000000`, `mtimecmp` at `0x02004000`, and `mtime` at `0x0200BFF8`. DT routes machine software interrupt 3 and machine timer interrupt 7 (`cv64a6.dts.in:49–53`).
- **PLIC and APB timer.** `corev_apu/tb/ariane_soc_pkg.sv:22–26` sets 30 sources, two M/S targets and max priority 7. `corev_apu/fpga/src/ariane_peripherals_xilinx.sv:67–70,175–188,269–281,483,565,818–832` configures level sources, with UART 1, SPI 2, Ethernet 3, APB timer 4–7 and higher lines tied low. `cv64a6.dts.in:55–63` identifies hart 0 external interrupt contexts 11 (M) and 9 (S). The APB timer is separate from the CLINT timebase.
- **SPI and SD.** `corev_apu/fpga/src/ariane_peripherals_xilinx.sv:436–483` instantiates Xilinx AXI Quad SPI, with the SPI signals pinned by `corev_apu/fpga/constraints/genesys-2.xdc:113–116`. `cv64a6.dts.in:91–110` describes an SD card over SPI on chip select 0, with a maximum SPI rate of 12.5 MHz. The boot code uses the non-Agilex SPI/GPT path. This establishes the default source design, with no card-boot test performed.
- **ML-DSA.** `corev_apu/fpga/src/ariane_xilinx.sv:1093–1128` connects the AXI slave at `0x50000000` to `combined_top` from the pinned ML-DSA dependency. The bridge exposes 64-bit control/input/output/status/diagnostics registers at offsets `0x00/0x08/0x10/0x18/0x20` and 1,024-word FIFOs (`corev_apu/fpga/src/axi_mldsa_bridge.sv:14–20,104–107,161–170,220–230`). No accelerator interrupt is wired in this top-level connection. The board DT template has no accelerator node.

## Device tree and OpenSBI assessment

The closest starting point is `corev_apu/fpga/src/bootrom/cv64a6.dts.in:6–34,49–140`. It describes hart 0, RV64 with Sv39, DDR, CLINT, PLIC, UART, APB timer, SD-over-SPI, Ethernet and GPIO. The ROM Makefile substitutes memory, clock and baud values then compiles the DTB. There are RV32 and Agilex templates in that directory, a generic ROM tree at `corev_apu/bootrom/ariane.dts`, separate OpenPiton trees, and a verification tree. There is no tracked generated DTB or board-specific OpenSBI configuration in this checkout.

Review the FPGA template before reuse. It describes a 64 MiB PLIC span versus `0x03FFFFFF` decode length, 64 KiB of GPIO versus 4 KiB decoded, and smaller SPI/Ethernet register apertures than their decode windows. Check UART access widths and PLIC interrupt-cell counts, especially the two-cell SPI and Ethernet properties under the one-cell PLIC.

**OpenSBI generic is the first candidate.** Its FDT drivers should be checked against the chosen release for the UART, CLINT and PLIC compatibles. Confirm `a0`/hart 0 and the valid FDT in `a1`, choose a non-overlapping firmware/payload/FDT layout, and account for the ROM stack. The source's fixed jump to `0x80000000` makes that a candidate entry for a ROM-loaded flat image. Confirm the loader, image format and handoff before selecting FW_PAYLOAD, FW_JUMP, or FW_DYNAMIC. A dynamic variant needs the loader to supply its runtime data. [OpenSBI generic platform](https://github.com/riscv-software-src/opensbi/blob/master/docs/platform/generic.md) · [OpenSBI firmware types](https://github.com/riscv-software-src/opensbi/blob/master/docs/firmware/fw.md)

## Bitstream provenance and next checks

The [hardware audit](hardware-audit.md) identifies the recovered bitstream as `ariane_xilinx`, target `7k325tffg900`, Vivado 2025.2, header date 2026-11-10 and SHA-256 `cc6cb2ea8ee118ab946f59c622069d040102f046dff4c6ff553643e9aa042863`. The top-level name and part family agree with the source. The checked-out commit date is 2026-06-19. Neither the metadata nor dates identify a source revision. `corev_apu/fpga/scripts/run.tcl:105–131` generates timing reports and a bitstream, but no tracked run artifact, manifest or hash links this revision to the recovered file.

Recover the original Vivado run records, build inputs and generated ROM/DTB. Check the pinned UART and interrupt-controller implementations against the tree. Confirm the actual board reset and M-mode handoff, target ELF, DDR bounds, console and timebase before choosing final OpenSBI addresses. No RTL change, bitstream generation, OpenSBI build, hardware test or push was performed.
