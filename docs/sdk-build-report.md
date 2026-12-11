# Genesys II RV64 reference SDK build — stopped for resumption

**Physical validation update (2026-12-11).** The verified deployment's kernel, initramfs and DTB digests all matched the values reported by U-Boot on the SHA3 v3 Genesys II run. Linux 7.1.10 reached an interactive Buildroot root shell. Startup generated new SSH host keys and reported starting `sshd`. The card GPT header differed from the offline image, and full card readback and repeatability remain open. The build history below retains the observations made at each earlier checkpoint. [First-shell evidence](boot-validation.md#2026-12-11--boot-001b2-first-linux-to-shell)

## Environment and inputs

- Ubuntu 24.04.3 LTS on WSL2 x86-64, kernel `6.6.87.2-microsoft-standard-WSL2`, with 14 logical CPUs (Intel Core Ultra 7 165U), 15 GiB RAM, approximately 14 GiB initially available, and 4 GiB swap. The ext4 filesystem had 938 GiB free at preflight. Windows C: had 538 GiB free.
- Linux working directory `/home/looile/quasar-cva6-sdk-267794d`. The Windows SDK checkout and project files were preserved. SDK `267794dfa2e217461719511297f6a57a4e7eb939` and initialized Buildroot `72d9d4fa636a371ef9eb99c92a735ce9f6d829d5` were verified. The WSL SDK worktree remained clean.
- Installed the three missing documented Ubuntu packages, `cpio`, `unzip` and `autoconf`, with apt. Other SDK README prerequisites were present. The build used a Linux-only PATH, `umask 022`, and the unchanged command `make XLEN=64 BOARD=genesys2`.

## Result and last output

User-requested graceful stop at approximately 18:06 Singapore time on 2026-12-09. SIGINT was sent to the identified SDK make process and its children. The session exited with code **130**. A subsequent process-group check showed the group empty. No source/build compatibility failure was observed before interruption. GNU make reported `Interrupt` on active targets, including Linux's `.stamp_built` dependency. The original log is [logs/sdk-build-genesys2-rv64.log](../logs/sdk-build-genesys2-rv64.log), 33,208,948 bytes.

Last significant output:

```text
AR      net/built-in.a
CC      drivers/firmware/efi/fdtparams.o
make[6]: *** [scripts/Makefile.build:289: drivers/clocksource/timer-riscv.o] Interrupt
make[1]: *** [package/pkg-generic.mk:273: /home/looile/quasar-cva6-sdk-267794d/build64_genesys2/build/linux-7.1.10/.stamp_built] Interrupt
make: *** [Makefile:11: all] Interrupt
Build exit code: 130
```

Buildroot passed host checks and built host tooling, the GCC 14.4.0 RISC-V cross-toolchain with glibc, U-Boot 2026.04 and generic OpenSBI 1.7 with the U-Boot payload. Linux 7.1.10 was compiling. Kernel completion, rootfs packaging, FIT and SD-image generation are pending.

## Retained outputs

| File in `install64_genesys2/` | Size |
| --- | ---: |
| `fw_payload.elf` | 2,189,776 bytes |
| `fw_payload.bin` | 2,586,376 bytes |
| `u-boot.bin` | 489,205 bytes |
| `u-boot.dtb` | 7,461 bytes |

`readelf -h -l -A` confirms that the retained firmware ELF is little-endian **RISC-V ELF64**, type `ET_DYN`, entry field `0x0`, with RVC and a soft-float ABI flag. The zero entry is an ELF-relative field for this position-independent image. The SDK ROM contract loads the flat image at `0x80000000`. Runtime compatibility remains unverified.

| LOAD VAddr/PAddr | File size | Memory size | Flags |
| --- | ---: | ---: | --- |
| `0x0` | `0x27fe8` | `0x27fe8` | RX |
| `0x40000` | `0x2a80` | `0x3da8` | RW |
| `0x200000` | `0x77708` | `0x77708` | RX, bundled payload |

The firmware ELF architecture attributes report RV64 IMAFDC, Zicsr, Zifencei, Zmmul, Zaamo, Zalrsc, Zca and Zcd. This differs from the SDK target toolchain's `lp64d` user-space ABI and the configured extra ISA set `zbc_zicntr_zcb_zihpm_zkn`. The firmware ELF's attributes alone do not describe the embedded U-Boot binary or the rest of the SDK image. `Image.gz`, `rootfs.cpio.gz`, `fitImage.itb` and `sdcard.img` were absent at stop. FIT and GPT inspection remain pending.

## Resume

Open Ubuntu-24.04 WSL as the normal user and run:

```bash
cd /home/looile/quasar-cva6-sdk-267794d
export PATH=/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin
unset LD_LIBRARY_PATH
umask 022
set -o pipefail
make XLEN=64 BOARD=genesys2 2>&1 | tee -a '/mnt/c/Users/looil/Desktop/Intern/TUMCREATE/work/Linux booting on CVA6/logs/sdk-build-genesys2-rv64-resume.log'
```

`buildroot/dl/`, `build64_genesys2/` and `install64_genesys2/` remain in place for incremental resume. No clean, reset, or manual deletion was performed. This is a reference software build. No board or bitstream compatibility was demonstrated and no hardware operation or push was performed.

## 2026-12-10 — resumed build succeeded

Resumed the existing ext4 build at 09:44 SGT in `/home/looile/quasar-cva6-sdk-267794d` with `make XLEN=64 BOARD=genesys2` and the environment above. Linux 7.1.10 incremental compilation finished and packaging produced the final SD image. Make exited **0**. The SDK and Buildroot pins were rechecked before the build and the SDK worktree remained clean. The [resume log](../logs/sdk-build-genesys2-rv64-resume.log) records the successful run separately from yesterday's intentional interrupt.

### Artifact sizes and SHA-256

All paths are relative to `/home/looile/quasar-cva6-sdk-267794d/install64_genesys2/`.

| File | Bytes | SHA-256 |
| --- | ---: | --- |
| `fw_payload.elf` | 2,189,776 | `14ca49c8797326688939d89b93466c5544db7f748c883ef6bed0f7b99752d9a1` |
| `fw_payload.bin` | 2,586,376 | `fa3e5ae67cfa7e2b742bd07b4a338ebd2782af674f43d57481c39944446b6e99` |
| `u-boot.bin` | 489,205 | `01e7d6c2077ab526bc0d1ce789803664c1f6f8def919fa8d213dc602c1e47a1f` |
| `u-boot.dtb` | 7,461 | `74710a712572303f1c40514732b3f36c45ce1c732ee7e8c94ab159274ed8fcbe` |
| `Image.gz` | 3,268,271 | `be67b12f4b2b95ebc011f9739f42d5ae2e8361a30f407e251eec24c1396fec99` |
| `rootfs.cpio.gz` | 10,205,788 | `75bb55c9cae31b9a6949b8365f1d6020c645ae46ee5b43dbb949e12e54d2ce24` |
| `fitImage.itb` | 13,482,804 | `70b3367789ecc7edb4071ece548b9a4d83fdaf38c93cea800e7e59d96ebf0d99` |
| `sdcard.img` | 36,175,872 | `c13d09bdcb8a5509b76c4714be1713870dbd6bba65e1925039e294dcc238795b` |
| `boot.vfat` | 33,554,432 | `afe67a02bc963d9af56cdfaf92d1330d9eef5855c83796fab969c658b6ccddd2` |

### Verification

- `readelf -h -l -A -W fw_payload.elf` confirmed the RISC-V ELF64 little-endian `ET_DYN` firmware, relative entry `0x0`, and the three load segments listed above. The bundled U-Boot bytes match `u-boot.bin` at offset `0x200000` in the flat firmware. The ELF's RVC/soft-float flag describes the firmware ELF. U-Boot's separately inspected ELF declares the same architectural extensions as the firmware in its RISC-V attributes.
- GCC `14.4.0` reported `-mabi=lp64d` and default `-march=rv64imafdc_zicntr_zicsr_zifencei_zihpm_zca_zcb_zbc_zbkb_zbkc_zbkx_zkn_zknd_zkne_zknh`. This is the SDK toolchain default. The OpenSBI and U-Boot ELF attributes describe their respective compiled binaries. The board ISA is still unverified.
- Both gzip files passed `gzip -t`. The DTB decoded as RV64/Sv39 with a 25 MHz timebase and UART at `0x10000000` set to 115200. The FIT default configuration `standard` has RISC-V Linux load and entry at `0x80200000`. The three files extracted with `dumpimage` matched the standalone kernel, DTB and ramdisk byte for byte.
- The SD image's protective MBR and primary and backup GPT header and array CRCs verified. With 512-byte sectors, partition 1 occupies LBA 34–5085 (2,586,624 bytes, GUID `aaa01589-8cd3-5f10-8785-832ffbc41d64`) and starts with the exact `fw_payload.bin` bytes. Partition 2 occupies LBA 5086–70621 (33,554,432 bytes, GUID `0fc63daf-8483-4772-8e79-3d69d8477de4`) and matches `boot.vfat`. The FIT read back from that FAT filesystem matches the standalone FIT SHA-256.

The reference software build and file inspection are complete. Board compatibility and Linux boot remain untested. No hardware operation, commit, or push was performed.

## 2026-12-10 — BOOT-001A transfer verification

The pinned checkout and Buildroot revision, all nine artifact sizes and SHA-256 values in the table above, and the recovered bitstream hash matched the recorded baseline. A filename-only CPIO inspection confirmed four private SSH host keys under `etc/ssh/` inside `rootfs.cpio.gz`. The prior FIT and GPT checks establish the same initramfs is packaged in `fitImage.itb`, `boot.vfat` and `sdcard.img`. All four affected files were excluded from the local deployment package. The original firmware and SDK build remain intact. The package's `build-manifest.txt` lists included files and the held-back baseline artifacts.


## 2026-12-10 — BOOT-001A.3 deployment derivative

The original SDK output and its recorded hashes were rechecked before and after packaging. The SDK's tracked rootfs overlay supplied four pre-generated host keypairs for ECDSA, Ed25519, ML-DSA-44/Ed25519 and RSA. The files in the original target tree matched the overlay. SDK README lines 136–138 explain that the overlay avoids key-generation delay on a volatile filesystem. The exact original key generation time is unknown. These are SDK-provided SSH server identity keys.

A separate staging area retained all 486 other CPIO records byte for byte, including ownership, permissions, links and device metadata, and removed the four private keys and their four corresponding public files. Checks of archive path names, standalone private-key markers, selected token patterns and password fields found no other credential requiring removal within the scope of those checks. OpenSSH executable format strings are not stand-alone key files. The inherited root account has an empty password field, which was recorded without changing authentication. This is a lab baseline and the scan is not a comprehensive secret audit.

The existing `etc/init.d/S50sshd:9–20` executes `ssh-keygen -A` before launching sshd. Init, its BusyBox target, the serial getty configuration, SSH tools, libc and the dynamic loader were retained. SSH stays enabled and first boot may pause for key generation during init. The actual runtime behavior and usable entropy are unverified.

Repackaged only the four affected outputs with newc/gzip, SDK FIT template and host `mkimage`, and SDK Genesys II genimage configuration with host `genimage`. No SDK compilation or configuration change was needed. The FIT entries and SHA-256 values matched their staged contents. Kernel and DTB bytes, Linux load and entry at `0x80200000`, default FIT configuration and image properties were preserved. FAT readback matched the FIT. Primary and backup GPT headers and arrays passed CRC checks, partition 1 matched the original raw firmware, and partition 2 matched the regenerated FAT. Both partition ranges stayed unchanged.

| Artifact | Original bytes | Original SHA-256 | Revised bytes | Revised SHA-256 |
| --- | ---: | --- | ---: | --- |
| `rootfs.cpio.gz` | 10,205,788 | `75bb55c9cae31b9a6949b8365f1d6020c645ae46ee5b43dbb949e12e54d2ce24` | 10,199,717 | `a85956dbb0cdfb06236a14afd35ce2839f62ae400b0b0ebe39fba989f0295e31` |
| `fitImage.itb` | 13,482,804 | `70b3367789ecc7edb4071ece548b9a4d83fdaf38c93cea800e7e59d96ebf0d99` | 13,476,736 | `a3e1f1a84e530b3c08df9e5177dc7be0a443bd9a21f3435fe136d97677de6b88` |
| `boot.vfat` | 33,554,432 | `afe67a02bc963d9af56cdfaf92d1330d9eef5855c83796fab969c658b6ccddd2` | 33,554,432 | `759b073bdcff288cd660ed2fd79b90703a492dce5eb297363f946fb888fab1a4` |
| `sdcard.img` | 36,175,872 | `c13d09bdcb8a5509b76c4714be1713870dbd6bba65e1925039e294dcc238795b` | 36,175,872 | `44c5a933ccba3224695d29a1ea75c9ad26341c1cd4b13e13f9657d9052c51ea8` |

The revised files are deployment derivatives. The original initramfs, FIT, FAT and SD artifacts remain unchanged in the SDK output directory.
