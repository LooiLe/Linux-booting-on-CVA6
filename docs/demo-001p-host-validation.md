# DEMO-001P — Live presentation host validation

**14 December 2026, personal computer.** Local and live private `main` matched `b8feefd23055fcf44a5f802ec5ee688172e57ce0` (DOC-001). The physical DEMO-001C evidence is at `b99379c2b54e11e351d048647e5f7985d27d0c7a`. The local two unrelated Markdown edits and both extracted deployment directories were preserved. DEMO-001P is local and awaits approval. [Physical baseline](demo-001c-validation.md) · [Presentation operation](../linux/apps/demo001/README.md)

## Implementation and measurement scope

`--present` adds an ASCII sequence for environment and process IDs, scripted jobs, an extended worker window, genuine pipe timeouts and cleanup. The default is a nominal 65 seconds with a 20-second worker window. Use `--duration 8..90`, `--sample 2..30` with at least four seconds outside the sample, and optional `--step` for Enter or bounded auto-advance. IPC and timeout overhead adds to the pacing budget. The enhancement keeps the original `--demo` behavior, 400 ms controlled experiment and interactive command interface. The original DEMO-001C binary and 65-chunk file remained byte-identical.

The two physical pipes and fixed frame format are reused. The new LIVE_SAMPLE request creates two jobs and opens a common monotonic window through the existing worker barrier. Each worker counts primes in batches of up to 256 candidates. It publishes completed batches with a release atomic store and reads its own thread CPU clock on the first full batch and every eighth thereafter. There are no worker sleeps, yields, logging or job-state mutex operations in the compute loop. The service control thread reads atomics and copies a response while holding the job mutex, then releases it before pipe I/O.

The client polls both jobs approximately every 300 ms. Each row is its own IPC exchange. Batch and CPU counters are independently sampled, so the CPU value may lag the displayed batch count. Procfs counters are taken at the window boundaries and include measurement overhead. The status traffic, atomic stores and clock sampling add overhead. No per-batch trace buffer was added. The view can show monotonic sampled progress and final counter deltas. It cannot reconstruct scheduling transitions, infer a fixed time slice or measure worst-case latency.

## Observed WSL results

- Native strict-warning C regression tests and the new presentation checks passed. Coverage includes frame errors and EOF, queue capacity, running cancellation, collection and reaping, duration validation, live monotonic counters and both automatic and step-through operation. The original `--demo` and an interactive submission of 100 followed by status and quit passed. ASan and UBSan repeated the regression and presentation tests without reported errors. The forked service uses `_exit`, which bypasses exit-time leak detection.
- One `taskset -c` WSL run completed the default sequence in **65.913 s** before final reaping. WSL reported 14 online CPUs and one CPU allowed by affinity. Both workers accumulated progress throughout the shared window. TID 1478 completed 206,042 batches and reported 10,276 ms CPU time, voluntary count 10→10 and involuntary count 0→3,205. TID 1477 completed 206,161 batches and reported 10,274 ms CPU time, voluntary count 8→8 and involuntary count 8→3,227. These are the host clock values and counter observations. The final snapshots arrived at 20,237 ms.
- Poll requests of 5, 10, 25, 100 and 500 ms returned zero with zero event flags and interruptions. Observed elapsed times were 5,160, 10,140, 25,151, 100,063 and 500,577 µs. The explicit cancellation and cooperative 1 ms job deadline were separate checks. Post-cancellation work finished with the expected prime count and zero retained jobs.
- The default run generated 12,365 bytes of plain ASCII. Peak snapshot output is two short rows per refresh. At 115200 8N1 the theoretical payload ceiling is 11,520 bytes per second. Most host lines fit 80 columns. The WSL environment banner reached 90 characters because of its longer kernel release string. No actual PuTTY or UART session was performed for DEMO-001P. Raw host logs are ignored under `build/demo-001p/`.

```text
request  LIVE      arg1=20 arg2=0
response LIVE      rc=0 round_trip_us=8529
Elapsed ms |     TID | Batches | Delta |      CPU ms | RTT us | State
        11 |    1478 |     208 |   208 |           6 |     12 | running
        11 |    1477 |     200 |   200 |           5 |      4 | running
...
     20237 |    1478 |  206042 |   587 |       10276 |     73 | done
     20237 |    1477 |  206161 |   531 |       10274 |     22 | done
presentation_checks=PASS elapsed_ms=65913
service_reaped=PASS
```

## ELF and transfer package

Used GCC 14.4.0 at `/home/looile/quasar-cva6-sdk-267794d/build64_genesys2/host/bin/riscv64-buildroot-linux-gnu-gcc`. Commands from the repository root:

```sh
make -C linux/apps/demo001 test-present OUT=../../../build/demo-001p/host
cc=/home/looile/quasar-cva6-sdk-267794d/build64_genesys2/host/bin/riscv64-buildroot-linux-gnu-gcc
make -C linux/apps/demo001 OUT=../../../build/demo-001p/rv64 CC="$cc" \
    CFLAGS='-Os -march=rv64gc -mabi=lp64d' LDFLAGS=-s
readelf -h -l -A -d -V -W build/demo-001p/rv64/demo001
python3 linux/apps/demo001/pack_uart.py build/demo-001p/rv64/demo001 linux/apps/demo001/transfer-presentation
```

The Makefile adds `-std=c11 -Wall -Wextra -Wpedantic -Werror -pthread`. The host ELF inspection shows a stripped little-endian RV64 LP64D PIE, entry offset `0x1e34`, RVC, double-float ABI, and interpreter `/lib/ld-linux-riscv64-lp64d.so.1`. DT_NEEDED names the loader and `libc.so.6`. Wider SDK ISA attributes, including Zbc and the Zkn family, are retained. The approved deployment initramfs passed SHA-256 before extraction. All 56 required symbol/version pairs were found in its loader and libc. The versions were GLIBC 2.27, 2.30, 2.34 and 2.38.

| Artifact | Verification |
| --- | --- |
| `build/demo-001p/rv64/demo001` | 26,800 bytes. SHA-256 `5b0e0e9298f03d4555fc75f4b0b5f9e10c8b9ac2197ff897a957a771b9ae4825`. |
| `linux/apps/demo001/transfer-presentation/uart-chunks.txt` | 94 commands and 35,736 Base64 characters. SHA-256 `bbaa237cba086a2e0c66d278bf74ea3a8a1c4254ee9da1ce88985cd55a966a78`. |
| `linux/apps/demo001/transfer-presentation/SHA256SUMS.txt` | Both hashes passed after shell replay. The rebuilt bytes compared equal, and the independent PowerShell procedure also passed. |
| Original DEMO-001C ELF | Kept in `build/demo-001b/rv64/demo001`, 18,608 bytes, SHA-256 `a52f4f1b819997abf367a963c9a2a2b641dbbdc87cdd767d62e3ad57af7bf2ee`. The original tracked `transfer/` stayed unchanged. |

## Documentation and next work-computer run

Updated manual §§9.7.3, 9.10 and 12.6 and Appendices D/E. XeLaTeX and Biber built `manual/build/demo-001p-review/main.pdf`, 72 A4 pages. SHA-256 `05463528bc03e8628b17f20ca706a5884ac6a9b21a9c555569d8a177d525a584`. The final log reported 12 underfull box notices and no undefined citations or references, missing glyphs, overfull boxes or font warnings. The 51 reference entries and affected named destinations resolved. Visual review covered the updated application procedure, continued acceptance table, evidence sections, troubleshooting table and rehearsal appendix.

After an approved Git transfer and separate target authorization, check the work computer's existing serial shell and utilities. Use the paced sender and 94-chunk manifest in a new target scratch directory. Confirm the presentation ELF hash on target before execution. Run `./demo001 --demo` to check the enhanced executable's legacy mode, then capture `./demo001 --present` and its exit code. Compare current running-worker rows and final counters, check the observed duration and readability at 115200 8N1, and record all five poll results, cancellation, deadline expiry and clean child reaping. Rehearse `--step` with an operator. Use the original DEMO-001C package if the live mode is unavailable or inconclusive. Keep captures on the work computer. No board operation or SDK rebuild took place during DEMO-001P.
