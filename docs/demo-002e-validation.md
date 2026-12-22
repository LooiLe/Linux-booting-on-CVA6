# DEMO-002E — Recorded scheduler dashboard validation

**PASS for offline integration on the work computer.** Implemented against `0ea35f22bcd7fde32305a657aefc8011807f5377`. The pre-existing uncommitted preparation plan was preserved. The original work-computer capture and screenshots remain in local ignored storage. [Preparation plan](demo-002e-prep.md) · [Physical evidence](demo-002d-validation.md#stage-d--physical-scheduler-trace-capture)

## Import and source verification

The launcher accepts `-SchedulerTrace`, which maps to `--scheduler-trace`. It loads the fixed inventory at startup from a deliberately selected local directory. It verifies the approved independent hashes, target manifest, evidence provenance and raw events, then compares each reconstructed interval with the accepted CSV. The default launch omits the recorded scheduler source. A requested invalid bundle stops startup. The local GET endpoint serves normalized task transitions and bounded provenance. The browser uses a separate scheduler replay clock and a dedicated view. Existing live UART, named JSONL, synthetic and historical sources retain their original playback behavior.

The physical bundle under `build/demo-002d-stage-d/20261221-111853-494/` passed every identity and event gate. The raw trace is 85,950 bytes, SHA-256 `bb7025094d987bdbbb6a310e0ce1e5449ab111ecdbc5d8b92d9b598eafa8ee3f`. The accepted CSV digest is `fcc068a01401d2525a8a8936582658b32d783afa57dae8ba450aaf2b4aee2655`. All six original target files and the CSV were checked against the independent approved inventory. The dashboard response contained no local paths, raw files, or boot ID.

| Observation | Result |
| --- | --- |
| Kernel and CPU | 7.1.10-quasar-trace, CPU 0, mono clock |
| Events | 493 switches and two markers. 495 stored and written. |
| Loss and continuity | Zero overruns, commit overruns and drops. All adjacent PIDs matched. |
| Complete coverage | 492 intervals, 9.199234 s. Exact agreement with the accepted CSV. |
| Marker span and partial boundaries | 9.215126 s, with 9.135 ms leading and 6.757 ms trailing partial coverage. |
| Worker A | TID 734, 121 switches in and out, 0.992356 s scheduled |
| Worker B | TID 735, 119 switches in and out, 0.988009 s scheduled |
| Other tasks and idle | 1.039025 s and 6.179844 s scheduled |

The underlying model stores integer microseconds. Playback and zoom change display state. Other tasks and PID 0 remain visible, and the partial boundary segments have no inferred complete duration. A scheduled interval can include interrupt handling. The recorded view uses offline data without clock alignment to other UART runs or performance claims.

## Automated and visual checks

- Python unittest discovery passed all 15 tests with the physical bundle enabled, including the loopback HTTP regression, mocked serial behavior and generated rejection cases. The generated cases cover missing and corrupted files, inconsistent provenance and worker IDs, wrong CPU, missing markers, trace loss, count and PID discontinuity, malformed and backwards timestamps, ties, partial boundaries, and CSV disagreement.
- Existing Node UART replay and new Node scheduler replay suites passed. Scheduler tests exercise speed sets, pause and resume, ties and stepping, seek, restart and zoom/pan without data mutation.
- Chrome 159 headless browser checks used the actual local dashboard at 1920 × 1080 and 1366 × 768. Both passed the overview, zoom, pan, fit, scrub, worker period, playback, restart, individual transition inspection, evidence disclosure and fullscreen enter/exit checks. No horizontal overflow or unhandled page exceptions were observed. The existing synthetic and documented pages loaded in the browser. The server and page used only the authorized loopback address. COM3 remained closed.
- Browser transition detail was checked against the first four consecutive raw switches at `2762.628852`, `2762.641671`, `2762.642572` and `2762.643116` s. The raw PID chain was `712 → 732 → 712 → 11 → 732`. PID 732 changed its task name across exec. The browser preserved the task names as recorded at each transition. Transition 4 showed 0.008297 s through the next switch.
- Visual review found low-contrast chart text and playhead against the dark timeline. Their contrast was increased and the two-resolution suite rerun. The final captures are local under `build/demo-002e/qa/`, with overview, zoom, transition and evidence PNGs at each resolution. The evidence section can be scrolled at 1366 × 768. Actual projector readability and physical UART operation remain separate rehearsal checks.

## Portable scheduler evidence follow-up

The operator confirmed transfer permission for the seven physical scheduling files required by the importer. The private repository publishes the bundle at evidence/demo-002d/scheduler/. The byte-for-byte copy matched the trusted importer sizes and hashes and passed fresh import and regression checks. The bundle includes the run's process and thread IDs, task names, monotonic event stamps, boot ID, and provenance hashes. A scoped review found no credentials or unrelated customer or workplace records in those seven files. The original UART capture, screenshots and other deployment artifacts remain on the work computer. The approved bundle was published at revision `3fd5ccfe6c45d377412dfbf46149eb8f578d9d0e`. [Portable package and launch instructions](../evidence/demo-002d/scheduler/README.md)

## Manual and handoff

Updated §12.6 for startup, evidence checks and import troubleshooting. Updated Appendix E for recorded replay, controls and interpretation. Existing Chapter 9 and Appendix D measurements were preserved. Source checks covered labels, cross-references, paired environments and whitespace. The earlier DEMO-002D personal-computer PDF had 77 A4 pages and passed affected-page review.

### Accepted personal-computer compilation and visual QA

The operator supplied and accepted the personal-computer QA results. Ubuntu 24.04 WSL ran `latexmk -xelatex main.tex` with XeLaTeX and Biber 2.19. The build produced **77 A4 pages, 438,077 bytes**, SHA-256 `9df10d08db970124db4f1d5833a809735205348eccee63015ffa3135627d4342`, with 14 chapters, five appendices and 51 IEEE references. The final reports showed zero unresolved references or citations, missing glyphs, overfull boxes or Biber warnings, and 12 non-blocking underfull notices.

Visual inspection covered PDF pages 4–5 and 58–77. Section 12.6 spans pages 58–59. The troubleshooting table continues on page 60 with repeated column headers, and Appendix E fits on page 77. The reviewer found no clipping or overlap. The two-file overlay passed without source corrections. Work-computer SHA-256 checks matched the reviewed source bytes exactly.

| Reviewed source | SHA-256 |
| --- | --- |
| `manual/chapters/12-testing-debugging-and-troubleshooting.tex` | `9cca9c70d7364e40e2787dd7541739d4c236ca66bbf201151ee6fb79f54f5d79` |
| `manual/appendices/e-technical-presentation-materials.tex` | `73dbd848212b2e94b3e2a59b5b902d62cee2688d86f46aac149ca25f61badfb7` |

The source ZIP and sidecar were published at `a7d7919f624df064e55da4abbdc07e38989fca25`. The ZIP is 6,810 bytes, SHA-256 `ab5d6cad9c67e73b9710a2454697f0ff44e38daf1d8fcf948c547d4f00823cc5`. The reviewed PDF remains on the personal computer. The dashboard implementation was synchronized in `7b4f3e9`. The subsequent portable publication and manual QA are recorded below.

Next rehearsal, after separate approval, is to show the recorded CPU 0 overview and a zoomed Worker A/B sequence on the actual display using the accepted local bundle. Check labels and fullscreen at the projector resolution, then switch back to the UART view. Live serial operations require their own rehearsal scope.

## DEMO-002E-R3 — Personal-computer portable replay

- **Source and integrity.** Local HEAD and origin/main both resolved to `3fd5ccfe6c45d377412dfbf46149eb8f578d9d0e`. All seven entries in `PORTABLE-SHA256SUMS.txt` matched. Python 3.13.7 accepted the bundle using `powershell -File tools/demo-dashboard/launch.ps1 -SchedulerTrace 'evidence/demo-002d/scheduler'`.
- **Recorded evidence.** The dashboard showed CPU 0, 493 switches, 492 complete intervals, 9.215126 s of capture and zero recorded loss. Capture evidence showed the trace clock, loss counters and provenance hashes. Transition 18 scheduled Worker B (TID 735) for 3.038 ms from monotonic 2762.739120 s. Transition 19 scheduled Worker A (TID 734) at 2762.742158 s. This was replay of the accepted physical recording.
- **Controls and local display.** Playback and pause, the four speed selections (0.25×, 0.5×, 0.75×, 1×), transition stepping, scrub, zoom, fit and pan were exercised. Other tasks and idle remained visible. The regular UART page showed Disconnected. Desktop Chrome entered and exited fullscreen with F11. The actual projector and audience-distance readability checks are deferred. The first work-computer live UART attempt stopped at target SIGILL during transfer preflight. On the authorized fresh-boot retry, default playback and live display pause passed. The stepped target workload completed, but wrapped command echo produced a false dashboard error. The wrapped-echo correction passed offline and on the physical corrected retest, including manual stepped controls and the recorded-view handoff. Projector readability remains deferred. [Parser fix](demo-002e-r2-parser-fix.md) · [R2 validation](demo-002e-r2-validation.md) · [SIGILL diagnosis](demo-002e-r2-diagnosis.md) After stopping the local server, the loopback port refused a new connection.
- **Manual QA.** A fresh isolated XeLaTeX/latexmk/Biber build used the committed manual sources, excluding the local Lesson 10 overlay. The output at `build/demo-002e-r3/review/manual/build/main.pdf` is 77 A4 pages, 438,433 bytes, SHA-256 `db75ef7ba260dbedeba58fc4fa1e59d9cc9353476ff4f05ca8a9bf0597ae28ef`. Twelve non-blocking underfull notices were reported, with no unresolved citations or references, missing glyphs or overfull boxes. PDF text comparison identified pages 59, 60 and 77. Visual QA checked the §12.6 changes, the §12.7 table across pages 59–60, and Appendix E on page 77. The page count stayed at 77.
- **Next action.** On the intended presentation display, launch the same bundle, open /scheduler, enter F11, and confirm the source label, Worker B-to-A transition, legend and Capture evidence panel are readable from audience distance. Check the disconnected UART landing page as the fallback view.
