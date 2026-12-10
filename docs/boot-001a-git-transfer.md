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

## 2026-12-10 — BOOT-001A.2 work-computer verification

On Windows 10 Pro 22H2 x64 (19045.6466) in PowerShell 7.6.9, the clean checkout at `C:\Users\admin\Desktop\Linux-booting-on-CVA6` started at `6b7455831b469fc9cfc857f343d2d9934d3a940b`. Authenticated `git ls-remote --exit-code origin refs/heads/main` reported `40f04fe1573745d1a76b3587393e9cce9100ce7f`. `git pull --ff-only origin main` advanced to it. `HEAD`, `origin/main` and the last commit touching the ZIP then agreed. The commit supplied one ZIP and 14 Markdown changes through ordinary Git.

The ZIP was 64,250,822 bytes and PowerShell `Get-FileHash -Algorithm SHA256` returned `1bd20ec48e2481c1a3bfe7f01745de9bce32707b47da969bf19ae048879a1edd`. .NET `ZipFile.ExtractToDirectory` extracted it into a fresh staging directory. The extracted package is `build/boot-001a2-40f04fe/BOOT-001-deployment/`, under the repository's ignored `build/` directory. All 41 file paths and sizes matched the ZIP inventory. `Get-FileHash` passed all 40 unique paths in `SHA256SUMS.txt`. The extracted checksum manifest also matched the corresponding ZIP member. The complete inventory and source mapping are in the extracted `build-manifest.txt` and `SHA256SUMS.txt`.

`images/sdcard.img` is the revised 36,175,872-byte image with SHA-256 `44c5a933ccba3224695d29a1ea75c9ad26341c1cd4b13e13f9657d9052c51ea8`. `hardware/ariane_xilinx.bit` has SHA-256 `cc6cb2ea8ee118ab946f59c622069d040102f046dff4c6ff553643e9aa042863`. All nine standalone SDK files, four debug artifacts, nine configs, the historical command guide and package documentation were present. Runtime SSH host-key generation remains untested.

The host has Git 2.55.0.windows.3, PowerShell `Get-FileHash`, .NET ZIP support, and PuTTY 0.85 with serial logging. `pnputil` reports an FTDI USB serial device on `COM3` with port driver 2.12.36.20. The physical mapping to the Genesys II remains unconfirmed. An Intel SD-host driver package is staged, and the connected-device inventory did not identify the card reader or a removable disk. No suitable native raw-image writer was located in the scoped inventory. The owner confirmed the Genesys II, power supply, UART and JTAG cables, host reader and workspace are available and the board is powered. The spare erasable microSD card is pending supervisor confirmation. Board configuration and Ethernet isolation remain unconfirmed. No serial session, debugger connection, board operation or SD write was performed.

## 2026-12-10 — BOOT-001B.1 documentation synchronization approval

Before committing, the work-computer `main`, cached `origin/main` and independently checked live `refs/heads/main` matched deployment commit `40f04fe1573745d1a76b3587393e9cce9100ce7f`. The project owner approved a documentation-only follow-up to the private repository's `main` under the confirmed workplace transfer permission. The seven Markdown records cover receipt and verification, hardware provenance, reset and the approved compatibility boot baseline. The local approval inventory and refreshed file fingerprints are in `build/boot-001b1-review/git-documentation-proposal.md`.

The local `build/boot-001b1-review/hardware-evidence-proposal.md` is a separate inventory of original workplace evidence and derived ROM artifacts, subject to explicit workplace and operator approval. If permission for those originals is unavailable, use the Markdown summaries after review. The private remote is a proposed destination for the approved documentation. Workplace approval must cover both Git hosting and transfer to the personal computer before using either for raw evidence.

On the personal computer, inspect and preserve the two local deployment-push notes before incorporating the documentation commit. Fetch and compare the remote versions with both local edits, especially the transfer and progress records if those overlap. Keep a local patch or local branch as a backup and reconcile the push history with the later retrieval and preflight results. Use a fast-forward only when the current branch and worktree are suitable. If local commits diverge, preserve both histories and reconcile on a dedicated local branch.
