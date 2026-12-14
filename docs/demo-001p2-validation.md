# DEMO-001P.2 — Physical presentation-mode validation

**Runtime PASS, 2026-12-14 (Singapore).** The operator confirmed the existing SHA3 v3 Genesys II root shell, unchanged SD card, Ethernet disconnected, and PuTTY closed. Git fast-forwarded to `b6596996932e89a5dcea2ca3f08fe4e5e9bdb49f`. COM3 at 115200 8N1 with no flow control reported Linux 7.1.10, `riscv64`, one online CPU, the LP64D loader and libc, procfs and writable executable `/tmp` tmpfs. No power operation, reset, FPGA programming, SD write, rebuild or accelerator access was performed.

The chunk file matched its manifest and all 94 ordered chunks passed paced transfer. Host reconstruction and `/tmp/demo-001p.VKelfW/demo001` both measured 26,800 bytes with SHA-256 `5b0e0e9298f03d4555fc75f4b0b5f9e10c8b9ac2197ff897a957a771b9ae4825`. Each invocation followed a target checksum check. Git comparison against `b99379c` found no change under the original `linux/apps/demo001/transfer/` path. The enhanced copy used a fresh scratch directory.

| Run | Client / service | Worker TIDs | Target elapsed | Outcome |
| --- | --- | --- | --- | --- |
| `--demo` | 1237 / 1238 | 1239, 1240 | 400 ms shared sample | Five batches per worker, functional checks PASS, retained jobs 0, service reaped, exit 0. |
| `--present` | 1246 / 1247 | 1248, 1249 | 66.225 s (host reference 65.913 s) | 20 s shared sample, progress PASS, retained jobs 0, service reaped, exit 0. |
| `--present --step --duration 15 --sample 6` | 1265 / 1266 | 1267, 1268 | 7.287 s with immediate Enter at all three stage prompts | Six-second shared sample, progress PASS, retained jobs 0, service reaped, exit 0. |

Default presentation pipe requests and replies showed a running status query in 10,291 µs, cancellation, a cooperative deadline expiry, and correct counts of 25 and 168 in the succeeding completed jobs. Each worker produced 60 rows with monotonic observation times and batch totals. Every recorded batch delta matched the difference from the preceding row. Early CPU values were unavailable until sampled. Final rows:

| TID | Final observed elapsed (ms) | Total batches | CPU (ms) | Voluntary switches | Involuntary switches |
| ---: | ---: | ---: | ---: | --- | --- |
| 1248 | 20,182 | 438 | 8,889 | 12 → 12 (+0) | 11 → 952 (+941) |
| 1249 | 20,189 | 438 | 8,878 | 11 → 11 (+0) | 11 → 944 (+933) |

Stepped playback finished with 131 and 130 batches, 2,666 and 2,646 CPU ms, and involuntary deltas +281 and +286 for TIDs 1267 and 1268 respectively. Both voluntary deltas were zero. The sampled rows support interleaved progress on one CPU. The snapshots are separate IPC observations and the counter deltas include measurement overhead. These data do not establish the chronological order or duration of scheduling slices.

| Requested `poll` (ms) | Regression elapsed (µs) | Default presentation (µs) | Stepped presentation (µs) |
| ---: | ---: | ---: | ---: |
| 5 | 13,382 | 14,445 | 14,275 |
| 10 | 18,133 | 18,519 | 18,229 |
| 25 | 28,339 | 28,367 | 28,506 |
| 100 | 108,542 | 108,088 | 108,343 |
| 500 | 510,004 | 509,958 | 508,688 |

All returns, revents and EINTR counts were zero. These are individual observations. Worst-case latency was not measured.

## Presentation readiness

At 115200 baud the captured ASCII tables align, the longest presentation line is 75 columns, and live worker rows are at most 71 columns. Median spacing per worker was 339–340 ms, about six rows per second combined. The default run produced 120 worker rows, so earlier stages scroll off a short terminal. For an unattended walkthrough use `--present`. For a narrated demonstration use the measured `--step --duration 15 --sample 6` profile, with Enter at each prompt. The 3 s step waits auto-advance, so use default durations in step mode if more narration time is needed. Configure PuTTY for at least 80 columns and enough scrollback to revisit the IPC and final results. The automated capture establishes table width, alignment and pacing. Live PuTTY screen readability with the presentation display remains to be confirmed by the operator. Retain the original DEMO-001C fallback.

## Local evidence

| Capture | Bytes | SHA-256 |
| --- | ---: | --- |
| `logs/DEMO-001P2-transfer-20261214-124818-240.log` | 52,242 | `43dc35dbcb0bbe087544e2c050f918387a652bd24ee205c2099739f837dd7a12` |
| `logs/DEMO-001P2-regression-20261214-124943-684.log` | 1,938 | `6fe128052eb07f813b8476d798a1a79fe7c256bf957b710dd6fe34577a46eec6` |
| `logs/DEMO-001P2-present-20261214-124951-686.log` | 11,950 | `54e57c60b1a07e7154a6d91d0f85916b50f57467b9411048c2ffc57506a5ee5b` |
| `logs/DEMO-001P2-step-20261214-125101-388.log` | 6,063 | `4684b804d3fe296a5a13ae1da67eea4cb51b324f2289a4384da836ebd51983a5` |

Manual updates remain uncommitted. Compile and visually inspect them in the approved personal-computer LaTeX environment.
