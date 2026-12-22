# DEMO-002A — Scheduler tracing and single-card dual-FIT feasibility

**2026-12-16 SGT · Personal computer · Offline audit.** The candidate is an isolated Linux-only build plus a second FIT file on FAT partition 2. The original FIT, raw firmware, GPT and application packages are the recovery baseline. Feasibility is conditional on the experimental compressed kernel, actual card free space, a verified full-card backup and separate approvals. A scheduler trace has yet to be captured.

**DEMO-002B follow-up.** The isolated kernel passed build, FIT verification and dual-FIT readback. The pinned SDK applies a Genesys II kernel patch via its global patch directory. The final effective config also turns off Kconfig's optional EPROBE_EVENTS default. The artifact, complete effective diff and actual build results are in the [build report](demo-002b-build-report.md). DEMO-002C transfer, work-computer capacity, full verified backup and one-file copy remain approval gates.

**DEMO-002C follow-up.** The physical backup, single-file FAT copy and Windows readback/eject passed on the personal computer. The older transfer and card instructions below are historical. For the verified FIT identity and the next approved boot/capture sequence, see the [DEMO-002D work-computer runbook](demo-002c-deployment.md#demo-002d-work-computer-runbook).

**DEMO-002D physical follow-up.** The tracing kernel booted on the SHA3 v3 Genesys II, passed six application invocations, and produced an accepted same-run CPU 0 trace. The authorized CPU reset restored original-FIT autoboot and the Linux 7.1.10 root shell. The work computer retains the verified local evidence and preliminary interval preview. The procedures below record the original plan. [Physical validation](demo-002d-validation.md)

## 1. Baseline and evidence

- **Repository inspection.** Local main, cached origin/main and independently queried live GitHub main agreed at `ae8cfe24c4a2f12cb56821a84b6f1cb8635acdfd`. The dashboard is present in that commit. Local edits in the APP-001A and BOOT-001A notes, chat handoff, Chapter 12 and Appendix E, and two extracted deployment directories were present at entry. Preserve their existing content. Dashboard source, fixtures and target transfer files are unchanged in this audit.
- **Operator-supplied physical observation.** On the SHA3 v3 Genesys II, `uname -r` returned `7.1.10`, CPU online returned `0`, `grep -w tracefs /proc/filesystems` printed nothing and `ls /sys/kernel/tracing/events/sched/sched_switch/enable` returned “No such file or directory.” This blocks the current tracefs procedure. Skip any mount attempt on the baseline. Board I/O in this audit was limited to the operator's supplied transcript.
- **Locally inspected SDK.** WSL Ubuntu-24.04, SDK `/home/looile/quasar-cva6-sdk-267794d` at clean `267794dfa2e217461719511297f6a57a4e7eb939`, Buildroot gitlink `72d9d4fa636a371ef9eb99c92a735ce9f6d829d5`. Linux is the Linux 7.1.10 release archive, SHA-256 `67d2f4697a02f3bec98e744b1bdc307e920c24bb4e88b5ee97dc9a34e9aa9999`, extracted as `build64_genesys2/build/linux-7.1.10`. Its effective .config hashes to `afd55933964bff4a9ccf6dd1aa519d83f0008fffaae119d8712b416e4b5bd3fb`. The built Image.gz matches the deployment byte for byte by SHA-256. Firmware versions remain OpenSBI 1.7 and U-Boot 2026.04. Prior boot and native/demo runs remain valid within their recorded scope. [SDK build and verified outputs](sdk-build-report.md) · [First Linux shell](boot-validation.md#2026-12-11--boot-001b2-first-linux-to-shell) · [DEMO-001C](demo-001c-validation.md) · [DEMO-001P.2](demo-001p2-validation.md)
- **Verified artifacts.** Read the 64,250,822-byte ZIP without extracting over any originals. SHA-256 `1bd20ec48e2481c1a3bfe7f01745de9bce32707b47da969bf19ae048879a1edd`. All 40 member hashes passed (41 members with the manifest). Checked embedded raw firmware, complete FAT partition and FIT file chain against the standalone members. Independently concatenated the Base64 data and verified both committed chunk-list and ELF hashes.

| Artifact | Bytes | SHA-256 |
| --- | ---: | --- |
| sdcard.img | 36,175,872 | `44c5a933ccba3224695d29a1ea75c9ad26341c1cd4b13e13f9657d9052c51ea8` |
| boot.vfat | 33,554,432 | `759b073bdcff288cd660ed2fd79b90703a492dce5eb297363f946fb888fab1a4` |
| fitImage.itb | 13,476,736 | `a3e1f1a84e530b3c08df9e5177dc7be0a443bd9a21f3435fe136d97677de6b88` |
| Image.gz | 3,268,271 | `be67b12f4b2b95ebc011f9739f42d5ae2e8361a30f407e251eec24c1396fec99` |
| Sanitized rootfs.cpio.gz | 10,199,717 | `a85956dbb0cdfb06236a14afd35ce2839f62ae400b0b0ebe39fba989f0295e31` |
| u-boot.dtb | 7,461 | `74710a712572303f1c40514732b3f36c45ce1c732ee7e8c94ab159274ed8fcbe` |
| DEMO-001C ELF, 65 chunks | 18,608 | `a52f4f1b819997abf367a963c9a2a2b641dbbdc87cdd767d62e3ad57af7bf2ee` |
| DEMO-001P ELF, 94 chunks | 26,800 | `5b0e0e9298f03d4555fc75f4b0b5f9e10c8b9ac2197ff897a957a771b9ae4825` |

Chunk-list hashes are `67b66ec063218e1c8125750c6a933f01799b6d538d4e5c4cded766b209593513` and `bbaa237cba086a2e0c66d278bf74ea3a8a1c4254ee9da1ce88985cd55a966a78`. Source paths are `linux/apps/demo001/transfer*/SHA256SUMS.txt`.

## 2. SDK build graph and configuration

`make XLEN=64 BOARD=genesys2` enters Buildroot in the SDK checkout. SDK `Makefile:3–15` selects `build64_genesys2` via O, `install64_genesys2` via BINARIES_DIR, `configs/genesys2/buildroot64_defconfig` and `br2-ext-tree`. Buildroot separately builds the cross-toolchain, Linux, userspace and U-Boot. OpenSBI embeds U-Boot as its firmware payload. The FIT device tree is the U-Boot build's `u-boot.dtb`, compiled using the configured custom `configs/genesys2/cv64a6_imafdc_sv39.dts`.

- Generated Buildroot .config lines 542–565 use Linux 7.1.10, `BR2_LINUX_KERNEL_USE_CUSTOM_CONFIG=y` and `BR2_LINUX_KERNEL_CUSTOM_CONFIG_FILE="../configs/genesys2/linux64_defconfig"`, with no fragments, and IMAGEGZ. `buildroot/linux/linux.mk:255,375–377,582` selects Image.gz, wires the base/fragment settings and installs the kernel image. The RISC-V kernel build produces `arch/riscv/boot/Image.gz`.
- Generated Buildroot .config lines 3890–3894 select full gzip CPIO from the Buildroot target tree. Lines 3936–3986 select U-Boot payload, build configuration and DTS. The deployed gzip CPIO is the sanitized derivative.
- Generated Buildroot .config lines 535–537 invoke `post_image.sh` after image generation. SDK `post_image.sh:17–36` substitutes RV64 addresses and image directory into `fitImage.its.template`, runs host mkimage, then Buildroot genimage with the board config. `configs/genesys2/genimage.cfg:1–25` creates GPT raw firmware and a 32 MiB FAT image containing the FIT. The experiment needs only Linux and a separate mkimage call. Reuse firmware, DTB, sanitized CPIO, host tools and cross-compiler.
- Supported package targets belong to Buildroot. From the SDK root the form is `make -C buildroot O="$build" BINARIES_DIR="$install" linux-menuconfig` or `linux-rebuild`, with initialized output and matching configuration. Kconfig edits affect the package .config initially. `linux-update-defconfig` writes the configured custom file, and Buildroot rejects that target when fragments are configured. Preserve the shared SDK defconfig and avoid these commands against baseline output. A package rebuild alone does not regenerate the experiment FIT. [Buildroot manual](https://buildroot.org/manual.html)

## 3. Minimal trace configuration

**Local source and artifact.** Baseline .config lines 119, 131, 213, 556, 2231, 2280 and 2312–2313 establish disabled taskstats, IKCONFIG, perf, modules, debugfs, schedstats and FTRACE with TRACING_SUPPORT already enabled. Baseline PREEMPT_LAZY and HZ=100 are preserved (lines 104–110 and 368–372).

The direct selectors are FTRACE and ENABLE_DEFAULT_TRACERS. The latter is available with !GENERIC_TRACER and selects TRACING without enabling function instrumentation. `kernel/trace/Kconfig:141–209,213–221,235–268,301–305,588–595` defines the dependencies. TRACING selects RING_BUFFER, STACKTRACE on this architecture, TRACEPOINTS, NOP_TRACER, BINARY_PRINTF, EVENT_TRACING, TRACE_CLOCK and NEED_TASKS_RCU. RING_BUFFER selects IRQ_WORK and TRACE_CLOCK. EVENT_TRACING selects CONTEXT_SWITCH_TRACER and GLOB. Check the effective secondary selections including RCU and defaults after Kconfig resolves them. The following is the proposed semantic diff, with transitive selections expected rather than captured from a rebuilt kernel.

```diff
-# CONFIG_FTRACE is not set
+CONFIG_FTRACE=y
+CONFIG_ENABLE_DEFAULT_TRACERS=y
+CONFIG_TRACING=y
+CONFIG_EVENT_TRACING=y
+CONFIG_TRACEPOINTS=y
+CONFIG_RING_BUFFER=y
+CONFIG_TRACE_CLOCK=y
+CONFIG_NOP_TRACER=y
+CONFIG_CONTEXT_SWITCH_TRACER=y
+CONFIG_BINARY_PRINTF=y
+CONFIG_NEED_TASKS_RCU=y
-CONFIG_LOCALVERSION=""
+CONFIG_LOCALVERSION="-quasar-trace"
-CONFIG_LOCALVERSION_AUTO=y
+# CONFIG_LOCALVERSION_AUTO is not set
```

Keep FUNCTION_TRACER, FUNCTION_GRAPH_TRACER, DYNAMIC_FTRACE, FTRACE_SYSCALLS, BOOTTIME_TRACING, PERF_EVENTS, DEBUG_FS, SCHEDSTATS and TASKSTATS disabled. Explicitly disable the deprecated debugfs automount switch. No changes proposed for architecture, ISA, MMU, scheduler, timers, HZ, boot arguments, devices, filesystems in use or userspace ABI. Kernel `fs/Makefile:120` ties tracefs to TRACING, and `fs/tracefs/inode.c:787–809` registers it. The event is declared at `include/trace/events/sched.h:220` and emitted at `kernel/sched/core.c:7193`. Instance creation and per-CPU stats are provided by the tracing core (`kernel/trace/trace.c:7485–7550,8669,8858`). [Linux event tracing](https://docs.kernel.org/trace/events.html) · [Tracefs instances and buffers](https://docs.kernel.org/trace/ftrace.html#instances)

Distinct release `7.1.10-quasar-trace` is preferable for operational identification. The baseline has CONFIG_MODULES disabled. Examination of all 486 sanitized CPIO records found no kernel modules, /lib/modules tree, boot payloads or default SSH private host keys. Reuse the CPIO unchanged and verify applications on-target. The suffix changes `uname -r`; verify the exact release and any startup hooks gated on it. Keep bootargs and ABI stable. Expected growth is small relative to a 6 MiB deployment margin, but there is no measured growth before DEMO-002B.

## 4. Proposed isolated build and FIT assembly

**For DEMO-002B approval only.** Prefer a fresh kernel directory and out-of-tree object directory on WSL ext4, using the verified baseline .config and cross-toolchain as inputs. The base source is the Buildroot-cached tar archive plus the exact Genesys II kernel patch recorded in the prepared baseline. `BR2_GLOBAL_PATCH_DIR="../patches/genesys2"` applies that patch even though `BR2_LINUX_KERNEL_PATCH` is empty. Compare the six patched files against the prepared baseline before compiling. Match the baseline arch/tool prefix and inspect the baseline .cmd flags. If a pristine tree differs materially, copy the prepared tree to an isolated directory and initialize a clean experimental source from that copy after reviewing the differences. Never use a cleanup target in baseline. The minimal fragment and generated effective .config and diff are retention artifacts. A fresh kernel rebuild avoids reusing absolute object paths. Incremental rebuilds are appropriate within the experimental directory after the first build. No new host dependencies are expected for noninteractive Kconfig plus the previously installed toolchain.

```sh
set -eu
SDK=/home/looile/quasar-cva6-sdk-267794d
BASE=$SDK/build64_genesys2
H=$BASE/host/bin
EXP=$(mktemp -d "$HOME/demo-002b.XXXXXX")
mkdir "$EXP/src" "$EXP/obj" "$EXP/fit" "$EXP/verify"
printf 'Experimental workspace %s\n' "$EXP"
archive=$SDK/buildroot/dl/linux/linux-7.1.10.tar.xz
printf '%s  %s\n' 67d2f4697a02f3bec98e744b1bdc307e920c24bb4e88b5ee97dc9a34e9aa9999 "$archive" | sha256sum -c -
tar -xJf "$archive" -C "$EXP/src" --strip-components=1
patch_file=$SDK/patches/genesys2/linux/0001-Incorporate-lowrisc-drivers-for-latest-kernel-releas.patch
printf '%s  %s\n' e8614b684a5d655488b28419a7c7cea419f432743b61c9299a4ae72020839a7d "$patch_file" | sha256sum -c -
patch -F0 -g0 -p1 --no-backup-if-mismatch -d "$EXP/src" -i "$patch_file"
for f in Kconfig Makefile lowrisc/Kconfig lowrisc/Makefile lowrisc/lowrisc_100MHz.c lowrisc/lowrisc_100MHz.h; do
  cmp "$EXP/src/drivers/net/ethernet/$f" "$BASE/build/linux-7.1.10/drivers/net/ethernet/$f"
done
cp "$BASE/build/linux-7.1.10/.config" "$EXP/baseline.config"
cp "$EXP/baseline.config" "$EXP/obj/.config"
"$EXP/src/scripts/config" --file "$EXP/obj/.config" \
  -e FTRACE -e ENABLE_DEFAULT_TRACERS -d TRACEFS_AUTOMOUNT_DEPRECATED \
  -d FUNCTION_TRACER -d FTRACE_SYSCALLS -d BOOTTIME_TRACING \
  --set-str LOCALVERSION -quasar-trace -d LOCALVERSION_AUTO
kernel_make() {
  make -C "$EXP/src" O="$EXP/obj" ARCH=riscv \
    CROSS_COMPILE="$H/riscv64-buildroot-linux-gnu-" "$@"
}
kernel_make olddefconfig
"$EXP/src/scripts/diffconfig" "$EXP/baseline.config" "$EXP/obj/.config" | tee "$EXP/config.diff"
kernel_make -s kernelrelease
```

Stop and review the actual diff, release, compiler tools and unmodified baseline hashes before issuing the approved build in the same shell. If a symbol or unrelated setting changes unexpectedly, resolve it in the isolated configuration first.

```sh
# Bash. Capture output and make exit status.
set -o pipefail
kernel_make -j8 Image.gz 2>&1 | tee "$EXP/kernel-build.log"
sha256sum "$EXP/obj/.config" "$EXP/obj/arch/riscv/boot/Image.gz"
gzip -t "$EXP/obj/arch/riscv/boot/Image.gz"
stat -c '%s %n' "$EXP"/obj/arch/riscv/boot/Image{,.gz}
```

Use at least 5 GiB headroom for clean kernel source, objects and packaging evidence. Previous Linux tree occupied about 1.9 GiB and reusable host tools 708 MiB. WSL reported 922 GiB ext4 free, about 14 GiB available RAM and 14 CPUs. Windows C: had 524 GiB free. Recheck both volumes because WSL storage expands on the host. Use eight jobs initially. Budget 20–60 minutes as a planning estimate for build and packaging review, then retain measured times. Reversion consists of discarding or archiving the isolated experiment after approval. Baseline requires no restoration.

**Packaging gate.** Set `DEPLOY` to a newly verified extraction of the approved ZIP `images/` directory. Verify the input CPIO and DTB hashes from the table above before copying. Never select the unsanitized SDK CPIO. Use the verified template, which sets default config `standard`, image nodes `kernel-1`, `fdt-1`, `ramdisk-1`, gzip kernel and 0x80200000 load/entry, uncompressed DTB and unchanged CPIO component properties. Use a path without characters significant to sed for EXP.

```sh
cp "$EXP/obj/arch/riscv/boot/Image.gz" "$EXP/fit/Image.gz"
cp "$DEPLOY/u-boot.dtb" "$DEPLOY/rootfs.cpio.gz" "$EXP/fit/"
sed -e 's/%IMAGE_NAME%/CV64A6Linux/' \
    -e 's/%KERNEL_LOAD_ADDRESS%/0x80200000/' \
    -e 's/%KERNEL_ENTRY_ADDRESS%/0x80200000/' \
    -e "s|%BINARIES_DIR%|$EXP/fit|" \
    "$SDK/fitImage.its.template" > "$EXP/fit/tracing.its"
ITB=$EXP/fit/fitImage-tracing.itb
"$H/mkimage" -f "$EXP/fit/tracing.its" "$ITB"
"$H/dumpimage" -l "$ITB" | tee "$EXP/fit-list.txt"
for n in 0 1 2; do
  "$H/dumpimage" -T flat_dt -p "$n" -o "$EXP/verify/$n" "$ITB"
done
cmp "$EXP/verify/0" "$EXP/fit/Image.gz"
cmp "$EXP/verify/1" "$DEPLOY/u-boot.dtb"
cmp "$EXP/verify/2" "$DEPLOY/rootfs.cpio.gz"
sha256sum "$EXP"/verify/[012] "$ITB"
"$H/fdtget" "$ITB" /configurations default
for prop in load entry; do
  "$H/fdtget" -t x "$ITB" /images/kernel-1 "$prop"
done
stat -c '%s %n' "$ITB"
```

Check component SHA-256 against stored FIT hash values, compression, type/arch/OS, config links and both addresses against the approved FIT. Compare full extraction bytes and record final SHA-256 and uncompressed kernel extent. Kernel inflate ceiling in the built U-Boot config is 64 MiB (`CONFIG_SYS_BOOTM_LEN`). Offline, the existing host dumpimage 2026.04 listed and extracted all three approved FIT components. Extracted kernel and DTB matched the standalone files byte for byte, and all three hashes matched the ZIP manifest. FIT hashes establish integrity against the encoded digests. Authenticated secure boot requires a separate signature trust chain. Leave original FIT untouched and do not run post_image.sh or genimage.

## 5. FAT capacity and U-Boot selection

**Offline artifact.** Parsed the FAT16 BPB and both identical FAT tables, followed the original physical allocation chain inside the *image* and compared it with the standalone original FIT. Partition 1 LBA 34–5085, 2,586,624 bytes. Partition 2 LBA 5086–70621, 33,554,432 bytes. FAT has 512-byte sectors, four sectors per cluster, four reserved sectors, two 64-sector FATs and a 512-entry root directory. Data starts at sector 164. Of 16,343 usable clusters, 6,581 are allocated to the original FIT and 9,762 are free, or **19,992,576 bytes**. There is room for the experimental filename's long-name entries. At equal FIT size, **6,514,688 bytes** remain. Use a conservative offline cap of **18,944,000 bytes** (1,048,576 bytes reserve) and tighten it to actual free space minus that reserve, rounded down to a cluster. Also verify free root directory entries. Confirm actual size before copy. If physical capacity or backup gates fail, preserve the card and seek approval for a second card or retain the validated presentation.

**Physical history.** The 3.6 GiB card's GPT backup LBA and CRC differ from the generated 36,175,872-byte image. Its reported two partition ranges and booted FIT digests agree. Free space beyond partition 2 does not increase FAT capacity. Verify on the actual card. [GPT and boot evidence](boot-validation.md#2026-12-11--boot-001b2-first-linux-to-shell)

**Locally derived U-Boot path.** `build64_genesys2/build/uboot-2026.04/.config:64–65,247–250,298–301,321–322,439,469,542,657,718–728,738–739` shows FIT support, the five-second non-keyed autoboot, bootcmd, `0x90000000` load buffer, MMC/FAT/iminfo/bootm, default boot filename and ENV_IS_NOWHERE. On an approved boot, press a key at U-Boot's autoboot prompt after the ROM has handed off. Inspect actual output before proceeding, keeping environment values transient.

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

Execute one command at a time. Require successful `fatload`, exact byte count and successful image inspection before bootm. Check all component hash results during boot. Proposed maximum FIT region ends at `0x91211000` for the stated cap, within DTS RAM `[0x80000000,0xc0000000)` (`configs/genesys2/cv64a6_imafdc_sv39.dts:37–39`), separately from the kernel even when inflated to 64 MiB at `0x80200000` and separately from the firmware region observed at RAM base. Verify live reservations/relocation with bdinfo and compare against known-good log. Baseline Image is 13,279,232 bytes. U-Boot chooses DTB and ramdisk relocation at boot, so inspect the output and abort on conflict. The subsequent physical run verified this alternate FIT selection. [Stage B](demo-002d-validation.md#stage-b--experimental-boot-and-initial-runtime-verification) Leave default filename and bootcmd intact. CPU RESET followed by an uninterrupted autoboot should load original FIT per configuration and prior repeat observation. DEMO-002D confirmed this behavior after CPU RESET. Cold-boot repeatability remains separate. [U-Boot FIT syntax](https://docs.u-boot.org/en/latest/usage/cmd/bootm.html)
## 6. WORK COMPUTER backup, deployment and rollback

These are proposed steps for DEMO-002C/D under separate approval. Keep Ethernet disconnected. Use an approved Linux workstation or approved imaging environment with genuine whole-device access. Windows partition inspection is useful but a drive-letter copy is incomplete. Keep all physical backup data, readback and raw logs on protected work-computer storage.

1. **A · Baseline.** Record operator-confirmed SHA3 v3 configuration and known bitstream provenance limits, CPU 0, Linux release and current boot transcript. Confirm autonomous baseline boot and verify existing ELF packages. Sync and quiesce Linux, then use the approved board power/card-removal procedure. The prior repeat was a CPU RESET, so plan how the known configuration will be retained or restored if this operation requires power-off.
2. **C · Identify for backup.** With automount disabled or all card partitions unmounted, compare device lists before/after insertion. Use `lsblk -b -o NAME,PATH,SIZE,MODEL,SERIAL,TRAN,TYPE,FSTYPE,MOUNTPOINTS`, reader model and actual card size. Resolve an unambiguous device path then inspect `sudo fdisk -l "$DEV"`, `sudo blockdev --getsize64 "$DEV"` and `sudo blockdev --getss "$DEV"`. Record both partition ranges and GPT identity. Use the full card device, with both partitions unmounted and source made OS read-only if supported.
3. **C · Full verified backup.** Set `BACKUP` to a new file on authorized protected storage with sufficient space for the full card, including backup GPT. Double-check DEV and BACKUP. Run `sudo dd if="$DEV" of="$BACKUP" bs=4M iflag=fullblock oflag=excl status=progress conv=fsync`. Fail on any read errors. Verify `stat -c %s "$BACKUP"` equals `blockdev --getsize64`; save SHA-256 and compare a second full read via `sudo cmp "$DEV" "$BACKUP"`. Record exit status and restrict access to backup and evidence. The generated sdcard.img has different GPT metadata and cannot substitute for this backup.
4. **C · Read-only FAT check.** Resolve partition 2 from the verified device list. Mount only that partition read-only, verify `fitImage.itb` SHA-256, list all root entries, and check free bytes with `df -B1`. Check FAT health using an approved read-only check while unmounted if available. Stop for discrepancies, dirty filesystem, insufficient space or pre-existing experimental filename. Record the physical original FIT hash and free bytes. Retain the original and compare its hash again after copy.
5. **C · Add only the experiment.** After the write gate, mount verified partition 2 read/write, verify source experimental FIT hash and actual space, then copy only `fitImage-tracing.itb` without replacing an existing file. Sync, unmount and re-mount read-only to verify both FIT hashes and file sizes from a fresh mount. Verify GPT and raw partition range/contents against backup where practical (compare exactly the same byte ranges). Unmount and use the approved safe eject/card reinsertion procedure. Leave partition 1, GPT and original filename intact.
6. **D · Experimental boot.** Execute §5 manual selection. Record kernel release `7.1.10-quasar-trace`, root shell, CPU 0, bootargs, available RAM, device enumeration and UART continuity. Run verified APP-001B, DEMO-001C and DEMO-001P under authorization. Check functional results, successful exit, reaping and retained jobs zero. Record perturbed timing separately. Verify trace availability and capture as below. Stop tracing and verify instance cleanup.
7. **D · Rollback.** CPU RESET, leave U-Boot countdown alone and confirm original FIT and Linux 7.1.10 boot automatically. Verify original FIT hash again when practical. If the card is unbootable, stop and obtain separate restore authorization. Reidentify the same full card and exact size, unmount all partitions, verify BACKUP SHA-256 again. Only then restore the full verified image with `sudo dd if="$BACKUP" of="$DEV" bs=4M iflag=fullblock status=progress conv=fsync`, re-read with `sudo cmp "$DEV" "$BACKUP"`, inspect GPT/FAT, eject and retest original boot. This restore overwrites the entire chosen device.

## 7. Proposed scheduler capture and acceptance

Mount tracefs only on the experimental boot if registered and unmounted, using `mount -t tracefs nodev /sys/kernel/tracing` as root. Confirm actual kernel release, CPU online value, sched_switch, instance support and free RAM first. BusyBox 1.38.0 generated .config enables ash, Bash-compat options, SHA256SUM, MKTEMP, AWK, GREP, SED and MOUNT. This snippet uses shell trap 0, a per-instance monotonic clock, a bounded per-CPU buffer and no pipeline around the actual demo. The proposed 1 MiB per CPU is an initial short-capture size, adjusted only after checking record coverage and loss. In `trace.c:7485–7550`, overrun, commit overrun and dropped events are separate metrics. Keep overwrite disabled to detect insufficient capacity. Tracing adds overhead, and an IRQ may run while a worker remains the scheduled task.

Before running, bind `FIT_SHA` and `CONFIG_SHA` in the shell from the independently verified experimental artifact/config manifest. The FIT identity is supplied by the verified boot record. Kernel release alone cannot measure that hash. Keep the same invocation's verified UART boot record on the work computer.

```sh
(
  set -eu
  umask 077
  DEMO=/tmp/demo-001p.REPLACE_ME/demo001
  ROOT=/sys/kernel/tracing
  ELF_SHA=5b0e0e9298f03d4555fc75f4b0b5f9e10c8b9ac2197ff897a957a771b9ae4825
  test "$(uname -r)" = 7.1.10-quasar-trace
  test "$(cat /sys/devices/system/cpu/online)" = 0
  test -d "$ROOT/instances"
  test -x "$DEMO"
  for digest in "${FIT_SHA:?set from verified FIT manifest}" "${CONFIG_SHA:?set from build manifest}"; do
    printf '%s\n' "$digest" | grep -Eq '^[0-9a-f]{64}$'
  done
  printf '%s  %s\n' "$ELF_SHA" "$DEMO" | sha256sum -c -
  OUT=$(mktemp -d /tmp/demo002-sched.XXXXXX)
  printf 'Evidence directory %s\n' "$OUT"
  T=$ROOT/instances/${OUT##*/}
  mkdir "$T"
  cleanup() {
    saved=$?
    trap - 0
    if ! { printf '0\n' > "$T/tracing_on" && rmdir "$T"; }; then
      printf 'Inspect and remove tracing instance %s\n' "$T" >&2
      if test "$saved" -eq 0; then saved=1; fi
    fi
    exit "$saved"
  }
  trap cleanup 0
  trap 'exit 130' INT
  trap 'exit 143' TERM
  echo 0 > "$T/tracing_on"
  echo mono > "$T/trace_clock"
  grep -Fq "[mono]" "$T/trace_clock"
  echo 1024 > "$T/buffer_size_kb"
  echo 0 > "$T/options/overwrite"
  echo 1 > "$T/options/context-info"
  echo 1 > "$T/events/sched/sched_switch/enable"
  cat "$T/events/sched/sched_switch/format" > "$OUT/sched-switch-format.txt"
  {
    uname -a
    date -u
    cat /proc/sys/kernel/random/boot_id /proc/cmdline
    printf 'online_cpu=0\nclock='
    cat "$T/trace_clock"
    printf 'buffer_kib_per_cpu='
    cat "$T/buffer_size_kb"
    printf 'overwrite='
    cat "$T/options/overwrite"
    printf 'fit_sha256=%s\nconfig_sha256=%s\nelf_sha256=%s\n' "$FIT_SHA" "$CONFIG_SHA" "$ELF_SHA"
    printf 'command=%s --present --duration 8 --sample 2\n' "$DEMO"
  } > "$OUT/run-manifest.txt"
  echo 1 > "$T/tracing_on"
  echo DEMO002_BEGIN > "$T/trace_marker"
  rc=0
  "$DEMO" --present --duration 8 --sample 2 > "$OUT/demo.log" 2>&1 || rc=$?
  printf 'DEMO002_END exit=%s\n' "$rc" > "$T/trace_marker"
  echo 0 > "$T/tracing_on"
  echo 0 > "$T/events/sched/sched_switch/enable"
  cat "$T/trace" > "$OUT/sched-switch.txt"
  cat "$T/per_cpu/cpu0/stats" > "$OUT/trace-stats.txt"
  printf 'demo_exit=%s\n' "$rc" >> "$OUT/run-manifest.txt"
  check=pass
  grep -E 'worker_tids=[1-9][0-9]*,[1-9][0-9]*' "$OUT/demo.log" >> "$OUT/run-manifest.txt" || check=fail
  for marker in DEMO002_BEGIN DEMO002_END sched_switch:; do
    grep -q "$marker" "$OUT/sched-switch.txt" || check=fail
  done
  awk -F: '$1 ~ /^(overrun|commit overrun|dropped events)$/ {
    if ($2 !~ /^[[:space:]]*0[[:space:]]*$/) bad=1
    count++
  } END { exit (bad || count != 3) }' "$OUT/trace-stats.txt" || check=fail
  printf 'capture_precheck=%s\n' "$check" >> "$OUT/run-manifest.txt"
  (cd "$OUT"; sha256sum demo.log sched-switch.txt trace-stats.txt sched-switch-format.txt run-manifest.txt > SHA256SUMS)
  if test "$rc" -ne 0; then exit "$rc"; fi
  test "$check" = pass
)
```

Before import, verify those hashes, actual program success markers and distinct positive TIDs from the same run. Require a nonempty contiguous CPU 0 switch series, both begin/end markers, zero loss counters, matching trace entries-in-buffer/entries-written counts when available, and both workers observed switching in and out. Match every next_pid to the following prev_pid within the selected CPU, retaining comm fields, prev_state and idle PID 0. Parse timestamp as fixed-point seconds and preserve display precision. Reject malformed switch rows, unexplained discontinuities, backwards times and duplicates that prevent a trustworthy chain. Equal displayed times can reflect rounding. Retain original order, flag zero-resolution intervals and avoid claiming a duration for those intervals. Events before first complete pair and after last complete pair are partial boundaries. Preserve trace format and stats as audit inputs. Keep raw evidence local.

## 8. Dashboard integration and stage gates

**Before DEMO-002E.** `tools/demo-dashboard/web/app.js` renders the synthetic execution-order table only for synthetic input. `web/replay.mjs` and `server.py` currently step through typed UART records and have no scheduler-trace import. UART snapshots, CPU time and aggregate switches are still valid live measurements. The documented fixture contains historical measurements, and synthetic fixtures remain explicitly labelled.

**Design.** A separate local import should verify the manifest and require an accepted trace plus matching DEMO-001P run log and two TIDs. Convert consecutive transitions for CPU 0 into intervals [timestamp of switch-in, timestamp of next switch], carrying CPU, both PIDs/comms, prev_state and source records. Include idle and other tasks in neutral colors. Use Worker A/B by same-run TID in the existing blue/teal, zoom with µs/ms scales and expose switch details and optional expandable event table. Show run identity, kernel/FIT, CPU, loss/completeness and clipped boundaries. Label the time as scheduled intervals, which can include interrupts. Reject corrupt input or expose clearly identified gaps for diagnostic review only. Never present invalid spans as genuine complete evidence.

Keep IPC and worker-progress controls. In recorded-trace mode, stage navigation and Next observation can reveal recorded switches within the selected span, with pause/resume and playback rates operating on the presentation clock. Keep relative scheduler time separate from UART replay unless same-run synchronization markers establish a shared mapping. Fullscreen remains a browser feature. Main display labels distinguish recorded physical scheduler trace, live UART and documented/synthetic sources. At 115200 8N1 the line-rate upper bound is about 11.5 kB/s before protocol overhead. Sustained live text trace, clock synchronization, loss, buffering, source overload and capture perturbation would need a separately scoped design. Prefer an offline accepted trace for the presentation.

| Stage | Approval and acceptance gate |
| --- | --- |
| DEMO-002A | Offline plan only. Reviewed baseline and firmware, FAT, traces and proposed operations. |
| DEMO-002B | Explicit kernel build approval. Confirm isolated config/diff, artifact verification, fit size and unchanged baseline. |
| DEMO-002C | Separate workplace physical backup/write approval. Read-only capacity and original FIT confirmed, verified full physical backup, second file only, hash recheck and GPT/raw comparison. |
| DEMO-002D | Physical validation record covers experimental shell, application regressions, accepted scheduler evidence and original autoboot recovery. [Evidence](demo-002d-validation.md) |
| DEMO-002E | Offline import and browser QA passed. Rehearsal on the presentation display awaits separate authorization. [Validation](demo-002e-validation.md) |

Planning estimate after approval is half to one day for isolated build/FIT and review, one day for the card backup and boot window, and one to two days for physical validation, capture and rollback. DEMO-002E completed the offline import and browser checks. The corrected R2 physical UART retest passed, including the recorded scheduler handoff. Projector readability remains deferred. [R2 validation](demo-002e-r2-validation.md) [Integration evidence](demo-002e-validation.md) Reassess if card access, trace loss, boot or resource gates fail. Retain the validated DEMO-001P.2 and DEMO-001C presentation fallbacks. Secure boot remains a separate milestone.

## 9. Manual and synchronization scope

Appendix D §D.10 records the operator's tracing preflight. Reviewed §§9.2, 9.6, 9.8–9.9 and §12.6 (Boot Logs and Evidence), plus Appendix E. The DEMO-002D manual source documents dual-FIT selection and rollback in Chapter 9, evidence acceptance in §12.6, physical results in Appendix D §D.10, and presentation use in Appendix E. The work-computer build environment is unavailable. A later personal-computer review compiled 77 A4 pages and inspected affected pages. The follow-up is included in the approved DEMO-002E baseline. [DEMO-002D manual QA](demo-002d-validation.md#personal-computer-source-reconciliation-and-pdf-qa)

An isolated review of committed manual source at `ae8cfe2` plus Appendix D §D.10 built with XeLaTeX, latexmk and Biber. It excluded pre-existing local overlays to Chapter 12 and Appendix E. The 74-page A4 PDF is `build/demo-002a/manual-review/manual/build/main.pdf`, SHA-256 `c3e40431238ffb569508a7e0966c61917db1967a09d16940561461ab68727093`. Final logs contain no unresolved citations/references, missing glyphs or overfull boxes. All four documented shell blocks passed `sh -n` checks. Intermediate bibliography rerun resolved. Visually inspected PDF pages 72–74, including the new text and Appendix E transition. No clipping or layout regression was observed there. Keep chapter and appendix structures and learning status. The proposed audit commit would contain this plan, engineering progress, scoped chat-handoff changes and the Appendix D addition. The chat handoff already had unrelated local edits, so isolate the audit hunk at any later approved commit.
