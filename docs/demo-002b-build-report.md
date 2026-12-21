# DEMO-002B — Isolated tracing kernel and FIT build

**2026-12-16 SGT Â· Personal computer Â· Offline engineering record.** The active SHA3 v3 board was previously observed running baseline Linux 7.1.10 on CPU 0 with no tracefs registration. DEMO-002B is the separately authorized software build. The physical card, UART, FPGA and board were outside this activity.

## Inputs and preservation

Local Git HEAD, fetched origin/main and independently queried live origin/main agreed at `ae8cfe24c4a2f12cb56821a84b6f1cb8635acdfd`. Existing DEMO-002A and unrelated working-tree modifications were preserved. SDK `/home/looile/quasar-cva6-sdk-267794d` was at `267794dfa2e217461719511297f6a57a4e7eb939`. Buildroot was at `72d9d4fa636a371ef9eb99c92a735ce9f6d829d5`. Both SDK Git worktrees passed the clean-state check.

- Approved ZIP `BOOT-001-deployment.zip`, SHA-256 `1bd20ec48e2481c1a3bfe7f01745de9bce32707b47da969bf19ae048879a1edd`. Verified all 40 member checksums and compared available local extracted images against their ZIP members. Independently decoded both UART chunk sets and verified the ELF and chunk-list SHA-256 values.
- Linux release archive `buildroot/dl/linux/linux-7.1.10.tar.xz`, SHA-256 `67d2f4697a02f3bec98e744b1bdc307e920c24bb4e88b5ee97dc9a34e9aa9999`. The exact SDK patch is `patches/genesys2/linux/0001-Incorporate-lowrisc-drivers-for-latest-kernel-releas.patch`, SHA-256 `e8614b684a5d655488b28419a7c7cea419f432743b61c9299a4ae72020839a7d`. Applied with `patch -F0 -g0 -p1 --no-backup-if-mismatch` in the isolated source. All six touched files matched the prepared baseline source byte for byte.
- Baseline kernel .config SHA-256 `afd55933964bff4a9ccf6dd1aa519d83f0008fffaae119d8712b416e4b5bd3fb`. Verified toolchain is the Buildroot GCC 14.4.0 wrapper, target `riscv64-buildroot-linux-gnu`, matching the compiler recorded in the baseline `init/.main.o.cmd`.
- Before-build records `build/demo-002b/baseline-before.json` and `sdk-before.sha256` cover ZIP and package hashes, baseline generated Buildroot/Linux configs, board defconfigs, FIT template, baseline Image/Image.gz/vmlinux and all original SDK install outputs. The original sanitized CPIO was sourced from the verified deployment ZIP only.

## Effective Kconfig and exact build command

The isolated source and objects live under `/home/looile/demo-002b.neuyew/{src,obj}` on Ubuntu 24.04 WSL ext4. Available at preflight were approximately 922 GiB WSL space, 524 GiB Windows space, 14 GiB RAM and 14 logical CPUs. Build used eight jobs, `PATH=/usr/bin:/bin`, `LC_ALL=C`, `TZ=Asia/Singapore` and umask 022. The scripts and inspection artifacts are stored locally under `build/demo-002b/`.

Started from the verified baseline .config copy. Used `scripts/config` with the following final request, followed by `olddefconfig`. Kconfig's first pass additionally selected EPROBE_EVENTS, DYNAMIC_EVENTS and PROBE_EVENTS. Local `kernel/trace/Kconfig:839–865` shows EPROBE_EVENTS defaults to y and selects the latter two, so a second pass explicitly turned it off. No experimental kernel was compiled until the second diff was reviewed. All newly visible tracer, instrumentation and network-monitor options other than the static event facility remained disabled. Kernel RCU selections are expected from trace infrastructure, with `NEED_TASKS_RCU` selected by TRACING and `kernel/rcu/Kconfig` resolving its internal dependencies. Baseline IRQ_WORK and STACKTRACE were already enabled. Architecture, ISA, UP mode, lazy preemption, HZ=100, memory, device drivers and baseline filesystem settings were retained.

```sh
EXP=/home/looile/demo-002b.neuyew
H=/home/looile/quasar-cva6-sdk-267794d/build64_genesys2/host/bin
"$EXP/src/scripts/config" --file "$EXP/obj/.config" \
  -e FTRACE -e ENABLE_DEFAULT_TRACERS -d TRACEFS_AUTOMOUNT_DEPRECATED \
  -d FUNCTION_TRACER -d FTRACE_SYSCALLS -d BOOTTIME_TRACING \
  --set-str LOCALVERSION -quasar-trace -d LOCALVERSION_AUTO
make -C "$EXP/src" O="$EXP/obj" ARCH=riscv CROSS_COMPILE="$H/riscv64-buildroot-linux-gnu-" olddefconfig
"$EXP/src/scripts/config" --file "$EXP/obj/.config" -d EPROBE_EVENTS
make -C "$EXP/src" O="$EXP/obj" ARCH=riscv CROSS_COMPILE="$H/riscv64-buildroot-linux-gnu-" olddefconfig
make -C "$EXP/src" O="$EXP/obj" ARCH=riscv CROSS_COMPILE="$H/riscv64-buildroot-linux-gnu-" -s kernelrelease
make -C "$EXP/src" O="$EXP/obj" ARCH=riscv CROSS_COMPILE="$H/riscv64-buildroot-linux-gnu-" -j8 Image.gz
```

Complete effective symbol diff from the kernel's own `scripts/diffconfig`.

```text
 FTRACE n -> y
 LOCALVERSION "" -> "-quasar-trace"
 LOCALVERSION_AUTO y -> n
+BINARY_PRINTF y
+BLK_DEV_IO_TRACE n
+BOOTTIME_TRACING n
+BRANCH_PROFILE_NONE y
+CONTEXT_SWITCH_TRACER y
+ENABLE_DEFAULT_TRACERS y
+EPROBE_EVENTS n
+EVENT_TRACING y
+FTRACE_SYSCALLS n
+FUNCTION_TRACER n
+GLOB y
+HIST_TRIGGERS n
+HWLAT_TRACER n
+IRQSOFF_TRACER n
+NEED_TASKS_RCU y
+NET_DROP_MONITOR n
+NOP_TRACER y
+OSNOISE_TRACER n
+PREEMPT_TRACER n
+PROFILE_ALL_BRANCHES n
+PROFILE_ANNOTATED_BRANCHES n
+RCU_NEED_SEGCBLIST y
+RING_BUFFER y
+RING_BUFFER_BENCHMARK n
+RING_BUFFER_STARTUP_TEST n
+RING_BUFFER_VALIDATE_TIME_DELTAS n
+RV n
+SCHED_TRACER n
+STACK_TRACER n
+SYNTH_EVENTS n
+TASKS_RCU y
+TASKS_RCU_GENERIC y
+TASKS_TRACE_RCU y
+TIMERLAT_TRACER n
+TRACEFS_AUTOMOUNT_DEPRECATED n
+TRACEPOINTS y
+TRACEPOINT_BENCHMARK n
+TRACER_SNAPSHOT n
+TRACE_CLOCK y
+TRACE_EVAL_MAP_FILE n
+TRACE_EVENT_INJECT n
+TRACE_REMOTE_TEST n
+TRACING y
+USER_EVENTS n
```

## Build and FIT verification — offline PASS

The kernel command started at **12:37:12 SGT** and ended at **12:41:12 SGT**, **240 s**, exit **0**. The build log contains zero compiler warning/error matches. The effective .config retained its pre-build hash. The generated release is `7.1.10-quasar-trace`. Cross readelf reported ELF64 little-endian RISC-V executable with linked virtual entry `0xffffffff80000000`. The raw Image header has a 2 MiB text offset and an effective memory extent of 16,044,032 bytes. Linked symbols include `event_sched_switch`, `__tracepoint_sched_switch`, `tracefs_init`, `tracefs_create_instance_dir`, `__ring_buffer_alloc` and `tracing_stats_read`. The first verification helper searched for the ring-buffer macro name. Inspection confirmed that the macro expands to the compiled `__ring_buffer_alloc`. The check resumed on the same built kernel and same FIT. Runtime tracefs registration and event capture are pending.

| Artifact | Bytes | SHA-256 |
| --- | ---: | --- |
| Effective .config | 57,776 | `0b4880cd96cb9d056fd21ac78a5b926b7334a0c88a4f2b6b4aa71d5249b1ff34` |
| vmlinux | 10,674,152 | `dd9aec57dfd68f32a479b59d566f83d53fa83d717bd7446137519a700d3642f1` |
| System.map | 1,469,772 | `ed9e207aeb5585e1227a0796ed94fbf6371a6ec5b765d8fdf714089437cf11eb` |
| Experimental Image | 15,740,928 | `89e2411b6c3834ad904972df8c68197b9bbd4f4b3fab48113ce01d4ea06db7f9` |
| Experimental Image.gz | 3,616,790 | `391f23066182c3107da43b9cc74d49f3f2f6094ad00f9434f058038938886d81` |
| fitImage-tracing.itb | 13,825,256 | `97b27b1dc16cd2122084bdf3574deff72998fe0abf0f7a89d2b30b7dfbb2acb2` |
| Approved fitImage.itb | 13,476,736 | `a3e1f1a84e530b3c08df9e5177dc7be0a443bd9a21f3435fe136d97677de6b88` |
| Approved DTB | 7,461 | `74710a712572303f1c40514732b3f36c45ce1c732ee7e8c94ab159274ed8fcbe` |
| Approved sanitized CPIO | 10,199,717 | `a85956dbb0cdfb06236a14afd35ce2839f62ae400b0b0ebe39fba989f0295e31` |

The original Image was 13,279,232 bytes. The raw experimental Image adds 2,461,696 bytes. The compressed kernel grew from 3,268,271 to 3,616,790 bytes, and the FIT grew by 348,520 bytes. Original compressed kernel SHA-256 is `be67b12f4b2b95ebc011f9739f42d5ae2e8361a30f407e251eec24c1396fec99`.

Packaging used existing SDK tools `mkimage` and `dumpimage` 2026.04. With the working directories and tool prefix above, the exact commands are captured in locally retained `build/demo-002b/package.sh`. They substituted `CV64A6Linux`, both addresses `0x80200000`, and the isolated fit directory into the existing template, then ran `"$H/mkimage" -f "$EXP/fit/tracing.its" "$EXP/fit/fitImage-tracing.itb"`. Using `dumpimage -T flat_dt -p 0..2` individually, `cmp` matched the extracted components to the new standalone kernel and the exact approved DTB and sanitized initramfs. All stored SHA-256 component digests independently matched. Recursive FIT property and child-list comparison of root, images, hashes and configuration confirmed the original naming, `standard` selector, types, architecture, OS, compression attributes and addresses. Only payload, stored digests and timestamps were allowed to vary. Gzip verified, and the decompressed kernel exactly matched the raw Image. CPIO inspection covered 486 records and found no private-key headers, sensitive key filenames or populated password fields. The shortlist is a scoped check of the proposed transfer data. FIT hashes check component integrity. The project secure-boot milestone remains separate.

## Disposable FAT and memory placement

Copied the verified original FAT to a disposable file, added the experimental FIT using SDK mtools 4.0.48, listed both long filenames, read both files back with mcopy and compared their bytes against the respective originals. SDK fsck.fat 4.2 in read-only mode exited zero. An independent FAT16 parser verified both FAT tables, root and long-name entries, both cluster chains and data, and accounted for all allocated clusters.

| Quantity | Bytes |
| --- | ---: |
| Offline FAT partition | 33,554,432 |
| Pre-copy free | 19,992,576 |
| Experimental FIT cap | 18,944,000 |
| Experimental allocation, 6,751 Ã— 2,048 bytes | 13,826,048 |
| Post-copy free, 3,011 Ã— 2,048 bytes | **6,166,528** |

The disposable FAT SHA-256 is `4b42e5c80684e33db7c25ca23200c18e9210c76876af934ff833f271730804d3`. The original FAT SHA-256 remains `759b073bdcff288cd660ed2fd79b90703a492dce5eb297363f946fb888fab1a4`. This checks coexistence offline. The physical 3.6 GiB card's prior GPT difference remains open and its actual FAT free space requires measurement.

The actual FIT loaded at the configured buffer would occupy `[0x90000000,0x90d2f4e8)`. The Linux destination and header extent occupy `[0x80200000,0x8114d000)`, including the kernel's reserved extent. Both fit in the configured 1 GiB DRAM and the inflated image is below U-Boot's 64 MiB limit. These static ranges are disjoint. Live firmware reservations and relocated DTB/initramfs still require U-Boot checks. `cmd/bootm.c:327–335` in the pinned U-Boot performs the FIT-format and per-image checks for iminfo. Generated U-Boot .config confirms `mmc 0:2`, `CONFIG_SYS_LOAD_ADDR=0x90000000`, default `fitImage.itb`, five-second autoboot, `CONFIG_CMD_IMI=y`, `CONFIG_CMD_BOOTM=y`, and ENV_IS_NOWHERE.

## Original baseline after build

The second ZIP validation again passed all 40 manifest entries. Compared the same SDK hashes with `sha256sum -c build/demo-002b/sdk-before.sha256` from the SDK root using the full manifest path and all 22 listed inputs/outputs passed. The before/after Windows baseline JSON records matched byte for byte. Both SDK source worktrees remained clean. Approved SD image, boot.vfat, original FIT, kernel, DTB, sanitized initramfs and raw firmware passed. The unmodified original SDK output set was independently checked, including the untouched original SDK initramfs. Both demo ELF hashes reconstructed to `a52f4f1b819997abf367a963c9a2a2b641dbbdc87cdd767d62e3ad57af7bf2ee` (65 chunks) and `5b0e0e9298f03d4555fc75f4b0b5f9e10c8b9ac2197ff897a957a771b9ae4825` (94 chunks). Both UART list digests also matched the recorded manifests. See exact before and after hash lists under `build/demo-002b/`.

## Transfer proposal

The six verified members total **13,891,602 bytes**. The local canonical archive `build/demo-002b/DEMO-002B-tracing-FIT.zip` is **13,776,690 bytes**, SHA-256 `55500d61b674a92cb871687c9b08848cc0be88d199dec6c869c035fa0b31637f`. Its member list, lengths, CRCs and SHA-256 hashes were read back and matched the local manifest. The single ZIP is the proposed Git artifact, potentially at `deployments/demo-002b/DEMO-002B-tracing-FIT.zip` after approval. This keeps manifest bytes stable across Windows Git line-ending settings. Extracted copies, raw logs, build trees, the disposable FAT, original deployment artifacts and physical evidence are excluded from transfer. The local build path is ignored, and nothing was staged or transferred.

| Archive member | Bytes | SHA-256 |
| --- | ---: | --- |
| README.md | 4,596 | `f3214869c1f7041ed3028183f0404b64218b304bc9947b9f772dfa87b28572b0` |
| SHA256SUMS.txt | 416 | `a76f70e7d23c1cb0c037a66f74077baf3c1919d8c5f8e1b630ff45e63643810a` |
| build-provenance.json | 2,628 | `60ed996ea149d050fc0b4d1dff540854dfe9d6fe900abbe614a65529f7ea43d5` |
| fitImage-tracing.itb | 13,825,256 | `97b27b1dc16cd2122084bdf3574deff72998fe0abf0f7a89d2b30b7dfbb2acb2` |
| kernel-config.diff | 930 | `e49a0cd04b35c1c481fbe2767a1a0d1b59ca0490af246af731775745a53239e4` |
| kernel.config | 57,776 | `0b4880cd96cb9d056fd21ac78a5b926b7334a0c88a4f2b6b4aa71d5249b1ff34` |

## Original operator planning record

The personal-computer deployment subsequently passed. Use the [current work-computer runbook](demo-002c-deployment.md#demo-002d-work-computer-runbook) for DEMO-002D. The steps below retain the DEMO-002B proposal for history.

1. **After DEMO-002C approval**, verify the ZIP hash above independently, extract into a fresh local folder and run `sha256sum -c SHA256SUMS.txt`. Confirm board baseline and safe Linux quiescence before handling the card. Keep Ethernet disconnected.
2. Select the actual whole card by before/after inspection with `lsblk -b`, capacity and card/reader identifiers. Record read-only `fdisk -l`, sector size and `blockdev --getsize64`. Unmount partitions and make a full physical backup to protected work-computer storage. Verify device byte length, SHA-256 and an independent whole-card read comparison with `sudo cmp "$DEV" "$BACKUP"`. The short generated SD image is not equivalent to this physical backup.
3. Mount confirmed partition 2 read-only. Verify original FIT SHA-256 against the approved FIT above, check FAT integrity and measure actual FAT free space. Require at least 13,826,048 bytes (on matching geometry) plus 1,048,576 bytes reserve, and room for the FAT long filename. For different geometry, round the experimental size up to an actual cluster before adding reserve. If any backup, identity, hash or capacity gate fails, stop with the baseline intact.
4. After the approved write gate, add only `fitImage-tracing.itb` to partition 2. Sync, unmount, remount read-only, then verify both file hashes. Compare the raw firmware partition and GPT bytes to the physical backup. Eject safely. Exact guarded backup, write checks and restoration steps accompany the archive in README.md and appear in [the tracing plan](demo-002-tracing-plan.md#6-work-computer-backup-deployment-and-rollback).
5. **After separate DEMO-002D approval**, interrupt the U-Boot countdown and verify `printenv bootcmd bootfile loadaddr bootdelay verify bootm_low bootm_size`, `bdinfo`, `mmc list`, `mmc dev 0`, `mmc info`, and `fatls mmc 0:2` against the intended card. Run `fatload mmc 0:2 0x90000000 fitImage-tracing.itb`; require a successful read of exactly 13,825,256 bytes. Run `iminfo 0x90000000`, then `setenv verify yes` and `bootm 0x90000000#standard`. The environment edit lasts until reset. Check component digests during boot and halt on errors.
6. Confirm the Buildroot shell, expected release and CPU, memory/UART, and verified APP-001B and both demo regressions. Mount registered tracefs only on the tracing boot and follow the proposed same-run trace capture and loss validation. After cleanup, CPU RESET and let original FIT autoboot. Verify baseline release and behavior. Full-image recovery is separately authorized and uses the verified physical backup, following the procedure in the plan. Actual scheduler intervals and dashboard import await accepted evidence.

## Documentation and remaining approval

Changed this report, the existing tracing plan, engineering progress, chat handoff and manual Appendix D §D.10. Chapter 12 and Appendix E local edits remain separate. Reviewed manual §§9.2, 9.6, 9.8–9.9 for boot workflow compatibility. The new alternative remains pending for target manual procedures. Proposed scope for a later synchronization is the six-member archive as a single path plus scoped updates to these five repository records. Existing edits in shared Markdown and LaTeX need hunk review. DEMO-002C now needs explicit approval for package transfer, physical backup and adding the alternate FIT. Experimental board boot and scheduler evidence remain a separate DEMO-002D gate.


Manual QA built the committed manual plus the combined DEMO-002A/B §D.10 overlay with XeLaTeX, latexmk and Biber. Output `build/demo-002b/manual-review/manual/build/main.pdf` is 74 A4 pages, SHA-256 `7e3c19d836e718abbf9dfba00a4a614a6cc90559dc9a7d269b4e18c9468ac461`. The final logs show zero undefined references/citations, missing glyphs or overfull boxes. Twelve underfull notices matched the prior build exactly. Page text comparison identified only PDF page 73 as changed. Visually checked pages 72–74, including both appendix transitions, and found no clipping or layout regressions. This review build excluded unrelated Chapter 12 and Appendix E overlays. All engineering and manual edits are local and uncommitted.
