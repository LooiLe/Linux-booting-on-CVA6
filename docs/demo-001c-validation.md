# DEMO-001C — Physical Linux functionality validation

**PASS, 2026-12-14 (Singapore), work computer.** The approved demo ran on the existing SHA3 v3 Genesys II Linux 7.1.10 root shell. The operator confirmed the board was still running and closed PuTTY before the sender acquired COM3. The target reported `riscv64`, one online CPU (`0`), the LP64D loader and libc, usable procfs and writable executable `/tmp` tmpfs. No Ethernet connection, reset, programming, SD write or accelerator MMIO was used in this validation. The loaded configuration was inherited from the operator-confirmed setup. No bitstream readback was performed.

Work checkout `cdc7a0996b8e5e29b0d00b4d2ba2b6c72f18f84e` was fast-forwarded from private GitHub `main`. All 65 chunks passed paced transfer and acknowledgement over COM3 at 115200 8N1 with flow control disabled. Host reconstruction and target `/tmp/demo-001.mwpB7t/demo001` both measured 18,608 bytes and SHA-256 `a52f4f1b819997abf367a963c9a2a2b641dbbdc87cdd767d62e3ad57af7bf2ee`. A fresh target checksum passed before each execution. [Host reference](demo-001b-host-validation.md)

## Automated run

Client PID 159 and service PID 160 exchanged pipe requests and replies. Worker TIDs 161 and 162 completed jobs, with counts of 25 and 168 primes for limits 100 and 1,000. The cooperative deadline expired, explicit cancellation was observed and a subsequent small job succeeded. A status request returned `running` in 10,662 µs. The capture reports `functional_checks=PASS retained_jobs=0`, `service_reaped=PASS` and `exit=0`. Worker joining is established by the inspected clean-shutdown path and successful reaping. The capture does not include a separate pthread join trace.

| Requested poll (ms) | CVA6 elapsed (µs) | WSL elapsed (µs) | CVA6 return / revents / EINTR |
| ---: | ---: | ---: | --- |
| 5 | 7,054 | 5,078 | 0 / 0 / 0 |
| 10 | 18,333 | 10,149 | 0 / 0 / 0 |
| 25 | 28,348 | 25,109 | 0 / 0 / 0 |
| 100 | 108,956 | 100,174 | 0 / 0 / 0 |
| 500 | 509,979 | 500,404 | 0 / 0 / 0 |

The separate open-writer empty-pipe test returned zero for all five requests. These are individual elapsed observations under the ordinary scheduler, with policy reported as `0`. Worst-case latency was not measured. They establish neither a fixed timeslice nor a hard real-time bound. Application expiry is a separate cooperative mechanism.

| Worker TID | Batches inside shared 400 ms window | CPU ns | Voluntary | Involuntary |
| ---: | ---: | ---: | --- | --- |
| 161 | 5 | 134,955,280 | 12 → 12 (+0) | 5 → 27 (+22) |
| 162 | 5 | 133,198,120 | 8 → 8 (+0) | 7 → 26 (+19) |

Both CPU-bound workers made progress in the same observation interval on one online CPU. This supports interleaved execution. The aggregate counters do not establish the chronological order or duration of individual scheduling slices. CPU-time and procfs counters include boundary overhead. The WSL affinity run reported 2,982 and 2,953 batches with +67 and +69 involuntary switches. Its counts and timing are a host comparison, not target acceptance thresholds. No calibration was required for this CVA6 run.

## Interactive-mode run

Client PID 172, service PID 174 and workers 175 and 176. A bounded sequence supplied commands to the interactive interface via stdin. It submitted two jobs, queried the long job while running, cancelled it, collected the short job's 25-prime result, and confirmed zero retained jobs. `quit` led to `service_reaped=PASS` and `exit=0`. This exercised the interactive command path. A live presentation rehearsal remains a separate activity.

## Preserved work-computer evidence

| Local log | Bytes | SHA-256 |
| --- | ---: | --- |
| `logs/DEMO-001C-transfer-20261214-110256-574.log` | 36,944 | `9ecc10f2996263dce9d72e775584ea430964f69a38c7801bdf4d960f9ca16fcb` |
| `logs/DEMO-001C-demo-20261214-110407-707.log` | 1,919 | `62f1c111d1adad0afdaf613c653c94547103793f316f1936fa1091024f44e0bf` |
| `logs/DEMO-001C-interactive-20261214-110444-099.log` | 1,408 | `e0030f19f735fb737a6bd51e5cb413871401a5debf83608e54a140d35f0a9c89` |

For rehearsal, confirm the existing shell and checksum, open a fresh capture, run `./demo001 --demo` from the verified scratch directory and record `echo $?` immediately. Show the separate process IDs, both worker rows and the poll table. Follow with the bounded interactive sequence above. If `/tmp` was cleared, repeat the verified transfer. Preserve any failure or inconclusive sample before proposing a change.
