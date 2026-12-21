# DEMO-002D — Physical dual-FIT validation

Runbook revision `e87b71d8c123131cf25c2b48f29273b46f3d6db1` on the work computer. Raw UART captures remain local. [Deployment and runbook](demo-002c-deployment.md#demo-002d-work-computer-runbook)

## Stage A — Original Linux autoboot

**PASS, 2026-12-21 SGT.** The operator confirmed the prepared dual-FIT card, J15 UART and JTAG connections, and disconnected Ethernet. COM3 was captured at 115200 8N1 with no flow control. The power-on capture first showed the Genesys II demo. After operator-reported volatile JTAG programming, the UART showed the CVA6 Boot ROM reading the SD card and copying the boot image, OpenSBI v1.7, and U-Boot 2026.04.

Uninterrupted autoboot read 13,476,736 bytes in 56.506 seconds. The kernel, initramfs and DTB each passed FIT SHA-256 integrity checking, and the reported digests matched the approved original deployment. Linux started Buildroot, and root-shell checks returned `7.1.10`, `riscv64` and online CPU `0`.

| Local capture | Bytes | SHA-256 |
| --- | ---: | --- |
| `logs/DEMO-002D-A-20261221-101127-462.log` | 113,288 | `f37fd74dc236657b76755ff3a5fea032a7694b46e6a5398e263dc2abd62132c5` |
| `logs/DEMO-002D-A-shell-20261221-101127-462.log` | 86 | `1fd520dc89130c03e57d19e60ee19259fa2edc17efea2f7f51fe61c01c2700d6` |

## Stage B — Experimental boot and initial runtime verification

Stage A capture hashes were rechecked before opening a fresh exclusive COM3 capture. The original Linux pre-reset check returned `7.1.10`, showed the initramfs-backed root and no mounted SD filesystem, and showed the interactive shell, normal system services and the inspection command.

The operator confirmed Ethernet remained unplugged. The authorized BTN1 processor reset restarted the Boot ROM and OpenSBI v1.7. The serial listener interrupted the U-Boot 2026.04 countdown with one space. U-Boot reported `fitImage.itb` as the default bootfile and `0x90000000` as the load address. The `verify`, `bootm_low` and `bootm_size` environment variables were initially unset.

`bdinfo` reported DRAM `0x80000000–0xbfffffff` and reservations `0x80000000–0x8004ffff`, `0xbe75b000–0xbe75dfff` and `0xbe75ed00–0xbfffffff`. The FIT load buffer and expanded kernel range cleared these reservations. MMC 0 reported the 3.6 GiB SA04G card. Partition 2 listed the original FIT at 13,476,736 bytes and the tracing FIT at 13,825,256 bytes. Loading the tracing FIT at `0x90000000` read exactly 13,825,256 bytes in 57.972 seconds.

`iminfo` reported the default `standard` configuration with `kernel-1`, `fdt-1` and `ramdisk-1`. The three component sizes and reported SHA-256 digests matched the build record and all three integrity checks passed. After temporary `setenv verify yes`, `bootm 0x90000000#standard` verified all three components again and entered Linux `7.1.10-quasar-trace`. The full FIT digest is from the verified DEMO-002C card readback. This target session checked the file size and component digests. [Approved build hashes](demo-002b-build-report.md)

**PASS, 2026-12-21 SGT.** Buildroot reached the root shell after host-key generation. DHCP reported no lease with Ethernet unplugged. Shell checks returned `7.1.10-quasar-trace`, `riscv64`, online CPU `0`, and boot arguments `earlycon console=ttyS0,115200n8`. Linux reported 1,016,072 kB total memory, 984,876 kB free, and 979,184 kB available at the time of inspection.

Tracefs was registered and initially unmounted. The approved mount at `/sys/kernel/tracing` succeeded. The `instances` directory exists and `events/sched/sched_switch/enable` returned `0`. At the Stage B checkpoint, the system was at the tracing-kernel root shell with tracefs mounted.

| Local capture | Bytes | SHA-256 |
| --- | ---: | --- |
| `logs/DEMO-002D-B-20261221-102717-278.log` | 20,274 | `c5d0c8a1852e10798abfac434958006158e8753f9cbf51ad7956a1106eec3b25` |

## Stage C — Application regression on the tracing kernel

**PASS, 2026-12-21 SGT.** The operator confirmed Ethernet unplugged and COM3 available. The host rechecked Stage A/B capture hashes and reconstructed the three approved ELFs from their committed UART chunks. The two demo chunk files matched their committed SHA-256 manifests. The target reported `7.1.10-quasar-trace`, `riscv64`, online CPU `0` and 979,136 kB available memory at preflight. Checks before and after execution showed the `nop` tracer, all event enables and `sched_switch` at `0`, and no trace instances. The global `tracing_on` flag read `1` with no active tracer or enabled events. No capture was started.

| Application | Chunks | Target path | Bytes | Verified SHA-256 |
| --- | ---: | --- | ---: | --- |
| APP-001B | 22 | `/tmp/app-001b.ENsJC6/hello` | 6,248 | `3402c368d445968cf9ada3b752410aea277f244af6ddf41c2b1f79e998cc044b` |
| DEMO-001C | 65 | `/tmp/demo-001c.nJQ46q/demo001` | 18,608 | `a52f4f1b819997abf367a963c9a2a2b641dbbdc87cdd767d62e3ad57af7bf2ee` |
| DEMO-001P | 94 | `/tmp/demo-001p.9iQKc9/demo001` | 26,800 | `5b0e0e9298f03d4555fc75f4b0b5f9e10c8b9ac2197ff897a957a771b9ae4825` |

Each transfer used a fresh executable tmpfs directory and waited for a success marker and shell prompt per chunk. Each invocation followed a target size and digest check. All six invocations exited zero.

| Invocation | Worker TIDs | Result |
| --- | --- | --- |
| APP-001B `./hello` | — | Printed `Hello from CVA6 Linux!`. |
| DEMO-001C `--demo` | 320, 321 | Both advanced in the 400 ms shared window, six batches each. Involuntary switch deltas were +23 and +26. |
| DEMO-001C bounded interactive | 338, 339 | Submitted limits 10,000,000 and 100 with 5,000 ms deadlines, queried and cancelled job 1, then collected both after one second. Job 1 cancelled and job 2 returned 25 primes. Final service query reported zero retained jobs. |
| DEMO-001P `--demo` | 377, 378 | Both advanced in the 400 ms shared window, five batches each. Involuntary switch deltas were +21 and +20 by TID order. |
| DEMO-001P `--present` | 393, 394 | 66.182 s. Both reached 436 batches, with 8,885 and 8,888 ms reported CPU time and involuntary switch deltas +938 and +942. |
| DEMO-001P `--present --step --duration 15 --sample 6` | 422, 423 | 7.316 s with three Enter inputs. Both reached 130 batches, with 2,662 and 2,651 ms reported CPU time and involuntary switch deltas +283 and +278. |

Voluntary switch deltas for the sampled jobs in the two automated and two presentation runs were zero. Both automated profiles and both presentations reported successful IPC and progress, correct prime counts of 25 and 168, cancellation, cooperative expiry, passing poll checks, and zero retained jobs. All five demo invocations reaped their service. The interactive profile tested cancellation and the short prime count. The automated and presentation profiles covered deadlines and poll timeouts.

| Requested poll wait (ms) | DEMO-001C automated (µs) | DEMO-001P automated (µs) | Default (µs) | Stepped (µs) |
| ---: | ---: | ---: | ---: | ---: |
| 5 | 13,236 | 15,237 | 14,050 | 14,046 |
| 10 | 18,445 | 18,172 | 18,166 | 18,287 |
| 25 | 28,124 | 28,174 | 28,339 | 28,290 |
| 100 | 108,352 | 108,587 | 108,232 | 108,413 |
| 500 | 510,016 | 509,784 | 508,483 | 508,605 |

All poll returns, revents and EINTR counts were zero. These are individual tracing-kernel observations and do not establish comparative performance or scheduling order.

The first capture ended after a host prompt-parser error despite successful preflight on target. The main capture ended after a host check expected `count=` in the default presentation's `primes=` field. Review of the completed UART output verified the default run, and the stepped profile continued using the same reverified ELF. No application run failed. The final capture confirmed an idle experimental root shell and disabled scheduler events. The presentation ELF remains at the path above for Stage D.

| Local capture | Bytes | SHA-256 |
| --- | ---: | --- |
| `logs/DEMO-002D-C-20261221-104729-496.log` | 1,085 | `62c4d48456d6992360687382d401e039b41a93e352cbc4540ce9f82c63a1101c` |
| `logs/DEMO-002D-C-20261221-104745-364.log` | 121,626 | `8226c9dea8cfa5e22da4b55e5c7496240203c36b7cedce1f96104159317313d8` |
| `logs/DEMO-002D-C-20261221-105236-643.log` | 7,213 | `b4c45302d5c6c432fa528ee792daed80b95f8217d117e595fbb516f13e9ca7cd` |

## Stage D — Physical scheduler trace capture

**PASS, 2026-12-21 SGT.** The operator confirmed Ethernet unplugged and COM3 available. Stage A/B/C capture hashes matched their records. Exclusive UART preflight confirmed the same experimental release on CPU 0, 977,360 kB available memory, writable tmpfs, mounted tracefs, instance support, the `mono` clock, required utilities, no active trace instance and disabled global events. The retained ELF matched its approved size and SHA-256.

Ran the complete committed §7 capture snippet, substituting `/tmp/demo-001p.9iQKc9/demo001` and binding `FIT_SHA=97b27b1dc16cd2122084bdf3574deff72998fe0abf0f7a89d2b30b7dfbb2acb2` and `CONFIG_SHA=0b4880cd96cb9d056fd21ac78a5b926b7334a0c88a4f2b6b4aa71d5249b1ff34` from the verified boot and build records. The invocation was `/tmp/demo-001p.9iQKc9/demo001 --present --duration 8 --sample 2`. Boot ID was `de59820e-4214-465a-9156-07482ff11218`. The target UTC clock was unset and reported 1970. Capture durations use the instance's monotonic timestamps.

The isolated instance used the `mono` clock, context information, and overwrite disabled. The script requested 1,024 KiB per CPU, and tracefs reported 1,027 KiB. ftrace allocates its ring buffer in pages and accounts for buffer-management metadata. The reported capacity can therefore exceed the request. The run retained both values and used the reported value for evidence. [Linux ftrace documentation](https://www.kernel.org/doc/html/next/trace/ftrace.html#the-file-system) The demo reported 9.010 s and exited zero. Both workers completed 43 batches with observed CPU times of 901 and 904 ms and involuntary switch deltas of +98 and +96, respectively. It reported worker progress, presentation checks and service reaping as PASS, and zero retained jobs. The begin/end markers bracketed 9.215126 s. The temporary instance was removed and post-run checks confirmed no instances, global event enables at zero, and the `nop` tracer. The target was left at the experimental root shell.

The host independently checked UART byte counts and SHA-256 for all six files, then cross-checked the five target manifest entries. The trace had 495 entries in the buffer and 495 written, comprising 493 CPU 0 switches and two correctly ordered markers. Overrun, commit overrun and dropped events were all zero. Every adjacent next/previous PID matched, and timestamps preserved source order with no ties, malformed rows or duplicate switches. The 492 complete intervals cover 9.199234 s. Partial marker-to-switch boundaries total 15.892 ms, split into 9.135 ms at the start and 6.757 ms at the end.

| Scheduled category | Same-run TID | Switches in / out | Complete scheduled duration |
| --- | ---: | ---: | ---: |
| Worker A | 734 | 121 / 121 | 0.992356 s |
| Worker B | 735 | 119 / 119 | 0.988009 s |
| Other tasks | — | — | 1.039025 s |
| Idle | 0 | — | 6.179844 s |

Scheduled intervals can include interrupt handling. These observations establish neither scheduler fairness nor tracing overhead. The local CSV preserves start and end monotonic times, TID, task, category and outgoing task state. A clipped timeline preview uses the verified trace without dashboard integration.

| Local evidence | Bytes | SHA-256 |
| --- | ---: | --- |
| `demo.log` | 3,557 | `d012ecbb5782c02b76bc4d9afb5b4f1a5d0a953701a6f1d0ba95588ad307debc` |
| `sched-switch.txt` | 85,950 | `bb7025094d987bdbbb6a310e0ce1e5449ab111ecdbc5d8b92d9b598eafa8ee3f` |
| `trace-stats.txt` | 139 | `d72230d7f82621fc90a83a2433384e3949324a900d741a9a19cee77e89d715e9` |
| `sched-switch-format.txt` | 1,487 | `e2189cb630b9184fc35983f4bdc50dfd92adee7e11ef1d9b28818bcbff488f6d` |
| `run-manifest.txt` | 716 | `9d78e81529aa4c5a735fe07d4d7c860967e0c0020f51de1c8f653cafbb870e73` |
| `SHA256SUMS` | 413 | `de748101ca10c6de2ec48697d3b262b964e8c1f02255569facfc59dec85e5f79` |
| `logs/DEMO-002D-D-20261221-111853-494.log` | 139,624 | `46fc3b6cd78f30000aa824caa75aaf6bddefa18f2c60172578cbe7818a14fac1` |

The six target files, derived intervals and preview are in the local ignored directory `build/demo-002d-stage-d/20261221-111853-494/`. The subsequent rollback is recorded in Stage E.

## Stage E — Original-FIT rollback

The operator confirmed Ethernet disconnected and COM3 free. Before the authorized BTN1 reset, the host rechecked all six Stage D evidence sizes and SHA-256 digests against the transfer inventory, rechecked the target manifest, and verified that the interval CSV contains 492 intervals and the preview parses as SVG. The pre-reset shell showed the experimental release, the `nop` tracer, global and scheduler events disabled, an empty instance directory, and no active demo process.

**PASS, 2026-12-21 SGT.** The UART capture opened at 11:24:44 SGT. After the operator pressed BTN1 once, the CVA6 Boot ROM copied the boot image. OpenSBI v1.7 handed off to U-Boot 2026.04, whose countdown reached zero without interruption. Autoboot read 13,476,736 bytes in 56.238 seconds (233.4 KiB/s). The kernel, initramfs and DTB passed integrity checks and their SHA-256 values matched the approved original components.

At the Buildroot root shell, `uname -r` returned `7.1.10`, `uname -m` returned `riscv64`, and `cat /sys/devices/system/cpu/online` returned `0`. The boot arguments were `earlycon console=ttyS0,115200n8`. `grep -w tracefs /proc/filesystems` returned no matching line and exit status 1.

APP-001B was reconstructed from 22 paced UART chunks in `/tmp/demo002-rollback-hello.prJBZq`. The target ELF measured 6,248 bytes and matched SHA-256 `3402c368d445968cf9ada3b752410aea277f244af6ddf41c2b1f79e998cc044b` before execution. It printed `Hello from CVA6 Linux!` and exited zero. Both captures were closed, COM3 was released, and the board was left at the original Linux root shell with Ethernet disconnected and both FITs on the prepared card.

| Local capture | Bytes | SHA-256 |
| --- | ---: | --- |
| `logs/DEMO-002D-E-20261221-112444-169.log` | 16,312 | `a0a861003d3377fccf02ecef4f6e99f6603ed8a0076820c3f9798d409e1bff44` |
| `logs/DEMO-002D-E-hello-20261221-113021-349.log` | 13,086 | `ec04517c73ff47e9b8b676a4c9b0864b89cdce2ac10966186f7d40c9c456f765` |

DEMO-002D Stages A–E passed. CPU reset rollback was verified on the loaded SHA3 v3 design. Cold-boot repeatability and dashboard import remain separate milestones.

## Manual follow-up

Consolidated manual source covers the boot, regression, scheduler capture and rollback in Chapter 9, §12.6, Appendix D §D.10 and Appendix E. Source checks covered preserved labels, cross-reference targets, paired environments and whitespace.

The work-computer build command returned WSL_E_DISTRO_NOT_FOUND for Ubuntu-24.04. The Ubuntu registration also failed to start with HCS_E_HYPERV_NOT_INSTALLED, and the host PATH had no XeLaTeX, latexmk or Biber. PDF output, page count and visual QA remain pending in the approved personal-computer environment.


### Personal-computer source reconciliation and PDF QA

Fast-forwarded to `b79711429e12e4c16422c80f655f9668e57df5a0`. The 57,807-byte handoff ZIP had local SHA-256 `4d627bbeb5ed9803344c505d338a51b52ea29443b228f19e24662804eead1939`. The operator waived independent sender-digest confirmation. All eight source hashes matched the enclosed inventory, and the sources matched the fetched Git revision after line-ending normalization. Preserved the personal-computer dashboard notes in Chapter 12 and Appendix E. The published work-computer record supplies the physical measurements and evidence identities.

The isolated XeLaTeX, latexmk and Biber review build produced 77 A4 pages and 437,313 bytes, SHA-256 `054ec90dc853eae5dabb7c61637ac13c74682621173cfd694b7e2574ed5044f5`. The final log contained no unresolved references or citations, missing glyphs or overfull boxes. Twelve underfull notices were non-blocking. Visual QA covered PDF pages 4–6 and 47–77, including pagination shifts, boot and rollback instructions, §12.6, §D.10, Table D.5 and Appendix E. The PDF remains local at `build/demo-002d-doc/review/manual/build/main.pdf`. Dashboard trace import remains pending.
