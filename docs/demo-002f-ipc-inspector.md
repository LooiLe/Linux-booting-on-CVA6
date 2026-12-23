# DEMO-002F — IPC message inspector and presentation readability

## Scope and baseline

Local host validation against `4959be7a788b2b6ad10a270e5ad21b40cdd7ea0c`. The corrected R2 physical validation remains the physical result. This change used a mock serial transport and the accepted recorded scheduler bundle. No COM3 or hardware operations were performed.

## Protocol and evidence

`linux/apps/demo001/present.c` logs an operation and both numeric arguments before the synchronous exchange, then logs the reply return code and the target monotonic round-trip duration in microseconds. `telemetry.py` parses those fields and `server.py` retains the original line with ordered session event IDs. The event IDs are dashboard ordering keys. Replay offsets belong to the replay clock. UART IPC lines contain no absolute timestamp or per-message target timestamp.

| Telemetry operation | Captured request interpretation |
| --- | --- |
| SUBMIT | Prime limit and deadline in milliseconds |
| STATUS | Job ID and second argument |
| CANCEL | Job ID and second argument |
| COLLECT | Job ID and consume flag, sent as STATUS on the wire |
| INFO | Two numeric arguments, zero in the presentation calls |
| LIVE | Sample duration in seconds and second argument, sent as LIVE_SAMPLE on the wire |

Replies retain the operation, numeric return code and round-trip duration. Client and service roles come from the message type, and their process IDs come from run identity telemetry when available. Wire request IDs, reply payloads, returned job IDs and state values are absent from these IPC lines. Job-result telemetry is separate. Client code verifies wire correlation within the synchronous exchange. The inspector can point to an adjacent captured same-operation request based on observed order, without asserting a wire ID.

## Dashboard behavior

The old live view retained five diagrams and showed only the latest message, while Previous and Next were replay-only. The IPC stage now offers Previous, Next and an ordered selectable history. It shows captured values, direction, the original line on demand, and an observed-order hint for eligible replies. Leaving live follow pins a specific message, counts newer IPC messages, and suppresses automatic stage navigation while capture continues. Return to live IPC resumes following the current run stage. Display pause remains separate and keeps its snapshot visible while input continues. Advance target step remains the explicit UART control.

Completed history remains in the browser session and is cleared on a new run epoch. Each history includes messages actually received by the browser. On reload or an input gap, the server can recover only its retained event window. No payload reconstruction or cross-run correlation is performed.

Canvas margins reserve room for measured tick text and a minimum plot height. Stage navigation brings its heading into view. The IPC detail panel separates labels and captured values, and the history scrolls within the panel. Scheduler files and accepted evidence are unchanged.

## Validation

The Python suite passed 22 tests, including the accepted physical trace bundle. Both Node replay suites passed. Browser checks used a mock serial transport. Recorded scheduler review reproduced 493 switches, 492 complete intervals, zero recorded loss and the 0.003038 s interval for Worker B (TID 735).

Chrome 159 headless fullscreen was exercised at 1920 by 1080 and 1366 by 768. Platform, IPC and Workers screenshots showed visible headings, message details and both worker axes with Live controls collapsed. At the smaller viewport the lower history and footer can be reached by scrolling. These checks used emulated viewports, so audience-distance readability remains for rehearsal.

The mock confirmed Previous, Next and history selection, sender direction and captured values, expandable original telemetry, selection stability across five newer messages and a stage transition, return to live, completed-run history, a fresh run epoch, display pause/resume, exact write-log equality while navigating, manual target-step input and automatic advance. Wrapped checksum echo remained nonterminal and a genuine checksum rejection failed the run. The mock listener was stopped after QA.

The approved Ubuntu 24.04 WSL distribution is unavailable on this host. The source-only handoff contains the updated Chapter 12 source and Appendices D and E, an instruction file and an internal SHA-256 inventory. Existing manual dependencies are provided by the baseline checkout.

## Authorized rehearsal checkpoint

For a separately authorized rehearsal, confirm the existing original Linux shell, Ethernet isolation and exclusive COM3 ownership. Use the existing R2-verified executable and launch workflow. During the run, pin a request, inspect its reply, confirm the newer-message count grows, then return to live. After exit, revisit the history and confirm the application exit and service reaping. Compare heading, graph labels and message controls on the presentation screen, then close the local dashboard and release the port. Keep logs and screenshots local. Personal-computer manual compilation and affected-page visual QA are pending.
