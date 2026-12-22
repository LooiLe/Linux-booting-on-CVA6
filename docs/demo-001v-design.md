# DEMO-001V.1R — Host-side CVA6 presentation dashboard

**2026-12-14, personal computer.** Work started from verified local and live private `main` at `497bf9b566a8a2280c855a4814d79c18197be441`, the DOC-002 revision. The original 400 ms DEMO-001C result and the 66.225 s DEMO-001P.2 default physical presentation remain separate experiments. This task changes the host display. Its live execution path has not been exercised on the FPGA. [Physical evidence](demo-001p2-validation.md) · [Original fallback](demo-001c-validation.md)

## Architecture and evidence

- **Windows host backend:** One standard-library HTTP server bound to `127.0.0.1`. It serves local HTML, CSS, JavaScript and structured event updates. There is no network bind option. Control requests require the local origin and a loopback Host header. An opted-in PySerial reader owns the selected port, with 115200 8N1 and no flow control. The page sends only connect, disconnect, one of the fixed checksum-gated launch profiles or Enter during a current step prompt. The FPGA executable is unchanged.
- **Telemetry path:** A bounded byte framer handles fragments, CRLF and overlong records. The parser recognizes presentation and supported legacy lines, preserves the diagnostic text and leaves unavailable fields unset. The browser renders sequential per-worker observations, live batch totals and deltas, sampled CPU time and final context-switch deltas. The poll panel keeps wait durations and overshoot separate from the application's deadline. The plot draws points actually present in the input. It cannot reveal the chronology of scheduling switches. Request and response indicators only move on parsed IPC events.
- **Source and state:** The browser labels live UART, a local recording, known measurements reconstructed from the committed summary, or the synthetic fixture. The documented replay has two measured final points and no invented intermediate rows. Its cue timing is illustrative. A local dashboard recording uses its captured relative timestamps. Disconnects and stale data keep their labels, and an unavailable or nonzero exit cannot produce a passed live result.
- **Local evidence:** The backend preserves raw bytes per connection and ordered elapsed-time JSONL per run. The latter is a replay derivative. Its final exit line is normalized after the backend validates the run marker. Work-computer evidence belongs in the local capture directory outside the repo.

## Presentation topology

| Scenario | Plan |
| --- | --- |
| Work computer directly | Use the loopback dashboard and existing isolated UART. Show the local browser on the presentation display. |
| Approved screen share | Share the work-computer browser window using approved workplace tooling. The laptop receives pixels and does not control UART. |
| Separately authorized viewer | Use a separate read-only process with an approved one-way input of explicitly selected, sanitized typed events. Give it independent configuration for bind address, authentication and access scope. Exclude raw text, paths and operator endpoints. Provide no serial dependency, write route or transport back to the operator server. Keep disabled unless workplace approval covers the channel and the data. |
| Offline personal laptop | Use the bundled labelled documented replay or an independently approved local recording. No target or work-computer connection is required. |

The current implementation does not enable the future viewer, a firewall change, tunnelling or FPGA Ethernet.

## Visual audit and presentation pacing

The original browser review showed platform, workers, IPC, jobs and timers simultaneously. Small labels and repeated card frames competed with the worker plot, and the laptop layout brought the timer section close to the bottom edge. The revised presentation uses a flat stage layout, stronger type hierarchy, and persistent navigation. Worker colours remain blue and teal, cancellation and expiry use amber, and green and red identify actual outcomes. The worker chart dominates its own stage. Detailed IDs, CPU time, context-switch deltas and raw lines remain in an expandable panel.

Replay navigation rebuilds the view from the ordered source prefix through the selected stage. It suppresses animation on seek and preserves event and measurement timestamps. The **0.5×** default opens paused with automatic stage holds. Select 0.25×, 0.5×, 0.75× or 1×, then Play or Resume. Previous, Next and the stage strip show paused evidence snapshots. Restart returns to Platform. Clear stage holds for a continuous run.

The IPC stage opens before the first IPC message. Previous and Next message advance backward or forward through the actual request and reply sequence while paused. The selected direction stays highlighted. The synthetic fixture includes both directions. The documented excerpt includes only the IPC reply supported by the summary.

The operator review led to a light presentation theme and a guided entry into IPC. The sequence diagram uses the locally bundled D3 7.9.0 distribution and draws the visible observed requests and replies on client and service lifelines. The prior transfer inventory predates the vendor files and this redesign. [Pinned D3 release](https://github.com/d3/d3/releases/tag/v7.9.0)

The main presentation is intentionally limited to Platform, IPC and Workers. Worker checkpoints select paired observations and preserve intervening graph points. The delta remains the difference from the prior recorded sample. A short closing line gives the observed exit and reaping status. Jobs, timeout measurements and the full cleanup summary remain available in Technical details. The synthetic fixture contains all four successful submission replies and four associated job outcomes. The shorter documented excerpt retains only the events supported by the committed summary.

The Workers walkthrough puts both traces side by side at presentation widths with a shared elapsed-time and batch scale. It keeps up to five paired samples spaced across the recording, independent of batch count, and retains the intervening dots. The guide compares gains since the previous checkpoint. The delta next to each total still uses the preceding STATUS reply for that worker. Progress by both threads during the same interval on the reported single CPU supports interleaving. Sequential polling and aggregate context-switch counts leave the exact scheduling order and slice lengths unknown. The documented fixture includes only the final physical worker observations. The fuller walkthrough uses labelled synthetic observations.

The synthetic Workers view shows a cumulative execution-order table with a column per worker. Next observation reveals two more simulated turns, Back retracts them, and the scrollable table retains earlier rows. Turn numbers indicate order without assigning durations. Documented, recorded and live sources hide the example. A future observed table requires a Linux scheduler-switch capture with contemporaneous worker TIDs and a verified CPU number. Sequential STATUS replies and aggregate context-switch counters cannot establish that sequence.

Live display pause holds the rendered view while the client continues ingesting events and the server preserves UART data. Return to live displays the latest state, without replaying past animations. This does not control FPGA execution. The separate target step button remains available only when the target prompts for Enter.

## Observed worker execution order

The offline audit records `CONFIG_FTRACE` and `CONFIG_PERF_EVENTS` unset and `CONFIG_TRACING_SUPPORT=y` in the SDK kernel configuration. Expect no live scheduler event on that build and verify on the active board before planning the capture. The presence of `/sys/kernel/tracing` alone is insufficient. Look for `events/sched/sched_switch/enable` in mounted tracefs. If tracefs is listed in `/proc/filesystems` and is unmounted, mount it for the authorized capture. [Kernel configuration evidence](demo-001-design.md) · [Linux event tracing](https://docs.kernel.org/trace/events.html)

If available, use a fresh tracefs instance and capture only `sched_switch` around a short verified DEMO-001P run. Save the complete trace, per-CPU buffer stats and the application output from the same invocation. Match `next_pid` and `prev_pid` to both worker TIDs from the run and check for dropped or overwritten data. Keep intervening task switches and incomplete boundary slices explicit. A presentation table populated from this capture is pending. If the active image lacks the event, a separately approved tracing-enabled kernel is required for this tracefs procedure. Existing progress and switch counters remain valid evidence from the approved image. [Linux tracing instances](https://docs.kernel.org/trace/ftrace.html#instances)

## Validation

Nine Python tests passed, covering framing, incomplete and malformed lines, missing counters, both fixtures, outcomes, replay timing, fixed commands, same-origin HTTP and mocked serial ownership, disconnect and reconnect. PySerial **3.5** passed an in-memory loopback test. Replay itself is standard-library-only. Chrome displayed synthetic and documented replay at **1920×1080** and **1366×768**, with all five timeout tiles in view at laptop size. Browser smoke tests checked a failed local recording and loss of the local server. Browser page requests stayed on loopback. Headless Chrome declined native fullscreen, and the app displayed the F11 fallback. Actual operator fullscreen and live COM3 behavior remain rehearsal checks.

The before screenshots and all six revised views at both resolutions are indexed in `build/demo-001vr/screenshots.md`. Revised stage captures use the labelled synthetic fixture so all controls and charts can be inspected. Browser checks also confirmed the documented 438-batch result without supplying a missing delta, the failed replay state and the return-to-live behavior using mocked events. The live screenshot evidence and native fullscreen remain work-computer checks.

Updated manual §12.6 and Appendix E. XeLaTeX, latexmk and Biber produced `build/demo-001vr/manual-source/manual/build/review/main.pdf`, 73 A4 pages, SHA-256 `6743e73f15f702ca4c21643515c2349b1f1c121d2d3d80f3c371d787a9490f96`. The final log contained no unresolved references, missing glyphs or overfull boxes. Visually checked the Chapter 12 transition and Appendix E. Compare against DOC-002 showed text changes on pages 58 and 73. The isolated source used only the proposed DOC-002 overlays so the unrelated manual edits did not enter this review PDF.

## Git transfer scope

The dashboard transfer includes `tools/demo-dashboard/` and the dashboard design and progress records. It excludes pending manual edits, deployment archives, generated files, local logs, raw UART evidence and virtual environments.

For a future separately authorized COM3 rehearsal, follow the procedure below. Verify the already deployed presentation executable, release PuTTY ownership, start the local dashboard in live-enabled mode, run a fixed profile, and confirm that serial events, sampled values, timeout rows, exit status and projection agree with the target output. Keep PuTTY and the original DEMO-001C artifact as fallback. [Installation, commands and troubleshooting](../tools/demo-dashboard/README.md)

## Recorded physical scheduler view

DEMO-002E adds a separate view for the accepted DEMO-002D CPU 0 trace. It retains actual switch order, idle and other tasks, and uses an independent playback clock. The original synthetic example and sampled UART views remain available. Offline browser QA covered 1920 × 1080 and 1366 × 768. The corrected R2 physical UART retest passed, including manual Advance and return from the recorded trace. Actual projector readability remains deferred. [R2 validation](demo-002e-r2-validation.md) [Implementation results](demo-002e-validation.md)
