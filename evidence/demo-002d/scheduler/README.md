# DEMO-002D recorded CPU 0 scheduler evidence

This bundle contains the exact seven inputs required by the synchronized DEMO-002E importer. The source was the accepted Stage D capture from the work computer. The approved bundle was published to the private repository at `3fd5ccfe6c45d377412dfbf46149eb8f578d9d0e` for personal-computer use. The package contains the recorded workload and trace, including task names, process and worker IDs, monotonic timestamps, the target boot ID, and firmware and application provenance hashes. [Run record](../../../docs/demo-002e-validation.md)

## Verify and launch on Windows

From the root of the synchronized private repository, verify all seven files against the portable checksum inventory:

    $bundle = 'evidence/demo-002d/scheduler'
    Get-Content "$bundle/PORTABLE-SHA256SUMS.txt" | ForEach-Object {
        $digest, $name = $_ -split '  ', 2
        if ((Get-FileHash -LiteralPath (Join-Path $bundle $name) -Algorithm SHA256).Hash -ine $digest) {
            throw "Checksum mismatch: $name"
        }
        "OK $name"
    }

Start the recorded dashboard from the same root using the installed Python environment documented in the dashboard README:

    powershell -File tools/demo-dashboard/launch.ps1 -SchedulerTrace 'evidence/demo-002d/scheduler'

Open http://127.0.0.1:8765/scheduler, or select **Recorded scheduler trace** from the dashboard home page. The trace should show CPU 0, 493 switches, 492 complete intervals and zero recorded loss. Recorded mode uses the replay clock and runs without serial hardware. [Dashboard instructions](../../../tools/demo-dashboard/README.md)

## Byte preservation

The original target SHA256SUMS validates its five listed files. PORTABLE-SHA256SUMS.txt covers all seven importer inputs, including the original checksum file and independently accepted interval CSV. Git attributes preserve the original file bytes across Windows and Linux, including the CRLF interval CSV. If verification fails, retrieve a fresh copy from the approved private repository revision and recheck it before starting replay.
