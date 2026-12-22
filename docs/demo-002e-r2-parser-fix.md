# DEMO-002E-R2-FIX-001 — Wrapped UART echo correction

**Offline and physical retest PASS.** The work-computer baseline was `b5dfdf27e7feffb12305773d3e7543ad2581bf3e`. Existing R2 and diagnosis documentation edits were preserved. The raw UART stream and timed stepped recording matched their accepted SHA-256 values, `f9f9d7f921c4b2deaff4addf0acd151fc5526d40bd1870998b82527f0e23e5df` and `6b8d84c913d74480964326b2f44f70b46250bb5988bc9f04714c32e7a9bd594e`. Both remain local. [R2 evidence](demo-002e-r2-validation.md)

## Reproduction and correction

The checksum-gated shell command printed the literal checksum-failure sentinel on failure. The target terminal echoed the entire entered command and wrapped it across line boundaries. One fragment started with `DEMO_DASHBOARD_CHECKSUM_FAILED; rc=125; fi; printf ...`. After stripping whitespace, the parser matched the sentinel as a prefix and emitted an error. The frontend increments its error counter for each such event and marks the run failed even when the actual checksum, app checks, service reaping and marked exit pass.

Replaying the original stepped JSONL before the fix reproduced exactly one false error. The new synthetic whole-line sentinel regression failed before the fix and passed afterward. The legacy replay parser now requires the whole checksum-failure line. The actual failed recording, replayed through the corrected loopback endpoint, produced no error from the wrapped echo and retained its successful completion markers.

The live command still validates the approved ELF with `sha256sum -c -` before execution. It emits a fresh run-specific begin line only when that gate passes, then a matching exit line with the shell result. Before the begin line, runtime-looking text has no live effect. A current marked exit 125 without begin is a terminal checksum rejection. A marked exit zero requires the begin line, successful presentation checks and successful reaping without a runtime error. Ambiguous, stale or malformed markers cannot complete a pass. Missing markers expire as incomplete. The parser preserves serial fragmentation semantics, and step control requires an accepted stepped run and a current prompt within its conservative expiry window. The raw byte capture remains intact. Timed replay omits unframed protocol-looking events rather than reclassifying them on playback.

## Validation

- **22 Python tests passed**, including the authorized loopback HTTP test, the actual accepted scheduler bundle, fragmented framing, command echo, real checksum rejection, nonzero application exit, missing evidence, malformed and stale markers, and manual/automatic step timing.
- **Both Node replay suites passed.** Target transfer and accepted trace artifacts had no Git diff. The presentation UART chunk list matched its approved SHA-256 `bbaa237cba086a2e0c66d278bf74ea3a8a1c4254ee9da1ce88985cd55a966a78`.
- **Chrome 159 loopback checks passed with simulated serial.** The actual stepped recording replayed without the false error. A simulated default run passed and the held display resumed to current events. A simulated stepped run passed with the first and third prompts advanced and the second auto-advanced. A simulated checksum rejection remained terminal and displayed Check failed. The recorded scheduler view reproduced 493 switches, 492 intervals and zero loss. The listener was stopped after testing.

No COM3 or board access occurred during the fix. The earlier SIGILL cause remains unresolved. The default and pause checks passed physically before this fix. The original stepped application exited zero despite the false parser error. The authorized corrected retest subsequently passed both physical profiles, all three Advance prompts and the recorded-view handoff. [Corrected retest](demo-002e-r2-validation.md#corrected-live-retest-on-22-december-2026-sgt)

## Physical retest procedure used

After separate approval, confirm the same idle original Linux shell, Ethernet disconnected, exclusive COM3 availability and the current target ELF hash. Start a fresh loopback capture, run the short stepped profile once, and exercise Advance only while an actual prompt enables it. Confirm checksum acknowledgement, runtime checks, reaping and a marked zero exit. Show the recorded scheduler view with its separate source label, return to UART, disconnect serial and stop the listener. Stop and preserve evidence on SIGILL, unexpected output or incomplete completion.

Manual §12.7 and Appendix D have been updated. The consolidated source-only overlay and checksums are prepared locally. Compilation and affected-page visual QA remain pending on the personal computer.
