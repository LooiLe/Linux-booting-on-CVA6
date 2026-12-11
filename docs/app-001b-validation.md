# APP-001B — native hello on CVA6 Linux

**PASS on 2026-12-11 (Singapore).** The operator reported `Hello from CVA6 Linux!` followed by `0` from the immediate `echo $?`. This establishes native execution of the verified application on the existing SHA3 v3 Genesys II Buildroot Linux 7.1.10 system. Work-computer revision `3438b2991395fcd6e8448a939f8640eb3f3c13dd`.

The operator's UART output confirmed `riscv64`, the LP64D interpreter, `libc.so.6`, all six transfer utilities, the Base64/SHA-256 probe, and a writable `/tmp` tmpfs without `noexec`. The scratch file checksum reported `OK`. Ethernet was operator-confirmed disconnected. No FPGA reset or programming, SD write or SDK rebuild was performed by Codex.

The work computer reconstructed the approved ELF from the 22 committed chunks. The paced serial sender used COM3 at 115200 8N1 with flow control disabled. It waited for a success marker and a prompt after each command, and stopped after the target verified `/tmp/app-001.MbMRuT/hello`. Both copies were 6,248 bytes with SHA-256 `3402c368d445968cf9ada3b752410aea277f244af6ddf41c2b1f79e998cc044b`. The target printed `hello: OK`. [Host validation and transfer procedure](app-001a-userspace.md)

| Capture on the work computer | Bytes | SHA-256 | Scope |
| --- | ---: | --- | --- |
| `logs/APP-001B-hello.log` | 18,796 | `a76c1cd6fc91ea034da47bfc08a131bb90acbe1678967a6dc76b2454a53cff0f` | Preflight and initial manual chunk attempts. |
| `logs/APP-001B-hello-paced-20261211-161331-556.log` | 12,405 | `51b7dbfaa37913189241e38c188478b6e091a7b4ad6be2fe663f34aec18c9d9a` | Automated transfer and target verification. |

The execution and exit status are evidenced by the operator's pasted terminal output. No execution capture was identified in the two local logs. The scratch directory is volatile. This run validates this specific dynamic executable and its runtime path.
