# DEMO-001B — Implementation and host validation

**2026-12-14, personal computer.** Local HEAD, cached `origin/main` and live GitHub `refs/heads/main` resolved to `dd8e3eccd16ea243957af2e63e9c3e1304306b8a`. No merge was needed. Prior local documentation and deployment files were retained. BOOT-001 ZIP SHA-256 remains `1bd20ec48e2481c1a3bfe7f01745de9bce32707b47da969bf19ae048879a1edd`. The deployment and SDK were left intact. The findings and package are local and uncommitted.

## Implementation

The launcher in `linux/apps/demo001/main.c` forks before threads are created, closes unused descriptors and owns the terminal. `ipc.c` implements bounded framing, finite I/O and pipe error handling. `service.c` runs an eight-slot queue and two pthread workers with a separate control thread, mutex, condition variable and cooperative atomic cancellation. `prime.c` counts primes in batches of up to 256 candidates. The scripted mode tests known results, timeout behavior and accounting. Interactive commands allow polling, cancellation and terminal-result collection. The scheduling sample uses a 400 ms shared window with no deliberate sleeps, yields, logging or application locks inside worker compute loops. [Operating instructions](../linux/apps/demo001/README.md) · [Capability audit](demo-001-design.md)

## Reproduction

From the repository root in WSL:

```sh
make -C linux/apps/demo001 test OUT=../../../build/demo-001b/host
cc=/home/looile/quasar-cva6-sdk-267794d/build64_genesys2/host/bin/riscv64-buildroot-linux-gnu-gcc
make -C linux/apps/demo001 OUT=../../../build/demo-001b/rv64 CC="$cc" \
    CFLAGS='-Os -march=rv64gc -mabi=lp64d' LDFLAGS=-s
file build/demo-001b/rv64/demo001
readelf -h -l -A -d -V -W build/demo-001b/rv64/demo001
sha256sum build/demo-001b/rv64/demo001
python3 linux/apps/demo001/pack_uart.py build/demo-001b/rv64/demo001 linux/apps/demo001/transfer
```

The Makefile appends `-std=c11 -Wall -Wextra -Wpedantic -Werror -pthread` and builds `main.c ipc.c service.c prime.c`; the host default is `-O2`. The compiler is SDK GCC 14.4.0, target `riscv64-buildroot-linux-gnu`. The initial Makefile target split an absolute output path at spaces. The recipe now quotes the output path, and the four binaries from the initial attempt were moved into local scratch.

## Host and artifact results

- The native suite passed known counts, fragmented frames with EINTR, clean EOF, truncated/stalled frames, EPIPE, corrupt headers, reserved fields, queue saturation, terminal collection, a running-worker cancellation and child shutdown on lost client. Ten repeated suite and demo executions passed and reported child reaping. Malformed interactive commands and an unknown job ID were rejected, then interactive quit succeeded.
- ASan and UBSan ran the suite and scripted demo with no reported errors (`-O1 -g -fsanitize=address,undefined -fno-omit-frame-pointer -fno-pie`, linking with `-no-pie`). Leak detection was enabled for ordinary exit. Forked children use `_exit`, which bypasses exit-time leak checking; no exhaustive child leak or race detection is claimed. Protocol cleanup and successful child reaping are separate observed checks.
- A supplementary WSL run pinned all application threads to a single host CPU with `taskset -c`. WSL still reported 14 system-wide online CPUs. Client PID 997 and service PID 998 were distinct, with worker TIDs 999 and 1000. The 5, 10, 25, 100 and 500 ms poll requests returned zero and took **5,078 / 10,149 / 25,109 / 100,174 / 500,404 µs**, respectively. A 1 ms application deadline expired separately. On the sample window, TIDs 1000 and 999 completed 2,982 and 2,953 batches and recorded 215,050,569 and 218,053,327 CPU ns. Their voluntary counters stayed at 9 and 8. Involuntary counters went from 0 to 67 and 0 to 69. A status reply arrived while a sample worker was running, with a measured round trip of 17 µs. These are WSL host measurements. Logs are under the ignored `build/demo-001b/` path.
- The RV64 executable is a stripped little-endian RISC-V ELF64 PIE (`ET_DYN`), flags `0x5` (RVC and double-float ABI), entry offset `0x1c30`, RX load region at relative VA `0x0` and RW at `0x4bd0`. Its interpreter is `/lib/ld-linux-riscv64-lp64d.so.1` and DT_NEEDED entries are `libc.so.6` and `ld-linux-riscv64-lp64d.so.1`. Its Linux ABI note reports 7.0.0. The ELF attributes include the SDK's wider Zicntr, Zihpm, Zcb, Zbc and Zkn-family declarations despite the application compile flag `rv64gc`. The [APP-001 baseline](app-001a-userspace.md) documents this SDK behavior.
- The approved ZIP's `BOOT-001-deployment/images/rootfs.cpio.gz` matched SHA-256 `a85956dbb0cdfb06236a14afd35ce2839f62ae400b0b0ebe39fba989f0295e31`. The interpreter and libc extracted from that archive matched the Buildroot target runtime copies byte for byte. The SDK link-time sysroot libc differs bytewise from the packaged copy. Checking the actual deployed dynamic symbol tables verified all 53 imported symbol/version pairs, covering `GLIBC_2.27`, `GLIBC_2.30`, `GLIBC_2.34` and `GLIBC_2.38`. This supports offline compatibility. CVA6 execution and instruction coverage remain open.
- Executable `build/demo-001b/rv64/demo001` is **18,608 bytes**, SHA-256 **`a52f4f1b819997abf367a963c9a2a2b641dbbdc87cdd767d62e3ad57af7bf2ee`**. All **65** numbered UART commands replayed in WSL scratch, yielding 24,812 Base64 characters. Decoding reproduced the ELF byte for byte and both manifest hashes passed.

## Application paths in the proposed Git transfer

The 14 application paths below are relative to `linux/apps/demo001/` and total **66,594 bytes** in the local working tree at review. The combined synchronization proposal also includes the relevant engineering records and LaTeX sources. Both transfer text files use LF through `transfer/.gitattributes`. The chunk file carries the ELF. The standalone binary, PDFs, raw logs and prior deployment files are excluded.

| Path | Bytes | SHA-256 |
| --- | ---: | --- |
| `ipc.c` | 2692 | `4b01587acb70ebec7fbdcaa42be128baee9c652d3f909a68a82127417c194116` |
| `ipc.h` | 789 | `8d03b177584951d1de27786ecf04089864fc10914f05aaca596e9deea625f61d` |
| `main.c` | 11218 | `c148358b21b3378efd5b0b770f73bcc3cac630a00cee416ccbf4985a28b8c7ff` |
| `Makefile` | 487 | `ae6beb702c7117b694304580adedef2dcd0b967f4c443c3b3e76b58af5092a85` |
| `pack_uart.py` | 1369 | `e662107b4d1ec06ee820052c1e98b3537aeaa8164ac919c5538d61a15d7481a9` |
| `prime.c` | 351 | `43e7b33c74e1309841a015f3cc700aba5f2f7c9198364ce783050f6caf076094` |
| `prime.h` | 177 | `915be4da96d0d7211686e5976551fe587dc58a9263e67d12c6e202fdc684716f` |
| `README.md` | 7023 | `fb40a6066c36038fe73083b7b3295d0ea633c67cf4e3a8df96ff487667ffeadc` |
| `service.c` | 10058 | `27ed8794103b2233e54483a996cd4283da62fd27d60c318f17c4ce35d96178f3` |
| `service.h` | 150 | `c1505846236df5e517f10cfb7862d4e7e7365572fe9deb6896da221059edc115` |
| `test.c` | 5539 | `9b66764f88b6a4594661cd324ae4fd88358f633d3ab8ac09ab10244daddc2922` |
| `transfer/.gitattributes` | 18 | `667b93be6ede617192a0c6ac9e3664b1727402239531277b6cd47b53e73a6535` |
| `transfer/SHA256SUMS.txt` | 156 | `7a6df7b2955a3e702c44daf3187e9a46f56306248b211775cb2f1ed0ca2f039d` |
| `transfer/uart-chunks.txt` | 26567 | `67b66ec063218e1c8125750c6a933f01799b6d538d4e5c4cded766b209593513` |

## Manual and next checkpoint

During the synchronization review, a fresh cross-build of the demo source with the existing SDK matched the 18,608-byte ELF exactly. The UART package independently reconstructed the same bytes from the two transfer text files. The SDK-free PowerShell reconstruction in the operating instructions also passed. GitHub reported that the destination is private and that live `main` still matched the reviewed revision. Transfer approval and target execution were pending at this checkpoint.

The local manual incorporates the procedure in §§9.7.3 and 9.10, Chapter 12, Chapter 13, and Appendices D and E. The review PDF is `manual/build/demo-001b-review/main.pdf`. The chapter label uses the existing small bold label with Liberation Sans upright, which is the face XeLaTeX previously substituted when bold small caps were requested. All 14 chapters, five appendices and IEEE mappings were preserved. XeLaTeX/Biber produced 72 A4 pages. Visual review covered physical pages 5, 7, 45, 47, 57, 59, 71 and 72. There were no unresolved references or citations, missing glyphs, overfull boxes or font substitutions in the final log. Underfull box notices remain.

**DEMO-001C, work computer:** After approval, retrieve the 14 paths, verify the chunk hash and reuse the APP-001B paced UART procedure. Reconstruct and hash the executable in volatile target storage before running it. Capture the target's real poll timings, job and worker results, CPU-time and context-switch deltas, status responsiveness, exit code and child reaping. Check that only one CPU is online. Record insufficient sampling as inconclusive and calibrate bounded workload parameters before the presentation. Board communication and Git transfer remain pending.
