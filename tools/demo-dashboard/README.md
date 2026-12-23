# CVA6 Linux presentation dashboard

This Windows host dashboard reads the existing DEMO-001P.2 ASCII telemetry. The target executable and UART transfer packages are unchanged. All browser assets are local. The server binds only to `127.0.0.1`.

## Start offline in Windows

The walkthrough bundles the pinned D3 7.9.0 browser distribution and its ISC license in `web/vendor/`. No browser download or plugin is required at runtime. [D3 release](https://github.com/d3/d3/releases/tag/v7.9.0)

Use Python 3.11 or later. Replay uses the Python standard library and needs neither PySerial nor a COM port.

```powershell
powershell -File tools/demo-dashboard/launch.ps1
```

If local shell policy prevents running the launcher, invoke `python tools/demo-dashboard/server.py` directly.

Open `http://127.0.0.1:8765`. The dashboard opens on **Platform**, paused at **0.5×** with stage holds enabled. If the previous dashboard server is still running, stop it in its console and restart it to pick up the revised backend. Alternatively launch the revised server on another local port with `-Port 8766`.

- **Play / Pause / Resume** controls the replay clock. Choose **0.25×**, **0.5×**, **0.75×** or **1×**. The original event timestamps and values remain intact.
- **Previous stage**, **Next stage** or a numbered stage button shows the accumulated evidence at that stage's end and pauses. Use **Resume** to continue recorded playback, or clear **Pause between stages** for continuous playback. **Restart** returns to the paused platform overview.
- **IPC** opens before its first message. Use **Next message** and **Previous message**, or the Right and Left arrow keys, to inspect individual requests and replies while replay is paused. The direction indicator follows the selected message.
- The main walkthrough is **Platform → IPC → Workers**. Workers reveals selected pairs of actual observations and retains the preceding graph points. The final step shows the recorded exit and service reaping. Job outcomes, timeout measurements and the complete recorded run summary remain under **Technical details and UART**.
- **Full screen** requests browser fullscreen. Use F11 if the browser declines it. At projector resolution start with browser zoom at 100%.

- **Synthetic fixture** uses labelled example data. In Workers, Next observation appends simulated CPU turns to the execution-order table. The physical sequence is available in the recorded scheduler view when an approved bundle is loaded.
- **Documented measurements** replays an excerpt reconstructed from the committed DEMO-001P.2 summary. The two final worker points and five poll results are recorded measurements. Intermediate samples, snapshot RTTs and final batch deltas were unavailable in the summary, so the dashboard leaves them blank. Replay cues have illustrative timing.
- **Local recording** accepts an approved dashboard JSONL capture via `-Recording 'C:\approved\run.jsonl'`. The file contains ordered `[elapsed_ms, line]` records. Its recorded relative timing is used at 1×. This mode never opens a COM port.

Run parser, replay, HTTP and mocked serial tests with `python -m unittest discover -s tools/demo-dashboard -v`.

## Recorded scheduler trace on either computer

Use the approved DEMO-002D portable directory in the synchronized private repository. Verify its checksums before launch. [Portable bundle README](../../evidence/demo-002d/scheduler/README.md)

    powershell -File tools/demo-dashboard/launch.ps1 -SchedulerTrace 'evidence/demo-002d/scheduler'

Open the **Recorded scheduler trace** link. It opens a separate view and leaves the UART dashboard state alone. The view starts paused at 0.5×. Use Play, Restart, Previous or Next transition, the Scrub slider, and the worker period buttons to inspect actual events. Zoom with + and −. Pan by clicking the overview or moving the Pan slider. Fit capture restores the full range. Use Full screen or browser F11 for projection. Expand **Capture evidence** for work-computer provenance and buffer checks.

The directory must contain the raw scheduler text, event format, statistics, application log, run manifest, SHA256SUMS and accepted interval CSV. The importer checks independently approved sizes and SHA-256 values before using the files, then checks provenance, loss, event order and interval continuity. It regenerates the intervals from the text and compares them to the CSV. A rejected bundle produces a startup error. Check the approved inventory and recover the accepted local files before retrying. An ordinary launch without the option continues to offer the UART and fixture sources.

The timeline shows scheduled time on CPU 0, including idle and unrelated tasks. Intervals may contain interrupt handling. Dashed segments mark partial boundaries. The UART replay clock is separate. The approved seven-file scheduling bundle may be copied to the personal computer. Keep unrelated UART captures and local QA screenshots on the work computer. [Implementation and offline QA](../../docs/demo-002e-validation.md)

## Work-computer live rehearsal after separate authorization

The corrected R2 retest passed live default playback, display pause, all three short-profile Advance prompts and the recorded scheduler handoff. Actual projector readability remains deferred. [R2 validation](../../docs/demo-002e-r2-validation.md)

Install the pinned dependency into a local virtual environment. Use the workplace-approved wheel or package source. For offline installation, acquire the approved PySerial wheel separately and run the second command with `--no-index --find-links C:\approved\wheels`. The wheel is outside the Git package.

```powershell
python -m venv tools/demo-dashboard/.venv
tools/demo-dashboard/.venv/Scripts/python.exe -m pip install -r tools/demo-dashboard/requirements.txt
powershell -File tools/demo-dashboard/launch.ps1 -Python tools/demo-dashboard/.venv/Scripts/python.exe -SerialPort COM3
```

1. Confirm the target is already at its authorized idle shell. Use the previously verified **26,800-byte** presentation ELF. If volatile storage was cleared, use the original approved paced transfer procedure. Close PuTTY before opening COM3 in the dashboard. Keep Ethernet disconnected.
2. Select **Live controls**, enter the verified `/tmp/demo-001p.XXXXXX/demo001` path, and choose default, short stepped or narrated stepped. Confirm the authorized idle shell and select **Connect**, then **Start**. The fixed command verifies the ELF hash on target before executing. The backend uses 115200 baud, 8N1 and no flow control.
3. Watch actual pipe request/reply events and both worker panels. Use **Advance target step** only while the application advertises an active Enter prompt. Late prompts auto-advance within the target. The short stepped profile is `--present --step --duration 15 --sample 6`.
4. Check valid IDs, both worker totals, all five poll rows, cancellation and expiry, zero retained jobs, reaping and exit zero. Expand technical details when inspecting counters or the raw UART view. Confirm readability on the actual presentation display.
   **Pause display** freezes the browser presentation only. The serial reader and local capture continue while the target runs. The dashboard shows the number of new UART lines. **Return to live** displays the latest stage and data without replaying old animations.
5. Keep local captures under `%USERPROFILE%\.cva6-dashboard\captures` by default. The raw serial byte file is per connection. The timed replay JSONL is separate per run. Neither is intended for Git transfer. Ctrl+C stops the local server.

## Troubleshooting and fallback

- **Port busy** — release PuTTY or any other serial application before reconnecting.
- **No UART or stale data** — the last values are historical. Check the port, baud rate and target shell. If disconnected during a run, confirm the target is idle before reconnecting. Disconnecting releases the host port and does not stop the target process.
- **Checksum mismatch** — the dashboard will not launch the ELF. Verify the directory and the approved manifest.
- **Failed or incomplete run** — keep the capture on the work computer. Close the dashboard's serial connection before returning to PuTTY. Use the original verified DEMO-001C `--demo` package as the target fallback. An approved replay can also be shown with its source label visible.

## Presentation topology

Use the work computer and its local browser directly, or workplace-approved screen sharing to the personal laptop. The laptop can run the bundled documented replay offline. A future read-only remote viewer would be a separate approved service with a telemetry-only input, no raw UART and no serial or operator endpoints. The current executable server has no remote binding option. See the [design record](../../docs/demo-001v-design.md).

## Inspect a live IPC message

Open **IPC** and select an entry in **Message history**, or use **Previous message** and **Next message**. The selected message stays visible while the dashboard counts newer IPC messages. Use **Return to live IPC** to resume following the source. After the run, return to IPC to inspect its captured messages. A new run clears the previous history.

The panel shows operation, client/service direction, captured request arguments or reply code and target round-trip duration. Expand **Original telemetry line** to see the source text. The observed-order hint uses adjacent matching telemetry and carries no wire request ID. **Advance target step** controls the target independently. Close **Live controls** for an unobstructed presentation view.
