# APP-001A — first CVA6 Linux userspace application

## Scope and inputs

Host-side validation on 2026-12-11 (Singapore). The operator reports BOOT-001B.2 passed on SHA3 v3 with Linux 7.1.10 and Buildroot, followed by a successful CPU RESET repeat boot. Further reset and cold-boot tests are deferred. The reviewed engineering reference is `512ae849063a3993ed5c090de061a7c11ba53ec5`. This task used local HEAD `103cc1d7739a6b8042bbef22f2d29f160126ce1f` plus the existing working-tree edits. It did not merge or synchronize branches.

| Input | Verified value |
| --- | --- |
| SDK and Buildroot | `267794dfa2e217461719511297f6a57a4e7eb939` and `72d9d4fa636a371ef9eb99c92a735ce9f6d829d5` |
| GCC executable | `/home/looile/quasar-cva6-sdk-267794d/build64_genesys2/host/bin/riscv64-buildroot-linux-gnu-gcc` |
| Implementation and version | Buildroot's `toolchain-wrapper` entry point, GCC 14.4.0 reporting `Buildroot -g72d9d4fa` |
| Target triple | `riscv64-buildroot-linux-gnu` |
| Sysroot | `/home/looile/quasar-cva6-sdk-267794d/build64_genesys2/host/riscv64-buildroot-linux-gnu/sysroot` |
| Compiler defaults | `lp64d` and `rv64imafdc_zicntr_zicsr_zifencei_zihpm_zca_zcb_zbc_zbkb_zbkc_zbkx_zkn_zknd_zkne_zknh` |

From the repository root in WSL, the build command was:

```sh
/home/looile/quasar-cva6-sdk-267794d/build64_genesys2/host/bin/riscv64-buildroot-linux-gnu-gcc \
  -march=rv64gc -mabi=lp64d -Os -s -Wl,--build-id=none \
  linux/apps/hello.c -o build/app-001a/hello
```

The C source is [linux/apps/hello.c](../linux/apps/hello.c). The build uses the SDK's Linux startup objects and default linker configuration. A static variant was unnecessary because the deployed shared libraries were verified, and dynamic linking kept the transfer small.

## ELF and rootfs verification

`file` and `readelf -h -l -A -d -V -W` show a stripped little-endian RV64 Linux PIE (`ET_DYN`), entry offset `0x5c8`, RVC, double-float ABI, and RX and RW load segments. Its only direct `DT_NEEDED` is `libc.so.6`. The interpreter is `/lib/ld-linux-riscv64-lp64d.so.1`. The GNU ABI note indicates Linux 7.0.0, older than the observed kernel 7.1.10.

The verified deployment ZIP's revised `rootfs.cpio.gz` (SHA-256 `a85956dbb0cdfb06236a14afd35ce2839f62ae400b0b0ebe39fba989f0295e31`) contains the exact interpreter and `/lib/libc.so.6` as RV64, double-float ELF files. The deployed libc defines `GLIBC_2.27` and `GLIBC_2.34` required by this executable. Although the command uses `-march=rv64gc` for the application, the linked ELF declares the same wider ISA as the deployed library ELFs, including Zicntr, Zihpm, Zcb, Zbc and Zkn constituent extensions. These are declared attributes. Host checks do not establish physical execution of each extension or of this application.

| Artifact | Value |
| --- | --- |
| Executable | `build/app-001a/hello` |
| Size | 6,248 bytes |
| SHA-256 | `3402c368d445968cf9ada3b752410aea277f244af6ddf41c2b1f79e998cc044b` |
| Base64 | `build/app-001a/hello.b64`, 8,332 characters plus one newline |
| Paste commands | `build/app-001a/uart-chunks.txt`, 22 replayable numbered chunks, at most 384 Base64 characters per command |

## Proposed work-computer UART procedure

Transfer `uart-chunks.txt` to the authorized work computer through the approved channel. Use the existing isolated serial session and retain the terminal log. The steps below are for the **next authorized target session**. They do not require Ethernet or a change to the SD image.

1. At the target shell, verify `uname -m` reports `riscv64`, verify both runtime files, and test utilities before pasting payload bytes.

   ```sh
   uname -m
   ls -l /lib/ld-linux-riscv64-lp64d.so.1 /lib/libc.so.6
   for tool in base64 sha256sum mktemp cat wc chmod; do command -v "$tool" || break; done
   printf '%s' 'YWJj' | base64 -d | sha256sum
   ```

   Proceed only if all six tools were located and the probe yields `ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad`, the SHA-256 of `abc`. If a tool is absent, stop and record the available applets before choosing an alternative.

2. Create a fresh scratch directory in the volatile rootfs with `d=$(mktemp -d /tmp/app-001.XXXXXX)`. Check that it succeeded and that the directory is on an executable filesystem. Verify the checksum applet's check mode before transferring.

   ```sh
   printf '%s' abc > "$d/check"
   printf '%s  %s\n' 'ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad' "$d/check" | sha256sum -c -
   ```

   After it reports `OK`, paste **one command at a time** from `uart-chunks.txt`. Wait for the prompt and check for an error after each line. A failed chunk can be replayed because each command overwrites its own numbered file.

3. Reassemble and verify before any execution:

   ```sh
   set -- "$d"/[0-9][0-9][0-9][0-9]
   if [ "$#" -eq 22 ] &&
      cat "$@" > "$d/hello.b64" &&
      [ "$(wc -c < "$d/hello.b64")" -eq 8332 ] &&
      base64 -d < "$d/hello.b64" > "$d/hello" &&
      [ "$(wc -c < "$d/hello")" -eq 6248 ] &&
      printf '%s  %s\n' '3402c368d445968cf9ada3b752410aea277f244af6ddf41c2b1f79e998cc044b' "$d/hello" | sha256sum -c -
   then
       printf '%s\n' 'APP-001A transfer verified'
   else
       printf '%s\n' 'Transfer failed. Do not execute. Replay suspect chunks.'
   fi
   ```

   The positive result depends on the checksum check. Do not execute after a mismatch. The host replayed the generated commands in an isolated directory and decoded the resulting Base64 to the exact original bytes.

4. Only in the approved execution session after verification, run `chmod 700 "$d/hello" && "$d/hello"; printf 'exit=%s\n' "$?"`. Expected output is `Hello from CVA6 Linux!` with exit status `0`. Capture the actual output and status in engineering evidence. No FPGA application execution occurred in APP-001A.

## Manual QA and synchronization

Updated manual §§6.2 and 9.7.3 and Appendix D.3. The XeLaTeX/Biber review build produced `manual/build/app-001a-review/main.pdf` with 71 A4 pages. The final log had no undefined references or citations, missing glyphs or overfull boxes. The affected PDF pages (physical pages 32, 45 and 70) were rendered and visually inspected. These edits are local and uncommitted. Lesson completion was left to the Lessons conversation.
