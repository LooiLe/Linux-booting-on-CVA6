# DEMO-001A — Linux IPC, threads and scheduling

## Scope and evidence

Audited on the personal computer on 2026-12-12 (Singapore). Local HEAD and fetched private `origin/main` both resolved to `dd8e3eccd16ea243957af2e63e9c3e1304306b8a`. Existing local edits were retained, and no merge was needed. The approved SHA3 v3 Genesys II has one RV64 hart. BOOT-001B.2 reached a Buildroot shell, one CPU RESET repeat boot is operator-confirmed, and APP-001B demonstrated native execution of the verified RV64 application. These prior runs establish the boot and application baseline. The new IPC, threading and timing tests are proposed. [Boot evidence](boot-validation.md) · [Application evidence](app-001b-validation.md)

The SDK root is `/home/looile/quasar-cva6-sdk-267794d` at `267794dfa2e217461719511297f6a57a4e7eb939` with Buildroot `72d9d4fa636a371ef9eb99c92a735ce9f6d829d5`. The effective kernel configuration is `build64_genesys2/build/linux-7.1.10/.config`, SHA-256 `afd55933964bff4a9ccf6dd1aa519d83f0008fffaae119d8712b416e4b5bd3fb`. It matched `configs/linux/.config` inside the verified deployment ZIP byte for byte. The built `arch/riscv/boot/Image.gz` also matched the packaged image, SHA-256 `be67b12f4b2b95ebc011f9739f42d5ae2e8361a30f407e251eec24c1396fec99`. The earlier board FIT check anchors the deployed kernel to the packaged kernel. This audit did not read board registers or its current runtime state.

## Kernel capabilities

Line numbers refer to that generated `.config` or to files under the saved Linux 7.1.10 build source directory.

| Capability | Effective setting or source | Finding |
| --- | --- | --- |
| POSIX message queues | L58 `# CONFIG_POSIX_MQUEUE is not set` | Unsupported on this build. SDK `mq_*` symbols do not make the kernel facility available. |
| System V IPC | L57 `# CONFIG_SYSVIPC is not set` | Unsupported, including System V message queues. |
| Pipes and timed waits | `fs/pipe.c:1054–1059`, `fs/select.c:1060,1092`; `CONFIG_EPOLL=y` L192 | Linux pipe, poll and ppoll syscalls present in source. The pair of pipes and timed poll behavior await on-board validation. |
| Process creation and loading | L183 `CONFIG_MULTIUSER=y`; L597,601 `CONFIG_BINFMT_ELF=y`, `CONFIG_BINFMT_SCRIPT=y`; `kernel/fork.c:2804–2850,3005`, `fs/exec.c:1924–1934` | ELF loading was observed in APP-001B. Separate client/service creation and exec in this demo remain untested. The source includes process creation variants subject to architecture selection. |
| Futex and pthread prerequisites | L189–191 `CONFIG_FUTEX=y`, `CONFIG_FUTEX_PI=y`, `CONFIG_FUTEX_PRIVATE_HASH=y` | Futex support compiled in. Pthread behavior and contention remain runtime checks. |
| Scheduler and preemption | L104–110 `CONFIG_PREEMPT_BUILD=y`, `CONFIG_PREEMPT_LAZY=y`, `CONFIG_PREEMPT_COUNT=y`, `CONFIG_PREEMPTION=y`; `CONFIG_PREEMPT` and `CONFIG_PREEMPT_DYNAMIC` unset. L294 SMP unset. | Scheduler-controlled lazy preemption. The configuration does not select PREEMPT_RT. Run both workers at normal scheduling policy and confirm the observed CPU and policy on target. |
| Clock and tick | L87–90 `CONFIG_HZ_PERIODIC=y`, `CONFIG_NO_HZ_IDLE`, `CONFIG_NO_HZ` and `CONFIG_HIGH_RES_TIMERS` unset. L368–372 `CONFIG_HZ_100=y`, `CONFIG_HZ=100`. L115 `CONFIG_TICK_CPU_ACCOUNTING=y`; L1774 `CONFIG_RISCV_TIMER=y`. | A nominal 10 ms periodic tick. The tick period is not a guaranteed scheduling timeslice or timer-response bound. Report measured values with tick-accounting limits. |
| Other timer facilities | L185 `CONFIG_POSIX_TIMERS=y`, L194 `CONFIG_TIMERFD=y`, L195 `CONFIG_EVENTFD=y` | Compiled in. The demo only needs clocks and bounded poll waits. |
| Per-task statistics | L1995 `CONFIG_PROC_FS=y`, L1997 `CONFIG_PROC_SYSCTL=y`; `fs/proc/array.c:400–401` prints `nvcsw` and `nivcsw` | Read `/proc/<pid>/task/<tid>/status` for voluntary and involuntary counters while each worker is alive. Confirm the proc mount and the fields at runtime. |
| Optional accounting and tracing | L119 `CONFIG_TASKSTATS` unset, L213 `CONFIG_PERF_EVENTS` unset, L2231 `CONFIG_DEBUG_FS` unset, L2280 `CONFIG_SCHEDSTATS` unset and L2313 `CONFIG_FTRACE` unset despite `CONFIG_TRACING_SUPPORT=y` at L2312 | Do not require taskstats netlink, perf, ftrace or extended scheduler statistics. Basic per-thread counters remain available through procfs. L131 `CONFIG_IKCONFIG` is unset, so a live config export is not an acceptance prerequisite. |

## SDK and deployed userspace

The revised deployment initramfs was verified at SHA-256 `a85956dbb0cdfb06236a14afd35ce2839f62ae400b0b0ebe39fba989f0295e31`. CPIO inspection found BusyBox `bin/ps`, `usr/bin/top` and `usr/bin/chrt` symlinks. The deployed `/lib/libc.so.6` matched the SDK target copy byte for byte. The LP64D loader is `/lib/ld-linux-riscv64-lp64d.so.1`. Confirm applet options and `/proc` live. Keep the first-run inspection based on proc files, with no policy changes via `chrt`.

The host-only link probe is `build/demo-001a/api-probe.c` (ignored scratch). From the existing SDK root the exact command was:

```sh
"$PWD/build64_genesys2/host/bin/riscv64-buildroot-linux-gnu-gcc" \
  -Os -Wall -Wextra -Werror -pthread "$OUT/api-probe.c" -o "$OUT/api-probe"
```

`OUT` is the Windows project’s `build/demo-001a` directory as seen from WSL. GCC 14.4.0 reports triple `riscv64-buildroot-linux-gnu`. The probe linked RV64 LP64D with `-pthread`; its only NEEDED entries were `libc.so.6` and the dynamic loader. No `-lrt` or extra standalone pthread library was required. Linked symbols include `pthread_create/join`, mutex lock/unlock, condition signal/timedwait, `clock_gettime`, `getpid`, `gettid`, `pipe`, `poll`, and `mq_open/close/unlink/timedsend/timedreceive`. The latter resolve in glibc but the kernel cannot provide those queues. The clock probes referenced `CLOCK_MONOTONIC` and `CLOCK_THREAD_CPUTIME_ID`. Probe SHA-256 `e3d9cf1b9f550868b98b14a50d2cf17ca9a5a1adebb7f0b9371c2ea5e19175f3`. This is link evidence only. The probe was not executed and is not the demonstration.

## Recommended IPC and design

Use **two anonymous pipes**, one for client requests and one for service replies. The launcher uses `fork` and an internal service mode in the same executable, then acts as the client with exclusive ownership of the UART input and output. Close unused pipe ends immediately in both processes, and account for descriptor inheritance if an exec is used. This needs neither a persistent IPC endpoint nor any rebuild. Pipes are byte streams, so frame messages explicitly and handle partial reads/writes, EINTR, EOF and EPIPE. The service sends framed responses rather than printing directly to the serial terminal. [Linux pipe semantics](https://man7.org/linux/man-pages/man2/pipe.2.html) · [Timed poll semantics](https://man7.org/linux/man-pages/man2/poll.2.html)

- Use numbered requests and terminal replies with explicit lengths and bounded fields. Commands are submit, status, cancel and quit. Enforce bounded prime ranges, queue depth, request lengths and deadlines before enqueueing. Reject excess work promptly. A successful job reports count and checksum against a known range.
- The service control thread handles IPC and remains responsive while two worker pthreads count primes. The worker queue uses a mutex and a condition variable with a predicate loop. Job state transitions under the mutex are queued, running and exactly one of completed, deadline exceeded, cancelled or failed. Do not hold the lock during prime computation or blocking I/O. Workers publish progress per bounded batch and notify the control loop through a bounded mechanism such as eventfd, which is compiled in. Handle busy clients without unbounded output buffers.
- Use `CLOCK_MONOTONIC` for absolute application deadlines. Workers check deadline and cancel requests at bounded batch boundaries. Queued expiry is handled by the service. Workers return cooperatively and are joined during shutdown. Avoid asynchronous thread cancellation. Poll uses finite timeouts and recomputes remaining time after interruptions.
- Collect each worker's own `CLOCK_THREAD_CPUTIME_ID`, PID, TID, batches processed and monotonic timestamps. Collect procfs context-switch counts before and after while the workers exist. Report counter deltas and CPU-accounting granularity. Both workers should make progress in the same bounded wall-clock observation interval on a single online CPU. Their execution is interleaved. Involuntary counters during a runnable phase corroborate scheduling, but aggregate counters do not identify an exact preemption instant or a timeslice. [Per-task procfs fields](https://man7.org/linux/man-pages/man5/proc_pid_status.5.html) · [Linux scheduling policies](https://man7.org/linux/man-pages/man7/sched.7.html)
- Provide `--demo` for a bounded, deterministic script and an interactive mode for one terminal. Print short summaries from the client. Calibrate a start-barrier test long enough to span several ticks but enforce an outer watchdog. If the hardware is too fast or slow for the chosen sample, record an inconclusive overlap test and adjust within fixed workload bounds.

Proposed tracked files for DEMO-001B are `linux/apps/demo001/main.c` (launcher and scripted/interactive client), `ipc.c` and `ipc.h` (bounded framing and I/O), `service.c` and `service.h` (queue and workers), `prime.c` and `prime.h` (bounded prime count), plus build and operation instructions. Keep probe builds and logs outside Git. For the later approved transfer, use the private repository and the successful APP-001B paced UART mechanism with checksums. No transfer was performed here.

## Planned acceptance tests

| Test | Pass evidence |
| --- | --- |
| Two processes and IPC | Report distinct client/service PIDs. Send a request through the request pipe and obtain the correlated response through the reply pipe. |
| Threads and accounting | Observe two distinct worker TIDs in the same service PID under `/proc/<pid>/task/`. Under concurrent submissions verify unique IDs, queue limits, known result, exactly one terminal reply per accepted job and a consistent final job count. |
| Scheduling under load | Confirm one online CPU and default policy. Start two bounded CPU-bound jobs together. Across a shared wall interval, both TIDs advance batch counts and accumulate CPU time. Report voluntary/involuntary counter deltas for both. Avoid sleeps and printing in the computation loop. Lack of a measurable delta with the tick accounting makes the measurement inconclusive. |
| Genuine kernel wait timeout | Use an empty reply pipe with its writer still open and a controlled no-reply window. Positive timeout (for example 200 ms) on `poll` returns zero. Record monotonic elapsed time, requested interval and any EINTR separately. EOF or a deadline status reply cannot pass this test. |
| Job completion and deliberate miss | Run a small known prime task to completion (e.g. count 25 for 2–100). Start a longer bounded job behind a start barrier with a deadline below measured runtime, then verify one deadline-exceeded outcome. Repeat only within the allowed time budget. |
| Responsiveness | While workers are computing, send a status query and observe a correlated reply before terminal job completion; report measured latency without a hard real-time claim. |
| Shutdown | Stop submission, request shutdown, cancel remaining jobs cooperatively, join the workers, close pipe ends and reap the service. Test EOF and bounded failure handling. Verify no child or persistent IPC object remains. |

A poll timeout is a kernel wait result. A job deadline is a userspace rule. A scheduler timeslice is an internal scheduling decision. The demo measures the first two explicitly and reports scheduling evidence from CPU-time and context-switch observations.

## Next task

DEMO-001P adds a distinct live presentation experiment. The client uses the same framed pipes to query two CPU-bound workers about every 300 ms. Each worker publishes completed batches with one atomic store and samples its own CPU clock on the first completed batch and every eighth thereafter. The service returns separate snapshots and never holds the shared job mutex during pipe or terminal I/O. The default live observation window is 20 seconds. The validated 400 ms experiment and original UART package are retained. [Presentation validation and operating notes](demo-001p-host-validation.md)

DEMO-001B implements the pipe design under `linux/apps/demo001/`. The client pulls bounded status snapshots over the reply pipe. The service retains terminal jobs until collection and uses separate sample jobs with a shared time window and boundary-only accounting. The [implementation record](demo-001b-host-validation.md) records host and ELF checks. [Operating instructions](../linux/apps/demo001/README.md) cover the prepared UART package. Board validation remains a separate step. The supervisor-directed order is Linux functionality demo, QUASAR presentation, secure Linux boot, then deferred crypto benchmarking and accelerator integration. ML-DSA secure boot is anticipated and still requires supervisor confirmation.
