# DEMO-002E-R2 — Live UART dashboard rehearsal

**Stopped on a target preflight failure, 2026-12-21 SGT.** The work computer fast-forwarded to `b5dfdf27e7feffb12305773d3e7543ad2581bf3e`, matching fetched private `origin/main`. The existing untracked preparation plan was preserved. The operator confirmed power on, an idle original Linux shell, Ethernet disconnected and serial ownership released.

All seven portable scheduler checksums matched. An approved PyPI installation into the ignored dashboard virtual environment supplied the hash-pinned PySerial 3.5 wheel. The host runtime was Python 3.12.16 from the installed Codex runtime. COM3 was opened exclusively for read-only preflight at 115200 baud, 8N1, with no flow control. The target returned Linux `7.1.10`, `riscv64`, online CPU `0`, and writable executable tmpfs at `/tmp`. The process list showed the root shell and normal services. The scan found no presentation ELF at the approved temporary path pattern.

The approved 94-chunk payload passed host reconstruction at 26,800 bytes with SHA-256 `5b0e0e9298f03d4555fc75f4b0b5f9e10c8b9ac2197ff897a957a771b9ae4825`. The existing paced sender began its read-only loader preflight at approximately 16:03 SGT. Its target command was `uname -m && uname -r && [ "$(uname -m)" = riscv64 ] && [ "$(uname -r)" = 7.1.10 ] && ls -l /lib/ld-linux-riscv64-lp64d.so.1 /lib/libc.so.6`. The kernel reported unhandled signal 4 for `ls` PID 2786 in `libc.so.6` and the console printed `Illegal instruction`. The root prompt returned. The required success marker was absent, so the sender stopped before creating a transfer directory or sending any chunk. The fault cause is undetermined. The dashboard server was never started, and no live profile or target ELF was executed.

| Check | Status | Result |
| --- | --- | --- |
| Target identity and writable tmpfs | PASS | 7.1.10, riscv64, CPU 0, writable executable tmpfs. |
| Paced transfer preflight | FAIL | Target `ls` received SIGILL. No target ELF path, size or hash was produced. |
| A — Default presentation | DEFERRED | Stopped before launch. No live IPC, timing or worker evidence. |
| B — Live display pause | DEFERRED | No bounded live run started. |
| C — Stepped presentation | DEFERRED | No bounded live run started. |
| D — Recorded scheduler view after live | DEFERRED | The bundle files passed checksum verification. The after-live browser handoff was not exercised. |

| Local UART capture | Bytes | SHA-256 |
| --- | ---: | --- |
| `logs/DEMO-002E-R2-preflight-20261221-160241-700.log` | 1,679 | `9674fd39077de391d98f6683a05c51dc3ab95e352259c59930b81820bd562fd4` |
| `logs/DEMO-002E-R2-transfer-20261221-160307-553.log` | 1,575 | `b12396eef42e654bccc9403b163a894f9ed2fbcb45d0cfd35b27da197cf7cf33` |

Both capture handles were disposed and port 8765 had no listener. The last observed board state was the original Linux root prompt, with Ethernet disconnected by operator confirmation. No recovery or hardware changes were attempted. Retain the raw captures locally. The follow-up mapped the reported fault PC to a supported compressed instruction in the approved libc. The target trap value differs from the file bytes, and the cause remains undetermined. [Diagnosis](demo-002e-r2-diagnosis.md) Projector acceptance and all live-dashboard acceptance criteria remain open.

Appendix D records the observed stop. Existing troubleshooting and presentation procedures await a diagnosis before any procedural change. The local manual source overlay is `build/demo-002e-r2/manual-source-handoff.zip`.

## Authorized retry on 22 December 2026 SGT

The retry used the original kernel 7.1.10 and verified boot ID `9b44184f-1b11-4d65-a5fd-27ebd842c593`. The loader check passed again. All 94 paced UART chunks acknowledged in order. The target verified the 26,800-byte ELF at `/tmp/demo-001p.DSSm5E/demo001` with SHA-256 `5b0e0e9298f03d4555fc75f4b0b5f9e10c8b9ac2197ff897a957a771b9ae4825`. The host rechecked the copy before setting its executable bit. Both dashboard profiles also reported the target checksum acknowledgement.

The current revision was `b5dfdf27e7feffb12305773d3e7543ad2581bf3e`. Python 3.12.16 and pinned PySerial 3.5 ran the existing server at 127.0.0.1:8765, with COM3 at 115200 8N1, no flow control, and the approved portable scheduler bundle configured. Chrome 159 drove the live controls.

| Test | Outcome |
| --- | --- |
| A — Default | PASS. The browser's IDs, worker batches, jobs, observed poll times and final status agreed with UART-backed state. The target reported prime counts 25 and 168, cancellation, cooperative expiry, no retained jobs, reaping and exit zero. |
| B — Display pause | PASS. The worker display was held before its first counter was painted. The browser counted 8 new UART lines during the hold and showed 8 batches per worker on return to live. |
| C — Short stepped | FAIL for dashboard acceptance. The target completed successfully, but a wrapped shell-echo line beginning with the checksum failure token was parsed as an error and stopped the browser check. The UART capture shows the real digest check succeeded, all three prompts auto-advanced, and the process exited zero. Manual Advance was not exercised. |
| D — Recorded view after live | DEFERRED. Rehearsal stopped at the stepped dashboard defect. The earlier offline replay validation remains separate. |

| Run | Client / Service | Worker TIDs | Final batches | Involuntary switch deltas | Runtime |
| --- | --- | --- | --- | --- | --- |
| Default `--present` | 375 / 376 | 377 / 378 | 438 / 437 | +929 / +930 | 66.114 s |
| Short `--present --step --duration 15 --sample 6` | 391 / 392 | 393 / 394 | 131 / 131 | +283 / +285 | 16.206 s with auto-advance |

Both workers in both runs had zero voluntary-switch delta. For requested waits 5, 10, 25, 100 and 500 ms, observed times in microseconds were 13,525 / 18,275 / 28,265 / 108,333 / 508,715 for default and 13,982 / 18,155 / 28,460 / 108,633 / 508,316 for stepped. Return values, event flags and EINTR counts were all zero. These are individual observations.

The raw echo shows a wrapped fragment of the entered shell command, `DEMO_DASHBOARD_CHECKSUM_FAILED; rc=125; fi; printf ...`. The next target output includes the actual checksum `OK`, followed by the workload. The current telemetry parser accepts the failure token as a prefix, so this echo fragment yielded an error event. The dashboard summary treats such an event as failed. The target did not emit the standalone failure token. The separately approved correction passed offline regression and mocked browser checks. Physical manual Advance and the recorded-view handoff still need a corrected-dashboard retest. [Parser fix](demo-002e-r2-parser-fix.md)

The raw capture ended at the root prompt after the marker reported exit zero. There was no SIGILL in the retry captures. The dashboard explicitly disconnected COM3 and the listener was stopped. Ethernet remained unplugged. Raw captures and timed recordings stay local.

| Local evidence | Bytes | SHA-256 |
| --- | ---: | --- |
| `logs/DEMO-002E-R2-retry-transfer-20261222-103016-071.log` | 52,551 | `54fcd7077e988d7691a12650fe82ce73e871b5c8bfb3e87e1c3b72f972500ac7` |
| `logs/DEMO-002E-R2-retry-mode-20261222-103159-995.log` | 367 | `f374f79b8f0413f0e6603c842062468f2cbcda4207fea0e8394f6670c347d797` |
| `build/demo-002e-r2/live-captures/uart-342737feccf6755e-run-2.jsonl` | 13,756 | `0a9b068b543f140fd8637a7c90dad4912852f53bf822cad805b1882d9332fca1` |
| `build/demo-002e-r2/live-captures/uart-342737feccf6755e-run-3.jsonl` | 6,941 | `6b8d84c913d74480964326b2f44f70b46250bb5988bc9f04714c32e7a9bd594e` |
| `build/demo-002e-r2/live-captures/uart-342737feccf6755e.bin` | 17,643 | `f9f9d7f921c4b2deaff4addf0acd151fc5526d40bd1870998b82527f0e23e5df` |

## Corrected live retest on 22 December 2026 SGT

**PASS.** The approved 11-file local FIX-001 inventory and all seven scheduler evidence hashes matched before COM3 access. The operator authorized the idle original Linux shell with Ethernet unplugged and PuTTY closed. Preflight confirmed the existing boot ID `9b44184f-1b11-4d65-a5fd-27ebd842c593`, Linux `7.1.10`, `riscv64` and CPU `0`. The retained ELF at `/tmp/demo-001p.DSSm5E/demo001` was executable, 26,800 bytes and SHA-256 `5b0e0e9298f03d4555fc75f4b0b5f9e10c8b9ac2197ff897a957a771b9ae4825`. Python 3.12.16 and PySerial 3.5 served the dashboard on 127.0.0.1:8765. Chrome 159 exercised the live controls over COM3 at 115200 8N1 with no flow control.

| Test | Result |
| --- | --- |
| A-R — Default | PASS. One checksum-gated `--present` run. The matching begin and exit frame used nonce `fa0dc97d73742043`. The displayed IDs, jobs, worker batches, poll observations and final status matched UART. |
| Live display pause | PASS. During pause the screen stayed on its frozen values while the live reader counted eight new UART lines. Return to live showed seven batches for each worker at that point. |
| C-R — Short stepped | PASS. One `--present --step --duration 15 --sample 6` run. The matching begin and exit frame used nonce `9022904c6f05149d`. All three advertised prompts enabled Advance. Browser automation clicked the physical run's active Advance control three times. The subsequent UART stage markers arrived after 203, 406 and 203 ms, respectively, well before the advertised 3 s automatic advances. No prompt auto-advanced. |
| D-R — Recorded scheduler handoff | PASS. The recorded page identified the DEMO-002D physical trace with 493 CPU 0 switches, 492 intervals and zero recorded loss. Transition 18 was Worker B, TID 735, and its interval was 3.038 ms. Transition 19 was Worker A, TID 734. The recorded view had its own labelled replay clock. Returning to the UART dashboard restored the live source and completed-run status. |

| Live run | Client / service PIDs | Worker TIDs | Final batches | Involuntary switches | Runtime |
| --- | --- | --- | --- | --- | --- |
| Default | 600 / 601 | 602, 603 | 438 / 438 | +933 / +936 | 66.196 s |
| Short stepped | 617 / 618 | 619, 620 | 131 / 130 | +282 / +284 | 8.159 s |

Both runs passed the checksum gate and application checks, reaped their service, retained zero jobs, and returned matching exit status zero. Each demonstrated IPC and worker progress, cancellation, cooperative expiry, and prime counts of 25 and 168. For requested waits 5, 10, 25, 100 and 500 ms, the default elapsed observations were 14,344 / 18,291 / 28,298 / 108,315 / 509,972 µs. The stepped observations were 6,721 / 17,379 / 28,210 / 108,324 / 509,982 µs. Return values, revents and EINTR counters were zero. Both worker voluntary-switch deltas were zero. These are individual observations.

The corrected run contained no false checksum error or SIGILL. The raw UART stream ended at the root prompt. The dashboard disconnected COM3 and the listener was stopped. The board remains on the original kernel. The original SIGILL cause remains open, and no actual projector check was performed.

### Local retest evidence

| Path | Bytes | SHA-256 |
| --- | ---: | --- |
| `build/demo-002e-r2-retest/live-captures/uart-d3a2abd926c759e3-run-2.jsonl` | 13,841 | c3d1c75df2a8ce6bd2d3ff635b731155e2369210629c49fcb1fc12e179a3b250 |
| `build/demo-002e-r2-retest/live-captures/uart-d3a2abd926c759e3-run-3.jsonl` | 7,017 | 111cefc764bcfada95e4a576326c5dd73399f4dc529f2d8bf65ec34945badd51 |
| `build/demo-002e-r2-retest/live-captures/uart-d3a2abd926c759e3.bin` | 17,756 | fa104b3832ce582719f17c591431acbb50ac64374f62602fe33b0416424dd905 |
| `build/demo-002e-r2-retest/default-dashboard-state.json` | 32,940 | 7d2dbb4c510db29b45c21e663d25856ad5b70027211973158d045b63741d93cb |
| `build/demo-002e-r2-retest/stepped-dashboard-state.json` | 16,139 | 942e4c959b55cd878a58af70645b389aa59fb7d5bb85f4538af5816cc5ccc9c1 |
| `logs/DEMO-002E-R2-RETEST-preflight-20261222-105302-647.log` | 1,844 | e7d91d4c7e2686165a9b5980b6039c38402752a96d7fa8ead393e34df649b209 |

## R2 manual reconciliation on the personal computer

The detached candidate starts at `cd6b2d29adf61b4cc19e6b00faaae2f2efa33359`, including the Lesson 10 and 11 documentation. The 4,546-byte content-only patch has SHA-256 `64b6c033ab84aec662c7c460edcc954f98ff97e8e8bf2d53519c004f1270efa9`. It passed `git apply --check` and changes only the R2 paragraphs in §12.7 and Appendix D. Lesson text, cross-references and bibliography were preserved.

The 14,485-byte original handoff ZIP matches the published Git blob at `5b0c2ec1bd595af6d02f364ce73857ac1941a5dd` with SHA-256 `464c6e126afac5d0526fda5cc93c9ad631c2c39fc8e9bb4f642136cb31abe935`. ZIP integrity and the internal two-file checksum inventory passed. A separately recorded sender size and digest were unavailable. The operator waived the independent sender checksum comparison and accepted the published Git blob and internal checksum inventory as sufficient archive integrity evidence.

Both baseline and integrated manuals built using `latexmk -xelatex main.tex` in Ubuntu 24.04 WSL with Biber. The integrated PDF at `manual/build/demo-002e-r2-doc-qa/integrated/manual/build/main.pdf` has 78 A4 pages, 444,220 bytes and SHA-256 `9042bb417356d1e91e92aefa3319e3218a88bc3b200a5ce8df682adb197f70d7`. It retains 14 chapters, five appendices and the consolidated IEEE references in §14.1. Final logs show zero unresolved references or citations, missing glyphs, overfull boxes or Biber warnings. The 12 underfull notices match the latest committed baseline by diagnostic text.

Extracted text differs on PDF pages 61 and 77. Visual checks covered pages 2–7, 45, 57–62 and 76–78, counted from the cover. The contents and lesson cross-reference retain their destinations. The full §12.7 matrix fits on page 61 with both lesson troubleshooting checks. Appendix D's R2 evidence fits on page 77, and Appendix E remains on page 78. No clipping or overlap was observed. The actual projector check remains deferred.
