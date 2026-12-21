# DEMO-002C — Personal-computer dual-FIT deployment

**2026-12-16 SGT · DEMO-002C PASS.** The operator clarified that the physical microSD reader is connected to the personal computer. The verified experimental FIT is already here, so deployment requires no prior Git or work-computer transfer. DEMO-002D board boot, application regression, scheduler capture and rollback remain a separately approved work-computer activity.

## Local artifact and Git preflight

Local main was at `ae8cfe24c4a2f12cb56821a84b6f1cb8635acdfd`. Pre-existing documentation and manual changes, the DEMO-002A/B records, and extracted deployment directories were preserved. The six ZIP members passed CRC, size, SHA-256, internal manifest and byte-for-byte comparison with the local transfer directory.

| Item | Bytes | SHA-256 |
| --- | ---: | --- |
| Verified local DEMO-002B ZIP | 13,776,690 | `55500d61b674a92cb871687c9b08848cc0be88d199dec6c869c035fa0b31637f` |
| Experimental FIT | 13,825,256 | `97b27b1dc16cd2122084bdf3574deff72998fe0abf0f7a89d2b30b7dfbb2acb2` |
| Approved original FIT expected on card | 13,476,736 | `a3e1f1a84e530b3c08df9e5177dc7be0a443bd9a21f3435fe136d97677de6b88` |

The original FIT hash is an offline reference, pending physical readback. The disposable FAT copy passed coexistence and left 6,166,528 bytes free. Actual card capacity is pending. The physical GPT discrepancy recorded at first boot remains relevant. [DEMO-002B artifact verification](demo-002b-build-report.md) · [Original boot observations](boot-validation.md#2026-12-11--boot-001b2-first-linux-to-shell)

## Authorization and physical preflight

1. The operator confirmed workplace authorization to read the card and store its full image on the personal computer, and chose the project folder. Use the protected local-only `build/demo-002c-private/` directory under the project root. Git ignores `build/`, and this dedicated backup directory grants access only to the operator, SYSTEM and local administrators. Keep it outside cloud synchronization and shared storage. The image includes the entire card, including unallocated sectors and both GPT copies. Retain raw evidence only within the approved storage scope.
2. Confirm the expected card and safe removal from the board with the operator. Correlate reader disconnect/reconnect or insertion with Windows disk enumeration, then match bus, model, actual whole-device capacity, logical block size and GPT layout. Use `Get-Disk` and targeted `Get-Partition -DiskNumber <confirmed>`, and compare with reported LBA 34–5085 and 5086–70621. Expected historical total capacity is 3,904,897,024 bytes. The disk number or drive letter alone is insufficient. Record the actual Windows identification locally. Do not initialize or offer to format any partition. [Windows Get-Disk](https://learn.microsoft.com/en-us/powershell/module/storage/get-disk) · [Windows Get-Partition](https://learn.microsoft.com/en-us/powershell/module/storage/get-partition)
3. Read the confirmed whole device with a read-only raw disk handle. Use measured geometry and exact length, reject short reads, write exclusively to the new authorized local backup, and flush it. Use a second full read of the device and an independent read of the backup file. Require matching byte counts and SHA-256 for both, and verify the backup structure offline. Use a matching known card and repeat identification across any reopen. If Windows raw access or quiescence is unavailable, stop before selecting an alternative. [Win32 device handle access](https://learn.microsoft.com/en-us/windows/win32/api/fileapi/nf-fileapi-createfilew)
4. Parse GPT primary and secondary headers and entry arrays from the backup, checking CRCs, exact LBAs, types and bounds against physical enumeration. Record partition 1 SHA-256 and GPT/protective-MBR range hashes for comparison after copy. Inspect the physical FAT via the verified backup read, check clean structure, original FIT bytes and free clusters, and check the root has room for the long filename. Verify the original FIT SHA-256 shown above. Round experimental size up to actual cluster size and add a 1,048,576-byte reserve. On the offline geometry (2,048-byte clusters), minimum required free capacity is 14,874,624 bytes. Stop on any identity, backup, hash, filesystem or capacity discrepancy.
5. Report physical evidence and request explicit approval of the single-file write, even if the read-only checks pass.

## Single-file copy after separate write approval

Reidentify the card and verify the source hash. Use the confirmed FAT volume, with the original FIT present and the experimental filename absent. Copy only `fitImage-tracing.itb` with create-new semantics. Flush the file and volume. After reopening or remounting read-only, verify both file sizes and SHA-256, actual remaining FAT space and filesystem health. Independently read and compare the physical raw firmware partition and primary/secondary GPT (including protective MBR) against the full backup. Where practicable, also hash and compare the full ranges outside partition 2. Conclude only once the original and experimental FITs, GPT and firmware all pass. Close handles, use Windows safe removal and wait for confirmation before removing the card. A FAT filesystem inaccessible through a verified volume is a blocker for this Windows path. A different filesystem-access method needs an identified safe procedure before use.

### Proposed copy route if Windows exposes no volume

Windows Storage currently lists both GPT partitions as unknown and exposes no FAT volume object. Keep the partition type and GPT as found. An existing local Linux guest with USB passthrough is the proposed alternative. VMware Workstation and its USB arbitration service were present on the personal computer. Guest readiness and USB passthrough are untested. Obtain approval for that route with the write. Disconnect guest networking, disable automount and attach only the verified USB reader. Present only the verified FIT to the guest through a temporary read-only share or equivalent local copy. Keep the raw backup on the Windows host. Identify the device afresh using capacity, sector size, both GPT entries and the original FIT digest before touching any mounted filesystem. Mount partition 2 alone read-only to confirm both the backup and preflight still match, then remount it read/write only at the approved write gate. After post-copy verification, unmount, disconnect the reader from the guest, recheck firmware and GPT from a read-only handle, and safely eject. If the guest cannot mount the existing FAT cleanly, stop. Microsoft documents that direct WSL disk mounting does not support USB SD readers. [WSL disk mounting limits](https://learn.microsoft.com/en-us/windows/wsl/wsl2-mount-disk)

**Planned guest checks.** Enumerate with `lsblk -b -o NAME,PATH,SIZE,START,LOG-SEC,TRAN,TYPE,FSTYPE,PARTUUID,MOUNTPOINTS` before and after USB attachment. Match the whole device at 3,904,897,024 bytes, 512-byte logical sectors, both GPT entries and the saved partition-2 identity. Run `fsck.fat -n` on the unmounted, positively identified partition 2. Mount that device with `mount -t vfat -o ro,nodev,nosuid,noexec` into an empty scratch mountpoint. Check the original digest, experimental filename absence and `df -B1`. Only at the explicit write gate, remount read/write, create the one destination exclusively with `open(path, "xb")`, copy the verified source and flush with `fsync`. Sync, unmount, run read-only FAT check again, reopen read-only and verify both SHA-256 values and free bytes. Disconnect networking before starting the existing guest because its configured network is NAT and normally connects at startup. Restore any temporary guest settings after the card leaves the VM.

## Physical preflight results

Windows identified one USB GPT disk matching the card's 3,904,897,024-byte capacity, 512-byte sectors, both partition ranges and both recorded partition identities. The elevated process used read-only handles. Card length, backup length, SHA-256 from two full device reads and two independent reads of the backup file agreed. The protected backup is `build/demo-002c-private/card-backup.img`, SHA-256 `21ef6e4053e9553af15dbd91d92f7482c3db3b3302f2a8a0a2a0a330cc61a771`.

| Check | Result |
| --- | --- |
| GPT and MBR | Protective MBR checked. Both GPT header and entry-array CRCs passed. Primary header CRC `0x2c4b42c0` and backup LBA `0x745fff` match the prior physical observations and differ from the generated image. |
| Raw firmware | LBA 34–5085, 2,586,624 bytes. The approved firmware prefix and the full partition matched the offline deployment. Full partition SHA-256 `73b60ec8e137925b48c77e06d21e17123adc6b7834bb2ee521a7f3a90ba79541`. |
| FAT | LBA 5086–70621, 33,554,432 bytes. FAT16, 2,048-byte clusters, allocation and FAT copies passed. Host `fsck.fat -n` passed on a temporary read-only snapshot. The physical FAT hash matched approved `boot.vfat`. |
| Files | Only the 13,476,736-byte original FIT was present and matched its approved SHA-256. The experimental filename was absent. 510 contiguous directory entries were available. |
| Capacity | **19,992,576 bytes free**, 9,762 clusters. Minimum for this approved FIT plus reserve is 14,874,624 bytes. Expected post-copy free capacity is 6,166,528 bytes, pending actual verification. |
| Windows filesystem access | Windows exposes no mounted FAT volume. This ruled out the native Windows filesystem route. The operator approved VirtualBox USB passthrough as the local offline copy path. |

## Physical write, readback and eject — PASS

The operator explicitly approved the one-file write and VirtualBox Ubuntu route. The initial VMware route was superseded because its VM files were in OneDrive. The local Ubuntu guest ran with the virtual network cable disconnected and desktop automount disabled. Only the staged FIT and guarded helper were exposed through a read-only share. The USB reader was matched by device identity and attached exclusively. Ubuntu matched the device length, both partition sizes and IDs and the validated FAT digest before writing.

An early pre-copy attempt stopped because formatted `lsblk START` displayed padding. Using numeric raw output corrected the guard without relaxing the expected LBA checks. The completed run mounted only partition 2, checked the original FIT and free space, created `fitImage-tracing.itb` exclusively, flushed it, unmounted, ran `fsck.fat -n`, then mounted read-only and verified both FITs and remaining capacity. The guest compared protective MBR, both GPT headers and entry arrays, and the full raw firmware partition against the verified backup, with matching hashes before and after the copy.

After guest unmount and USB release, a separate Windows read-only physical pass confirmed the same GPT and full partition 1 hashes, both FAT copies and file allocation chains, and both FIT sizes and hashes from the table above. Post-copy FAT SHA-256 was `a84360b2eb116b5f30833a0079365400ee354c9775c8adec70d196b293cacbfc`. **6,166,528 bytes remained free**, or 3,011 clusters. Windows safe eject returned success without veto and Windows no longer enumerated the card. The guest was powered down, the temporary share removed, and its prior network settings restored. The raw backup and device evidence remain private and local.

DEMO-002D is the next separate work-computer experiment. Verify the operator's SHA3 v3 configuration, execute the approved U-Boot alternate FIT selection, then separately validate boot, application regressions, scheduler capture and original-FIT autoboot rollback. [DEMO-002B operator sequence](demo-002b-build-report.md#work-computer-gates-and-operator-procedure)

## Sanitized Git scope proposed for approval

- `docs/demo-002c-deployment.md` for this procedure and eventual sanitized observations.
- The DEMO-002C additions in `docs/progress.md` and `docs/chat-handoff.md`.
- The DEMO-002C additions in `manual/chapters/09-step-by-step-fpga-linux-boot-instructions.tex` (§9.8) and `manual/appendices/d-boot-logs-and-testing-results.tex` (§D.10).

Keep the local backup, raw device identifiers, raw logs, FIT and ZIP, extracted folders, PDF and unrelated edits outside this inventory. Earlier DEMO-002A/B changes in shared files require separate review and may be synchronized alongside this scope only after approval.


## Manual QA and synchronization

The review build includes Chapter 9 §9.8 and Appendix D §D.10, alongside the existing DEMO-002A/B Appendix D material. XeLaTeX, latexmk and Biber produced 74 A4 pages. The final log showed zero unresolved references or citations, missing glyphs or overfull boxes, with 12 underfull notices. Visual review covered all four changed PDF pages (46–48 and 73) and confirmed the restored §9.9 heading and Appendix D cross-reference. The local PDF is `build/demo-002c/manual-review/manual/build/main.pdf`, SHA-256 `a0e5cf227896ceebb95782ea0aadd42a3b3f9df5229d143c657d77603efb62ce`. The build excluded unrelated local Chapter 12 and Appendix E edits. All changes remain local and uncommitted.

## DEMO-002D work-computer runbook

This is the next separately authorized board experiment. The card already holds both verified FITs. The Git handoff supplies records and commands. The physical backup remains on the personal computer.

- **Provenance.** Expected alternate `fitImage-tracing.itb` is 13,825,256 bytes, SHA-256 `97b27b1dc16cd2122084bdf3574deff72998fe0abf0f7a89d2b30b7dfbb2acb2`. It boots `7.1.10-quasar-trace` with config SHA-256 `0b4880cd96cb9d056fd21ac78a5b926b7334a0c88a4f2b6b4aa71d5249b1ff34`. The component hashes, exact build command, SDK and Buildroot pins, and full effective config diff are in the [build report](demo-002b-build-report.md#effective-kconfig-and-exact-build-command).
- **Setup.** Confirm SHA3 v3 identity and authorized FPGA startup conditions. Start a local UART log at the verified COM settings (historically COM3, 115200 8N1, no flow control). Keep Ethernet disconnected. Interrupt the U-Boot countdown and run each line separately. Check board memory reservations, `fatload` success and exact size, then require passing component integrity checks.

```text
printenv bootcmd bootfile loadaddr bootdelay verify bootm_low bootm_size
bdinfo
mmc list
mmc dev 0
mmc info
fatls mmc 0:2
fatload mmc 0:2 0x90000000 fitImage-tracing.itb
iminfo 0x90000000
setenv verify yes
bootm 0x90000000#standard
```

- **Boot and regressions.** Confirm Buildroot shell, expected release, CPU 0, memory, UART and boot arguments. Verify the previously approved ELF hashes before running APP-001B, DEMO-001C and DEMO-001P. Record exit status, functional results and demo service cleanup. Keep timing measurements tied to their run and kernel.
- **Trace capture.** Check tracefs registration and `events/sched/sched_switch/enable`. Mount registered tracefs only if unmounted. Use the complete [refined capture script](demo-002-tracing-plan.md#7-proposed-scheduler-capture-and-acceptance). Set `FIT_SHA` and `CONFIG_SHA` from the provenance above and substitute the actual verified DEMO-001P executable path. Keep its log and worker TIDs, switch trace, buffer stats, event format, manifest and checksums together on the work computer. Require demo success, both TIDs, both markers, zero relevant loss and a consistent CPU 0 transition chain.
- **Rollback and close.** Stop tracing, remove the experimental trace instance, then perform the separately approved CPU RESET and allow uninterrupted autoboot. Verify original `fitImage.itb`, Linux 7.1.10 and a usable shell. Record the observation and any exceptions. Keep UART output and raw trace evidence local.
