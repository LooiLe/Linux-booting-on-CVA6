# Boot validation and experimental results

## Recorded runs

| Date | Evidence class | Setup | Result |
| --- | --- | --- | --- |
| 2026-12-09 | Verified build log | Pinned Genesys II RV64 SDK in Ubuntu WSL2 | Deliberate SIGINT during kernel compilation, exit 130. Intermediate build and firmware outputs were retained. |
| 2026-12-10 | Verified build artifact | Same pinned SDK and incremental build | Exit 0. RISC-V firmware, embedded U-Boot, FIT components and both GPT partitions verified offline. See the [SDK build report](sdk-build-report.md) for commands, sizes and checksums. |
| 2026-12-10 | Locally inspected source and build artifacts | Upstream reference source compared with the generated software | Documented the reset, SD load, UART, ABI/ISA, ELF placement and the ROM's hart-ID handoff caveat. See the [compatibility audit](hardware-audit.md#2026-12-10--first-boot-compatibility-audit). |

**Physical observations:** None recorded for the baseline Linux boot. The project owner's confirmation that the board uses upstream OpenHW CVA6 is user-confirmed project information.

## First board run

**BOOT-001 — SHA3 v3 hardware compatibility boot using the upstream CVA6 SDK** is approved as an experimental baseline. The physical run is pending. BOOT-001B.1 established from operator history that the prior direct FPGA load ended at power-off. Confirm the configuration source and obtain authorization for power-on and any direct FPGA load before attempting boot. Record results against the SHA3 v3 hardware. The [hardware audit](hardware-audit.md#2026-12-10--boot-001b1-programming-history-and-reset) records the reset path and the [earlier compatibility audit](hardware-audit.md#2026-12-10--first-boot-compatibility-audit) lists board-side milestones.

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
