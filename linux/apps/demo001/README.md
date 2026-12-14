# DEMO-001 Linux process and thread demonstration

The client owns terminal I/O. Its forked service starts two worker threads. Two nonblocking anonymous pipes carry fixed 132-byte frames with a format marker and big-endian fields. A single client request is in flight at a time. The service control thread is the sole reply writer. Invalid requests receive bounded error codes. Corrupt or incomplete frames close the connection. The service holds no job-state lock across pipe I/O.

Eight slots cover queued, active and retained terminal jobs. A successful terminal `collect` releases the slot. Job IDs increase for the life of the service. Deadlines use monotonic time from submission. Workers count primes in batches of up to 256 candidates, check cancellation between batches and report a final count. The dedicated 400 ms scheduling sample starts two workers through a common barrier. It counts only batches completed within the common window. Each worker records its own CPU time and reads its procfs counters around the measured loop. The counter snapshots include boundary overhead. The loop has no sleeps, logging or application mutex acquisitions.

## Build and host tests

From the repository root in WSL:

```sh
make -C linux/apps/demo001 test-present OUT=../../../build/demo-001p/host
cc=/home/looile/quasar-cva6-sdk-267794d/build64_genesys2/host/bin/riscv64-buildroot-linux-gnu-gcc
make -C linux/apps/demo001 OUT=../../../build/demo-001p/rv64 CC="$cc" \
    CFLAGS='-Os -march=rv64gc -mabi=lp64d' LDFLAGS=-s
python3 linux/apps/demo001/pack_uart.py build/demo-001p/rv64/demo001 \
    linux/apps/demo001/transfer-presentation
```

Native tests include wire fragmentation with EINTR, truncated and invalid frames, EOF, EPIPE, queue saturation, collection, subprocess cleanup, and scripted application checks. Avoid running the cross-built ELF as a native WSL program.

## Live presentation

`./demo001 --present` uses the ASCII interface and a nominal 65-second budget,
including a 20-second shared worker window. Measured IPC and timeout overhead
can extend the elapsed time. Override with `--duration 8..90` and
`--sample 2..30` (seconds). Allow at least four seconds outside the sample.
Add `--step` to advance between stages with Enter. Each prompt auto-advances
after its pacing budget. `--demo` still runs the original 400 ms test and no
arguments still opens the interactive client.

The job section shows actual pipe requests and replies, multiple submissions,
running status, cancellation, deadline expiry, prime counts and collection.
The client queries each worker about every 300 ms in the separate live window.
Each row is an individual IPC result with its own observation time and round-trip
time. CPU time is sampled less often than batch count. Final context-switch
counters include measurement-boundary overhead. The progress display does not
identify individual kernel scheduling transitions. The final table measures
open-writer empty-pipe `poll()` waits. Overshoot is measured elapsed time minus
the request, with no guarantee about a future run.

## Transfer on the work computer after approval

Use `transfer-presentation/uart-chunks.txt` and its `SHA256SUMS.txt` for DEMO-001P. Preserve `transfer/` as the original 65-chunk, 18,608-byte DEMO-001C fallback. Use the APP-001B paced serial sender on the isolated serial link. Verify the chunk-list hash on the work computer first. If the prior sender is unavailable, send one command at a time and wait for its success marker and shell prompt. Retain the raw session log on the work computer. Use the approved console settings (APP-001B used COM3, 115200, 8N1 and flow control off). Close other programs using the serial port before opening the sender.

From the work-computer checkout root, PowerShell can verify and reconstruct a local copy for inspection using only the committed chunks. It uses neither a Linux SDK nor a serial connection.

```powershell
$chunks = 'linux/apps/demo001/transfer-presentation/uart-chunks.txt'
$expectedChunks = 'bbaa237cba086a2e0c66d278bf74ea3a8a1c4254ee9da1ce88985cd55a966a78'
$expectedElf = '5b0e0e9298f03d4555fc75f4b0b5f9e10c8b9ac2197ff897a957a771b9ae4825'
if ((Get-FileHash -Algorithm SHA256 -LiteralPath $chunks).Hash -ne $expectedChunks) {
    throw 'UART chunk checksum mismatch'
}
$lines = @(Get-Content -LiteralPath $chunks)
if ($lines.Count -ne 94) { throw 'Expected 94 UART chunks' }
$pattern = '^printf ''%s'' ''([A-Za-z0-9+/=]{1,384})'' > "\$d/(\d{4})"$'
$pieces = for ($i = 0; $i -lt $lines.Count; $i++) {
    if ($lines[$i] -notmatch $pattern -or $Matches[2] -ne ('{0:D4}' -f $i)) {
        throw "Invalid or out-of-order UART chunk $i"
    }
    $Matches[1]
}
$bytes = [Convert]::FromBase64String(($pieces -join ''))
if ($bytes.Length -ne 26800) { throw 'Unexpected ELF size' }
$scratch = [IO.Directory]::CreateDirectory((Join-Path ([IO.Path]::GetTempPath()) ([guid]::NewGuid().ToString())))
$elf = Join-Path $scratch.FullName 'demo001'
[IO.File]::WriteAllBytes($elf, $bytes)
if ((Get-FileHash -Algorithm SHA256 -LiteralPath $elf).Hash -ne $expectedElf) {
    throw 'Reconstructed ELF checksum mismatch'
}
Write-Output "Verified 26,800-byte RV64 ELF at $elf"
```

On target, check `uname -m`, `uname -r`, the mounted `/proc`, and the presence of `/lib/libc.so.6` and `/lib/ld-linux-riscv64-lp64d.so.1`. Verify `mktemp`, `base64`, `cat`, `wc`, `sha256sum` and `chmod`. Check that `printf '%s' YWJj | base64 -d | sha256sum` yields the hash of `abc`, `ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad`. Create fresh scratch on the volatile executable rootfs:

```sh
d=$(mktemp -d /tmp/demo-001p.XXXXXX) && printf 'DEMO_READY %s\n' "$d"
```

Send each numbered line with the APP-001B pacing. Each line is replayable because it overwrites the numbered fragment. For unattended pacing, the sender can append ` && printf '%s\n' 'DEMO_CHUNK_OK NN'` with the expected four-digit index in place of `NN`. Wait for the marker on its own line (the terminal may echo the command), then the prompt. Stop on missing markers, errors or prompt timeout. Preserve the same shell and its `d` variable for the final step.

After acknowledging all 94 presentation chunks, run the following. Only proceed after `VERIFIED`. For the fallback, use its original package and pinned verification procedure. [Original operating instructions](https://github.com/LooiLe/Linux-booting-on-CVA6/blob/cdc7a0996b8e5e29b0d00b4d2ba2b6c72f18f84e/linux/apps/demo001/README.md)

```sh
expected=5b0e0e9298f03d4555fc75f4b0b5f9e10c8b9ac2197ff897a957a771b9ae4825
set -- "$d"/[0-9][0-9][0-9][0-9]
if [ "$#" -eq 94 ] &&
   cat "$@" > "$d/demo001.b64" &&
   base64 -d < "$d/demo001.b64" > "$d/demo001" &&
   [ "$(wc -c < "$d/demo001")" -eq 26800 ] &&
   printf '%s  %s\n' "$expected" "$d/demo001" | sha256sum -c - &&
   chmod 700 "$d/demo001"
then
    printf '%s\n' VERIFIED
else
    printf '%s\n' 'Transfer check failed'
fi
```

## Target acceptance session

In the authorized execution session, run `"$d/demo001" --demo; printf 'exit=%s\n' "$?"` and capture the entire transcript. Check:

- Distinct client and service PIDs and two worker TIDs. Report actual online CPU count and scheduling policy.
- For 5, 10, 25, 100 and 500 ms requests, check `poll_rc=0` and `revents=0`. Keep the measured elapsed values. The test's separate pipe stays empty with its writer open.
- The 100 and 1,000 jobs return 25 and 168 primes. The 1 ms deadline job expires cooperatively. Explicit cancellation produces `cancelled`, and the next small job still succeeds.
- The service answers a status request while a worker is running. Both sample workers complete batches within the shared interval. Record raw CPU times, voluntary and involuntary counter pairs and actual TIDs. Check that the one-hart restriction applies on target before interpreting the overlap. Zero involuntary deltas, unavailable counters, or insufficient complete batches limit scheduling conclusions. If necessary, revisit the workload, batch length or sampling window under review. Neither the tick nor either timeout establishes a timeslice or a real-time bound.
- Check `functional_checks=PASS retained_jobs=0`, `service_reaped=PASS` and exit zero. Save a failed or inconclusive run with its output.

For an interactive run, launch with no arguments. Use `submit LIMIT MS`, `status ID`, `collect ID`, `cancel ID`, `info`, `timeouts`, `sample` and `quit`. Use `collect` after a terminal result to release its slot. The sampling command requires an empty job table. Quit or send stdin EOF to close pipes and reap the service. The serial scratch directory is volatile.
