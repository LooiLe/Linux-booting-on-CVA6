# Upstream OpenHW CVA6 — Genesys II and SDK audit

## Scope and board status

The project owner confirms that the current Genesys II board runs an upstream OpenHW CVA6 design. The immediate objective is baseline Linux boot. The QUASAR ML-DSA fork is comparative research for later integration, preserved in [rtl-audit.md](rtl-audit.md). Older notes that describe the current board as customised predate this correction.

The original upstream checkout and Vivado run records were not found in the accessible local project directories. I cloned public references into sibling directories `../cva6` and `../cva6-sdk`. The inspected RTL was [CVA6 main at 58429edca5a3aefe9496ee814cdf8d6234dff618](https://github.com/openhwfoundation/cva6/tree/58429edca5a3aefe9496ee814cdf8d6234dff618), dated 2026-12-07. The SDK was [master at 267794dfa2e217461719511297f6a57a4e7eb939](https://github.com/openhwfoundation/cva6-sdk/tree/267794dfa2e217461719511297f6a57a4e7eb939), dated 2026-08-27. The SDK pins Buildroot to `72d9d4fa636a371ef9eb99c92a735ce9f6d829d5`. Submodule working trees were left uninitialized. Buildroot package recipes discussed below were read at the exact pin.

The recovered `hardware/ariane_xilinx.bit` hash is `cc6cb2ea8ee118ab946f59c622069d040102f046dff4c6ff553643e9aa042863`. It is an `ariane_xilinx` image for part `7k325tffg900`, header Vivado 2025.2, dated 2026-11-10. The cloned RTL commit postdates that header. There is no matching build manifest or checkout, and the actual board image's hash and relation to the recovered file were not independently established. The settings below describe the inspected source only.

## Exact upstream RTL submodule pins

| Path | Gitlink |
| --- | --- |
| `core/cache_subsystem/hpdcache` | `40d2897eda70644df2eb857efd9fa573eaacafab` |
| `core/cvfpu` | `3eb6afeab2cb33f7d8689222955d0171aeb3a801` |
| `corev_apu/axi_mem_if` | `b494701501886ad71ba0c128560cc371610bcf1a` |
| `corev_apu/fpga/src/apb` | `77ddf073f194d44b9119949d2421be59789e69ae` |
| `corev_apu/fpga/src/apb_node` | `157e5f00a37440d53f2e5b3aabfc9d454530e688` |
| `corev_apu/fpga/src/apb_timer` | `6c84f69d2e92bd766f609b5dd47ece723359bd24` |
| `corev_apu/fpga/src/apb_uart` | `6c7dde3d749ac8274377745c105da8c8b8cd27c6` |
| `corev_apu/fpga/src/ariane-ethernet` | `6a5436bf110f83ebb13119dbd82650ccd8f947c9` |
| `corev_apu/fpga/src/axi2apb` | `53e7b9f1b16e3f4d4aadc8fbf880d05879f54fe8` |
| `corev_apu/fpga/src/axi_slice` | `aae8ca49dcfbfa8e44e1938a2e4a768db83006cb` |
| `corev_apu/fpga/src/gpio` | `7f5e7b50a3d275fcbdae156ed14b7236ad5d7c0b` |
| `corev_apu/register_interface` | `73de8e51b79f416350229b1d2420b2c527e002b8` |
| `corev_apu/riscv-dbg` | `643607e19df3435cfd77cc56143e2637f5900a6e` |
| `corev_apu/rv_plic` | `5b5c5a4c1c15c3d7bb833071d344b2c2bc5f599d` |
| `corev_apu/tb/common_verification` | `a1e569119cdf2d25cecceee4016acd98030f6886` |
| `docs/riscv-isa/riscv-isa-manual` | `4f277ff8ea8c0fc9394dfccd1da0ace34b1aef68` |
| `verif/core-v-verif` | `b137fd2518df92b5101c9229a59aee9d7bdf1e92` |
| `verif/sim/dv` | `7e54b678ab7499040336255550cdbd99ae887431` |

## Upstream Genesys II source findings

- **Effective reference configuration.** `cva6/config/target/fpga_linux_cv64a6/doc.yml:23` identifies the RV64 Linux target. `cva6/config/target/fpga_linux_cv64a6/Flist.cva6_fpga:10–13` includes the common Xilinx source list. `cva6/flows/utils/fpga_board.py:103–114` defines the Genesys II part `xc7k325tffg900-2`, board profile `digilentinc.com:genesys2:part0:1.1`, `constraints/genesys-2.xdc`, `src/genesysii.svh`, 50 MHz and 1 GiB for RV64. The current tree uses the `cook.py` flow and the `fpga_linux_cv64a6` target. The SDK documents the older `cv64a6_imafdc_sv39` name. The newer target is a source comparison point, with no recorded build options for the recovered bitstream.
- **CPU.** `cva6/config/target/fpga_linux_cv64a6/rtl_cfg_pkg.sv:15,25,38–66,92–96` selects RV64, A/F/D/C, B, Zkn, Zcb, Zicbom, Zifencei and counters, with H and V disabled, M/S/U modes, MMU enabled and eight PMP entries. `cva6/core/include/build_config_pkg.sv:29,198–207` selects three-level Sv39. `cva6/corev_apu/fpga/src/ariane_xilinx.sv:202–210,785–797` disables Zicond for FPGA and connects one hart with ID 0. The target ISA metadata `config/target/fpga_linux_cv64a6/isa.yml:10–11` lists `rv64gc_zba_zbb_zbs_zbc_zbkb` and `lp64d`; this is separate from the SDK compiler ISA.
- **DDR and clocks.** `cva6/corev_apu/fpga/xilinx/xlnx_mig_7_ddr3/mig_genesys2.prj:20–45` configures MT41J256M16 DDR3, 32-bit data, 1.25 ns memory clock period, 4:1 PHY ratio, 200 MHz input and no ECC. `cva6/corev_apu/fpga/src/ariane_xilinx.sv:1366–1376,1388–1414` takes the clock generator input from MIG's UI clock and connects a 50 MHz fabric clock. The clock-generator settings also request 125 MHz RGMII clocks and a 50 MHz SD-related output. The CLINT timebase is 25 MHz by the fabric clock divide-by-two, at `ariane_xilinx.sv:938–970`. These are source settings, with no measured clock or DDR calibration result.

### Physical decode

`cva6/corev_apu/tb/ariane_soc_pkg.sv:14–19,38–68` supplies the constants and `cva6/corev_apu/fpga/src/ariane_xilinx.sv:342–358` instantiates the rules. Range ends are exclusive. HPS is defined for another target and is outside the Xilinx decode.

| Region | Base | Decode length |
| --- | ---: | ---: |
| Debug | `0x00000000` | `0x1000` |
| Boot ROM | `0x00010000` | `0x10000` |
| CLINT | `0x02000000` | `0xC0000` |
| PLIC | `0x0C000000` | `0x03FFFFFF` |
| UART | `0x10000000` | `0x1000` |
| APB timer | `0x18000000` | `0x1000` |
| SPI / SD | `0x20000000` | `0x800000` |
| Ethernet | `0x30000000` | `0x10000` |
| GPIO | `0x40000000` | `0x1000` |
| DDR3 | `0x80000000` | `0x40000000` (1 GiB, end `0xC0000000`) |

- **ROM.** `cva6/corev_apu/fpga/src/ariane_xilinx.sv:785–797,994–1008` supplies reset PC `0x10000` and selects the generated RV64 ROM. `corev_apu/fpga/src/bootrom/startup.S:5–28` sets stack pointer `0x84000000`, calls C, and contains a fallback that passes `mhartid` in `a0` and the embedded FDT in `a1`. `corev_apu/fpga/src/bootrom/src/main.c:56–82,100–112` selects UART update or SPI/GPT SD boot, loads to `0x80000000` and jumps there. The C success jump sets `a1` without explicitly setting `a0`. The actual ROM handoff still needs verification. The project's benchmark linker also starts at `0x80000000`, but its 64 KiB window and stack at `0x80010000` are specific to that program.
- **UART.** `cva6/corev_apu/fpga/src/ariane_peripherals_xilinx.sv:269–281` connects the APB UART over a four-byte stride, using address bits `[4:2]`. `corev_apu/fpga/src/bootrom/src/uart.h:9–21` specifies the 16550-style map at `0x10000000`: RX/TX and divisor-low offset 0, interrupt enable/divisor-high 4, FIFO control 8, line control 12 and line status 20. `corev_apu/fpga/src/bootrom/Makefile:18–23` uses 50 MHz and 115200 baud. The ROM DTS template calls the UART `ns16550a` with `reg-shift = 2` and `reg-io-width = 4`. The SDK DTS uses `ns16750`, `ns16550` with the same stride and width. The ROM's byte-access routines and the DT's 32-bit access assumption merit checking against the actual hardware.
- **CLINT and PLIC.** `cva6/corev_apu/clint/clint.sv:38–40,189–195` defines MSIP `0x02000000`, MTIMECMP `0x02004000` and MTIME `0x0200BFF8`. ROM/SDK trees describe hart 0 machine software IRQ 3 and timer IRQ 7. The PLIC provides 30 sources, two M/S contexts and max priority 7. `corev_apu/fpga/src/ariane_peripherals_xilinx.sv:67–70,175–188,281,483,565,818–832` routes level interrupts from UART 1, SPI 2, Ethernet 3 and APB timer 4–7. The DT describes machine/supervisor external interrupts 11 and 9.
- **SD and integration.** `cva6/corev_apu/fpga/src/ariane_xilinx.sv:1083–1132` enables SPI, RGMII Ethernet and GPIO on Genesys II. `corev_apu/fpga/src/ariane_peripherals_xilinx.sv:436–483` instantiates Xilinx AXI Quad SPI. `corev_apu/fpga/constraints/genesys-2.xdc:113–116` maps SPI pins. The SD slot uses SPI chip select 0 with a 12.5 MHz maximum in the SDK DTS. The 50 MHz internal clock output is distinct from the SD SPI wire rate.

## Comparison with the QUASAR fork

The audited fork and current upstream reference agree on one RV64 hart, M/S/U, Sv39, 50 MHz, DDR window, reset base, GPT/SD loader and standard peripheral bases. Both source revisions have the direct C handoff caveat. Both enable Zkn in the CPU configuration and clear Zicond at FPGA integration. The current upstream target enables Zicbom, while the audited fork configuration clears it. The fork adds the `0x50000000` ML-DSA AXI decode, bridge, accelerator instance and pinned ML-DSA HDL dependency. Those blocks are absent from the inspected upstream map. Cache/FPU/debug and verification submodule pins also differ. The fork's audit remains future integration evidence, with no role in claiming the active board implements the accelerator.

## SDK's supported Genesys II boot flow

`cva6-sdk/README.md:22–35,54–58,73–110` documents Genesys II, default XLEN 64 and tested targets `cv64a6_imafdc_sv39` and `cv32a6_ima_sv32_fpga`. `configs/genesys2/buildroot64_defconfig:1–11,17–22,35–52` selects Linux 7.1.10, a compressed initramfs, **generic OpenSBI with U-Boot as FW_PAYLOAD**, and a dedicated board DTS. Dynamic and jump images are disabled for this board config. The pinned Buildroot recipes default to OpenSBI 1.7 and U-Boot 2026.04. OpenSBI gets `u-boot.bin` as its payload, and the optional Buildroot flag for embedding `u-boot.dtb` in OpenSBI is unset. OpenSBI therefore depends on the ROM-provided FDT in this configuration. [Pinned Buildroot OpenSBI recipe](https://github.com/buildroot/buildroot/blob/72d9d4fa636a371ef9eb99c92a735ce9f6d829d5/boot/opensbi/opensbi.mk) · [SDK defconfig](https://github.com/openhwfoundation/cva6-sdk/blob/267794dfa2e217461719511297f6a57a4e7eb939/configs/genesys2/buildroot64_defconfig)

1. The FPGA Boot ROM in M-mode reads GPT partition 1 from SD and jumps to the flat `fw_payload.bin` at `0x80000000`.
2. OpenSBI stays resident in M-mode and starts its bundled U-Boot in S-mode. The RV64 payload offset is 2 MiB in generic OpenSBI 1.7 and the Genesys II U-Boot patch selects `0x80200000` for RV64 S-mode (`patches/genesys2/uboot/0001-cva6-Add-Genesys-2-support.patch:65–68`). Verify actual firmware and payload addresses from generated images when building is authorized. [OpenSBI generic build settings](https://github.com/riscv-software-src/opensbi/blob/v1.7/platform/generic/objects.mk)
3. U-Boot reads GPT partition 2, a FAT image, using `mmc info; fatload mmc 0:2; bootm` (`configs/genesys2/uboot64_defconfig:8,11,16–17,29–35`). Its configured load buffer is `0x90000000`.
4. `fitImage.its.template:7–49` bundles `Image.gz`, `u-boot.dtb` and `rootfs.cpio.gz` into `fitImage.itb`. `post_image.sh:13–20,26–36` sets the RV64 Linux load and entry to `0x80200000` and assembles the SD image. Linux starts in S-mode and launches init from the ramdisk. OpenSBI uses the ROM FDT earlier in the chain; the FIT supplies the SDK DTB to Linux.

The board DTS is `cva6-sdk/configs/genesys2/cv64a6_imafdc_sv39.dts:6–39,54–112,124–150`. It describes hart 0, Sv39, 50 MHz CPU, 25 MHz timebase, 1 GiB DDR3, CLINT, PLIC, UART, GPIO, Ethernet and SPI SD. Before relying on it, compare effective ISA, UART access width and DT compatible strings, PLIC interrupt cells and GPIO/PLIC extents with the actual board. SDK kernel and U-Boot patches provide the lowRISC Ethernet and board support.

Documented future build commands, from the SDK root in a supported Linux environment:

```sh
git submodule update --init --recursive
make XLEN=64 BOARD=genesys2
```

`cva6-sdk/Makefile:1–15,19–25` specifies `build64_genesys2/` and `install64_genesys2/`. Expected outputs include `fw_payload.bin`, `fw_payload.elf`, `u-boot.bin`, `u-boot.dtb`, `Image.gz`, `rootfs.cpio` and `rootfs.cpio.gz`, `fitImage.itb`, `boot.vfat` and final `sdcard.img`. `configs/genesys2/genimage.cfg:1–26` packs raw firmware into partition 1 and a 32 MiB FAT image with the FIT into partition 2. No outputs were generated during this audit.

## Reuse decision and next checks

Use the upstream SDK as the software baseline. The source and documented boot contract agree, so no hardware modification is indicated for a matching upstream RV64 Genesys II image. Reuse of the current SDK binary configuration on the present board remains conditional. Its compiler enables `zbc_zicntr_zcb_zihpm_zkn` in addition to IMAFDC (`configs/genesys2/buildroot64_defconfig:1–8`). An older upstream bitstream may implement a smaller ISA even if it uses the same board and DDR map. If that happens, evaluate a matching SDK tag or software ISA configuration first.

Recover the original build revision, target flags and generated ROM/FDT, or obtain board observations confirming XLEN, ISA, M-mode entry and SD/GPT behavior. Compare those to the SDK profile before building or choosing a card image. No software build, RTL change, bitstream generation, SD write, board experiment, commit or push was performed.
