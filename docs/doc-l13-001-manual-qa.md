# DOC-L13-001 — Secure boot fundamentals

**28 December 2026 (Singapore), personal computer.** Read Living Project Progress and the repository boot and hardware evidence. Local and live GitHub `main` matched the requested `b0b3a614774e17f15a0422342b9b85957d8e388a`. DOC-POLISH-001 was published in `4959be7`. DOC-L10-001 and DOC-L11-001 were already synchronized in `cd6b2d2`. DOC-L12-001 remains a separate uncommitted task and is included in the local QA build.

## Evidence and scope

- §9.5.4 retains the observed U-Boot load and handoff. The UART record reports `OK` for the kernel, DTB and initramfs hashes, which match the verified deployment digests. The added text scopes this to component integrity. [Boot record](boot-validation.md#2026-12-11--boot-001b2-first-linux-to-shell)
- §13.5 describes a proposed trust chain, the FPGA configuration boundary, firmware payload authentication, required FIT configuration signatures, anti-rollback and authenticated recovery, and acceptance criteria. Hardware trust anchor, deployment policy and signature algorithm await approval and validation. No secure boot experiment was performed. No Appendix D result was added. [Hardware audit](hardware-audit.md) · [U-Boot FIT signature verification](https://docs.u-boot.org/en/latest/usage/fit/signature.html)
- Reused IEEE entries 47 and 51 for FIT and the boot handoff. The bibliography mapping is unchanged. The supervisor-assigned paper remains scoped to Lesson 14.

## Compilation and visual QA

Ran `latexmk -xelatex -outdir=build/doc-l13-001 main.tex` from `manual/` under Ubuntu 24.04 WSL with XeLaTeX and Biber 2.19. The final PDF at `manual/build/doc-l13-001/main.pdf` is 80 A4 pages and 451,288 bytes. SHA-256 is `4e94e59b5e29456e355bf30682a977a3a7d29902dd9448496bbb09b6eb37cfac`. Verified 14 chapters, five appendices and IEEE references 1–51 in order. Final logs show 71 underfull spacing notices, matching the prior build count, and zero unresolved citations or references, missing glyphs, overfull boxes or Biber warnings.

Compared 75 dpi page rasters against the reviewed DOC-L12-001 PDF. Visually inspected final PDF pages 4–6, 44–46 and 64–67, counted from the cover. The changed page bodies were 5, 45, 65 and 66. Folding the FIT explanation into the existing acceptance paragraph avoided a sparse extra page in Chapter 9. The final affected pages showed no clipping or overlap.

The Lesson 13 edits and this QA record are local and uncommitted. The previously published PDF and Appendix D engineering evidence remain intact. The learning and engineering checkpoints were left to their respective conversations.
