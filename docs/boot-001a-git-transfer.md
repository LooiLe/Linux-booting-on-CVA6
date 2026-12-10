# BOOT-001A.1 — Git transfer verification

Audited 2026-12-10 (Singapore). The existing archive is the partial deployment snapshot from BOOT-001A. The extracted package is `BOOT-001-deployment/` on the personal computer, with 36 files totaling 36,304,591 bytes. The sibling archive `BOOT-001-deployment.zip` is 13,441,695 bytes.

## Git destination and integrity

- GitHub authenticated metadata confirmed that `LooiLe/Linux-booting-on-CVA6` is private and the authenticated account has push access. The work-computer login needs read access to this private repository. Its credentials were not tested from the personal computer.
- Fetch and push point to `https://github.com/LooiLe/Linux-booting-on-CVA6.git`. Local `main`, cached `origin/main`, and GitHub's live `refs/heads/main` all resolved to `e5fb1d5e021daa7b853f3cbceb37be4ad1c963d4` at verification. No commits were ahead or behind. The index was empty and the working tree contained local documentation edits and the extracted package.
- All 35 entries of `SHA256SUMS.txt` matched. All 36 ZIP members, including that manifest, matched the local package bytes. The working ZIP matched the committed Git blob byte for byte. The archive SHA-256 is `0aee867bea1fcbff0345a460a31054778e85392a82cb8043419b45bc047ede83`.
- Git LFS 3.7.0 was installed. The repository has no LFS tracking patterns or files. The ZIP and original bitstream have no LFS filter. No listed file exceeds the 100 MiB GitHub limit or its 50 MiB warning threshold. The ZIP is the single Git transfer copy; Git ignore rules do not remove members from a tracked archive. [GitHub file limits](https://docs.github.com/en/repositories/working-with-files/managing-large-files/about-large-files-on-github)

## Full file inventory

Paths are relative to `BOOT-001-deployment/`. Paths starting with `../` are the separate repository-level files examined for this transfer. All sizes are in bytes. The tracked and ignore columns describe each standalone path, rather than its presence inside the ZIP.

| File | Bytes | Tracked | Ignore rule |
| --- | ---: | --- | --- |
| `AGENTS.md` | 1,630 | No | — |
| `build-manifest.txt` | 6,129 | No | — |
| `configs/buildroot/.config` | 144,651 | No | — |
| `configs/genesys2/buildroot64_defconfig` | 1,788 | No | — |
| `configs/genesys2/cv64a6_imafdc_sv39.dts` | 4,661 | No | — |
| `configs/genesys2/genimage.cfg` | 584 | No | — |
| `configs/genesys2/linux64_defconfig` | 954 | No | — |
| `configs/genesys2/uboot64_defconfig` | 945 | No | — |
| `configs/linux/.config` | 56,338 | No | — |
| `configs/opensbi/objects.mk` | 1,093 | No | — |
| `configs/u-boot/.config` | 35,914 | No | — |
| `debug/linux/System.map` | 1,069,876 | No | `.gitignore:73:System.map` |
| `debug/linux/vmlinux` | 9,711,360 | No | `.gitignore:72:vmlinux` |
| `debug/u-boot/System.map` | 101,674 | No | `.gitignore:73:System.map` |
| `debug/u-boot/u-boot` | 5,080,328 | No | — |
| `DEPLOYMENT.md` | 4,678 | No | — |
| `docs/boot-validation.md` | 2,381 | No | — |
| `docs/chat-handoff.md` | 1,895 | No | — |
| `docs/engineering-decisions.md` | 2,057 | No | — |
| `docs/hardware-audit.md` | 23,042 | No | — |
| `docs/learning-progress.md` | 3,210 | No | — |
| `docs/lesson-3-handoff.md` | 9,452 | No | — |
| `docs/progress.md` | 8,100 | No | — |
| `docs/project-context.md` | 5,674 | No | — |
| `docs/rtl-audit.md` | 13,450 | No | — |
| `docs/sdk-build-report.md` | 8,044 | No | — |
| `docs/upstream-cva6-audit.md` | 13,095 | No | — |
| `hardware/ariane_xilinx.bit` | 11,443,738 | No | — |
| `images/fw_payload.bin` | 2,586,376 | No | `.gitignore:57:*.bin` |
| `images/fw_payload.elf` | 2,189,776 | No | — |
| `images/Image.gz` | 3,268,271 | No | `.gitignore:71:Image.gz` |
| `images/u-boot.bin` | 489,205 | No | `.gitignore:57:*.bin` |
| `images/u-boot.dtb` | 7,461 | No | `.gitignore:60:*.dtb` |
| `README.md` | 1,406 | No | — |
| `scripts/commands.txt` | 2,223 | No | — |
| `SHA256SUMS.txt` | 3,132 | No | — |
| `../BOOT-001-deployment.zip` | 13,441,695 | Yes | — |
| `../hardware/ariane_xilinx.bit` | 11,443,738 | Yes | — |

## Files outside this transfer

| Withheld original | Bytes | Reason |
| --- | ---: | --- |
| `rootfs.cpio.gz` | 10,205,788 | Contains private SSH host keys. |
| `fitImage.itb` | 13,482,804 | Embeds the affected initramfs. |
| `boot.vfat` | 33,554,432 | Contains the affected FIT. |
| `sdcard.img` | 36,175,872 | Contains the affected FAT partition. |

The withheld sizes do not exceed GitHub's file-size thresholds. Use a credential-free deployable image before transferring a complete boot bundle under the current restriction. Original Vivado build records, generated Boot ROM/FDT and the effective OpenOCD configuration are still missing. No board testing or new commit or push was performed in this audit.

## Work-computer retrieval

Use an account that can read the private repository. In the intended checkout on `main`, review `git status --short --branch`, then run `git pull --ff-only origin main`. Verify the ZIP's SHA-256, extract it to a new directory and validate the internal manifest as described in the archive's `DEPLOYMENT.md`. The archive contains the Markdown snapshot from packaging. Later local documentation updates are separate.


## 2026-12-10 — BOOT-001A.3 complete archive prepared

The complete derivative archive supersedes the partial archive for the planned transfer. The historical inventory and commit above describe the earlier snapshot. The new ZIP contains all nine SDK deliverables, including the four redeployed images verified in the [SDK build report](sdk-build-report.md#2026-12-10--boot-001a3-deployment-derivative). It excludes the original credential-bearing images. The repository is still private and the authenticated account can push. GitHub `main` still pointed to `e5fb1d5e021daa7b853f3cbceb37be4ad1c963d4` when checked. Workplace transfer policy and approval of the exact proposed commit remain with the project owner.

After approval and verified push, use a work account with read access, check `git remote get-url origin` and `git status --short --branch`, and run `git pull --ff-only origin main`. Compare `Get-FileHash -Algorithm SHA256 -LiteralPath .\BOOT-001-deployment.zip` or `sha256sum BOOT-001-deployment.zip` with the approved transfer SHA-256. Extract into a new directory and check `SHA256SUMS.txt` as documented in `DEPLOYMENT.md`. Keep the archive as the single binary transfer path in Git.
