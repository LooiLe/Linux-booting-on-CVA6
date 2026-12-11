# Boot validation and experimental results

## Recorded runs

| Date | Evidence class | Setup | Result |
| --- | --- | --- | --- |
| 2026-12-09 | Verified build log | Pinned Genesys II RV64 SDK in Ubuntu WSL2 | Deliberate SIGINT during kernel compilation, exit 130. Intermediate build and firmware outputs were retained. |
| 2026-12-10 | Verified build artifact | Same pinned SDK and incremental build | Exit 0. RISC-V firmware, embedded U-Boot, FIT components and both GPT partitions verified offline. See the [SDK build report](sdk-build-report.md) for commands, sizes and checksums. |
| 2026-12-10 | Locally inspected source and build artifacts | Upstream reference source compared with the generated software | Documented the reset, SD load, UART, ABI/ISA, ELF placement and the ROM's hart-ID handoff caveat. See the [compatibility audit](hardware-audit.md#2026-12-10--first-boot-compatibility-audit). |
| 2026-12-11 | Physical UART observation and operator-confirmed artifact selection | Genesys II with recovered SHA3 v3 bitstream and upstream OpenHW CVA6 SDK | **PASS — Linux 7.1.10 reached an interactive Buildroot root shell.** See the [first-shell evidence](#2026-12-11--boot-001b2-first-linux-to-shell). |

## First board run

**BOOT-001 — SHA3 v3 hardware compatibility boot using the upstream CVA6 SDK** reached a root shell on 2026-12-11. The [hardware audit](hardware-audit.md#2026-12-10--boot-001b1-programming-history-and-reset) records the configuration-preserving reset path for a later authorized repeatability test.

| Stage | Evidence to record |
| --- | --- |
| Boot ROM | Board and image identity, console capture from reset, SD/GPT load result and firmware base. |
| OpenSBI | Banner or entry snapshot, observed privilege, hart ID, FDT pointer and console behavior. |
| U-Boot | SPI MMC detection, access to partition 2, FIT verification and kernel handoff. |
| Linux | Kernel banner, SBI and timer initialization, memory map, and trap details if applicable. |
| Userspace | Init or shell reached, observed ISA information and any illegal-instruction diagnostics. |

For each run record the date, hardware and bitstream identification, SDK and SD-image hash, commands or procedure, complete log location, last successful stage, and observed failure or result. Label any untested explanation as an assumption. Link to evidence instead of copying raw logs into the record.

## 2026-12-11 — BOOT-001B.2 first Linux-to-shell

**Operator-confirmed setup.** The operator programmed the original approved SHA3 v3 deployment bitstream using Vivado Program Device, then let the board boot automatically without pressing CPU RESET. The approved bitstream SHA-256 is `cc6cb2ea8ee118ab946f59c622069d040102f046dff4c6ff553643e9aa042863`. The operator used balenaEtcher to flash the microSD and reports normal completion with no manual intervention during flashing. The approved source SD image SHA-256 is `44c5a933ccba3224695d29a1ea75c9ad26341c1cd4b13e13f9657d9052c51ea8`. The exact Etcher version, settings, displayed verification outcome and any independent readback are unrecorded. The operator confirms PuTTY at `COM3`, 115200 8N1, no flow control, with Ethernet unplugged. The kernel command line corroborates the baud and line settings with `console=ttyS0,115200n8`.

**Configuration history.** The JP5 photo showed QSPI before the experiment. Configuration-flash contents, initial power-on configuration and exact programming time remain unknown. The serial transcript starts with the ROM banner and contains no Vivado programming transcript.

**Preserved evidence.** The operator confirmed PuTTY was closed. An exclusive read-only open succeeded. `logs/BOOT-001-first-boot.log` is 15,373 bytes, SHA-256 `06D5C1D936F06944AFFF04C853033E95FDDC670605110E2EF4729FE20EC33C92`. The PuTTY header records `2026.12.11 11:48:53` in host local time. The file's last-write time is `2026-12-11 05:29:44 UTC` (13:29:44 SGT). Neither times the FPGA programming or first shell precisely. Below, bracketed times are seconds since kernel startup. U-Boot's banner date and the kernel build date are build timestamps.

| Stage | Evidence class | Observed result |
| --- | --- | --- |
| FPGA and SoC bring-up | Operator-confirmed bitstream selection. Functional inference from ROM execution. | The UART captures running ROM code. FPGA configuration status, initial QSPI behavior, reset vector execution and DDR calibration signals were not captured directly. |
| Boot ROM and microSD | Direct UART, lines 2–54. | ROM update prompt timed out into boot; SPI initialized, SD init completed after ACMD41 returned `00`, GPT was printed, and boot image copy reported completion. Partition LBAs were `34–5085` and `5086–70621`. |
| OpenSBI | Direct UART, lines 56–116. | OpenSBI 1.7, firmware base `0x80000000`, one hart, boot hart 0, `uart8250`, ACLINT timer at 25 MHz. S-mode next address `0x80200000`, with next `arg1 = 0x82200000`. The ROM's incoming `a0`/`a1` remain offline disassembly findings. |
| U-Boot and FIT | Direct UART, lines 119–197. | U-Boot 2026.04 reported 1 GiB DRAM and a 3.6 GiB SDHC card. Autoboot counted down to zero and read 13,476,736 bytes in 56,232 ms (233.4 KiB/s) into the FIT buffer at `0x90000000`. Kernel, ramdisk and DTB SHA-256 checks each returned `OK`, with hashes equal to the verified deployment components. FAT partition selection is corroborated by the SDK configuration and matching GPT, while the command is not echoed. |
| Linux entry, timer and interrupts | Direct UART, lines 194–285. | U-Boot uncompressed the kernel to `0x80200000`; Linux 7.1.10 ran. Linux detected SBI 3.0 including TIME, IPI and RFENCE, reported 1,004,968 KiB available of 1,048,576 KiB, set up the 25 MHz scheduler clock, initialized the local and PLIC interrupt controllers, and switched to `ttyS0`. |
| Initramfs and PID 1 | Direct UART, lines 243, 268 and 290–306. | Kernel reported the initial rootfs mount, unpacked the initramfs and ran `/init` at `[24.265624]`. Buildroot startup continued. The transcript establishes the init executable. It does not include a `ps` check of PID 1 or a mounted-filesystem inventory. |
| Interactive userspace | Direct UART, lines 309–322. | `buildroot login: root` produced a shell. `cd` and `ls` executed and returned output. `cc --version` returned `cc: not found`, and `which cc` returned no path. No compiler exercise or full userspace survey was recorded. This is the last confirmed successful stage. |
| Repeatability | No repeat run recorded. | CPU RESET and power-cycle repeatability are open. Full named ISA-extension coverage was not tested. |

**Card provenance discrepancy.** The UART GPT backup LBA was `0x745fff`, which corresponds to the end of a 3,904,897,024-byte device with 512-byte sectors. Its primary header CRC was `0x2c4b42c0`. The verified local source image records backup LBA `0x113ff` and primary header CRC `0x642dc6f4`. Both partition ranges and unique GUIDs match. All three observed FIT component digests also match. This demonstrates a different GPT header on the booted card. The operator recalled that readback may be automatic in recent Etcher versions. Normal completion alone does not establish that readback passed or identify when or how the GPT metadata changed.

**Non-blocking observations.** DHCP reported no lease and continued in the background. The console also reported unavailable EFI services, unsupported ELF compat mode and slow unaligned scalar accesses. Buildroot subsequently logged generation of new SSH host keys and `Starting sshd: OK`. No network service or SSH login was validated. The absence of `cc` is a userspace toolchain observation. The Linux shell was reached successfully.

**Revision and next test.** The work checkout and cached `origin/main` were `0d57572022800f2c83488c44d25d7b0520c351fb` during evidence closure. The operator supplied `103cc1d7739a6b8042bbef22f2d29f160126ce1f` as the GitHub `main` tip. The latter object was absent locally and GitHub was not queried. The exact Git revision in use during the physical run is unrecorded. For a later separately authorized repeat, reconcile the card write/readback and configuration state, then capture a separate log across one CPU RESET if the verified design is still loaded. Check `uname`, `/proc/cpuinfo`, `/proc/cmdline`, `/proc/meminfo`, `/proc/mounts`, `ps` and `dmesg` after login. A successful CPU RESET run establishes repeatability for that configuration-preserving restart only.


## 2026-12-10 — BOOT-001A.3 offline validation

The staged derivative passed CPIO metadata/record comparison, init and dynamic-loader checks, scoped credential checks, FIT structure and component hashes, FAT readback and primary/backup GPT checks. The original raw OpenSBI/U-Boot firmware, kernel and DTB matched, and both partition ranges stayed the same. See the [build report](sdk-build-report.md) for original and revised hashes. Target-side SSH key generation, boot behavior and compatibility with the active FPGA remain unobserved.

## 2026-12-10 — BOOT-001B.0 non-invasive readiness

Windows reports one active FTDI virtual COM port, `COM3` (`VID_0403/PID_6001`, FTDI port driver 2.12.36.20), plus the separate built-in `COM1`. The operator confirms the UART cable is connected to this work computer and the board's Ethernet jack is empty. Digilent documents J15 as the onboard FT232R serial interface. Those observations make `COM3` the supported assignment for the onboard cable. No serial session or cable change was performed. If cable tracing is ambiguous or alternate USB serial adapters are present, compare Device Manager's Ports entry and Hardware IDs to the physically traced J15 host cable. A disconnect/reconnect would temporarily remove and re-enumerate the port, and requires separate approval if needed. [Digilent Genesys 2 reference manual, USB UART](https://digilent.com/reference/_media/reference/programmable-logic/genesys-2/genesys2_rm.pdf)

For a later authorized UART capture, configure PuTTY 0.85 for Serial, `COM3`, 115200 baud, 8 data bits, parity None, 1 stop bit and flow control None. Under Session → Logging choose **All session output** and an unused path in the repository's ignored `logs/` directory. PuTTY on Windows can enable/assert DTR and RTS even with flow control set to None. The Digilent reference manual and schematic show the onboard J15 FPGA UART is TXD/RXD only, with no handshake/reset connection from those modem outputs. Use this assessment for the onboard route. Leave keyboard and paste input idle and avoid Send Break so the ROM selects SD. Keep Ethernet disconnected during the experiment because the deployed rootfs has an empty root password field. [PuTTY configuration](https://www.puttyssh.org/0.85/htmldoc/Chapter4.html) · [Windows serial backend](https://github.com/github/putty/blob/master/windows/winser.c) · [Digilent schematic, sheet 9](https://digilent.com/reference/_media/reference/programmable-logic/genesys-2/genesys-2_sch.pdf#page=9)

## 2026-12-10 — BOOT-001B.2 entry conditions

Before BOOT-001B.2, confirm these items with the operator and supervisor as applicable.

1. Confirm either a known persistent configuration source for the approved SHA3 v3 bitstream and the observed JP5 mode, or separately authorize a direct load of the exact recovered bitstream after power-on. The board is currently off. Use the programming record and hash to establish the design being tested.
2. Confirm the specific spare, compatible microSD may be erased. Approve USBImager or identify the workplace-approved alternative and any required elevation. Verify the actual host reader/card identity and write/readback result using the procedure below before using the card on the FPGA.
3. Confirm the onboard J15 UART maps to `COM3` at the run, since USB enumeration can change. Prepare PuTTY `115200 8N1`, no flow control, **All session output** to a fresh local log. Keep Ethernet unplugged, and keep terminal TX idle at startup.
4. Separately authorize the physical run, including power-on, card insertion and serial capture, plus any direct FPGA loading or processor restart the selected plan needs. For the recovered build, confirm the physical **CPU RESET** label (BTN1). Use it only if an already loaded design needs a new ROM entry. **PROG** (BTN2) resets FPGA configuration. Use the [verified board and RTL reset evidence](hardware-audit.md#2026-12-10--boot-001b1-programming-history-and-reset).

### Future SD preparation after separate authorization

USBImager offers a portable Windows executable for raw `.img` writing and byte-comparison verification. Use the official Windows download after workplace approval for the package, destination and use. If Windows denies raw-device access, use approved administrator elevation or the workplace's approved imager. The reported host reader is physically available. Its removable-disk enumeration and spare card availability are pending. The on-board SD socket used by Linux is distinct from FPGA configuration storage. [USBImager official downloads and features](https://bztsrc.gitlab.io/usbimager/) · [USBImager permission guidance](https://gitlab.com/bztsrc/usbimager/-/tree/master)

1. Obtain the supervisor-approved erasable card and authorization for the write. Recheck the source with `Get-Item -LiteralPath $image` and `Get-FileHash -Algorithm SHA256 -LiteralPath $image` using the exact path below. Expected size is **36,175,872 bytes** and expected SHA-256 is `44c5a933ccba3224695d29a1ea75c9ad26341c1cd4b13e13f9657d9052c51ea8`.
2. In Windows Disk Management, or with `Get-Disk | Select-Object Number,FriendlyName,SerialNumber,BusType,Size,IsBoot,IsSystem` in an approved shell, take a before/after inventory around inserting the card in the **host** reader. Match the single newly enumerated removable disk by disk number, model or reader, capacity and serial where available. Its capacity must exceed the image size and it must have neither boot nor system status. Stop if the destination is ambiguous. Dismiss format, repair or initialize prompts.
3. In USBImager, select the verified `.img` as input and the matching whole removable device as destination. Enable **Verify**, recheck the destination, and start **Write** only after authorization. Verification must complete successfully. Record the source hash, disk identity and writer result. Safely eject the card after flush and verification. Leave the powered board unchanged until the separately authorized experiment.

```powershell
$image = 'C:\Users\admin\Desktop\Linux-booting-on-CVA6\build\boot-001a2-40f04fe\BOOT-001-deployment\images\sdcard.img'
$file = Get-Item -LiteralPath $image -ErrorAction Stop
$sha = (Get-FileHash -Algorithm SHA256 -LiteralPath $image -ErrorAction Stop).Hash
if ($file.Length -ne 36175872 -or $sha -ine '44c5a933ccba3224695d29a1ea75c9ad26341c1cd4b13e13f9657d9052c51ea8') {
    throw 'Deployment SD image verification failed.'
}
$file | Select-Object FullName, Length
$sha
```
