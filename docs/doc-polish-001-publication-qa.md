# DOC-POLISH-001 — Publication candidate QA

## Scope and evidence

- Main integration base: `cd9966e5b0d2aae444fc8c5651a4fa68631a60ce`.
- Independently source-reviewed commit: `db1207486fda4d5a433acbff78812dc4c16b251f` on `review/doc-polish-001`.
- §9.10 explains that `echo $?` reports only the immediately preceding `printf` status. The earlier outputs are assessed separately.
- Appendix C distinguishes the Vivado project and synthesis target `xc7k325tffg900-2` from the file-header identifier `7k325tffg900`. See [the recovered implementation audit](hardware-audit.md).
- §9.8 clarifies the independent backup and image comparison. The original BOOT-001 write still lacks an independent source-image prefix comparison. See [boot validation](boot-validation.md) and [the later-card backup record](demo-002c-deployment.md).
- Chapter 12 has no trailing blank line. The 14 chapters, five appendices, 51 IEEE references, 13 rebuild cases and both boot routes remain.

## Build and visual QA

Ubuntu 24.04 WSL, TeX Live 2023/Debian XeTeX, latexmk 4.83 and Biber 2.19. From the isolated `manual/` directory, `latexmk -gg -xelatex main.tex planning-notes.tex` exited 0. The TeX/Biber recorder and source inventory were checked against the staged LaTeX inputs. Final logs contained zero unresolved references or citations, missing glyphs or overfull boxes. The 71 main and 67 planning underfull spacing notices match the reviewed build counts. The main PDF has 452 internal links with no missing named destinations.

| Output | Pages | Bytes | SHA-256 |
| --- | ---: | ---: | --- |
| `manual/main.pdf` | 79 A4 | 445,636 | `55e7167585a43a0d84e53a684b11a853b2417aa1c7d5e32573ec8666ca27ad29` |
| `manual/build/planning-notes.pdf` (local QA) | 2 A4 | 38,544 | `29fcfd2b93c74099dfe9ccdccabff652a5294a097e542a80f3e5553013946bd2` |

At 100 dpi, physical pages 48, 50, 51 and 74 alone differed from the reviewed main PDF. All four were inspected individually. Table 9.2 continues on page 51 at a row boundary with the header repeated. The remaining pages are pixel-identical and the chapter/appendix start pages are unchanged.

## Publication scope and limits

The proposed publication consists of the 16 reviewed manual paths with the corrections above, the final `manual/main.pdf` and this QA record. The planning PDF, build logs and seven review-branch attachments are retained separately. No hardware or boot-media operations were performed. Immutable FPGA provenance, exact deployment derivative regeneration, original-image readback and formal cold-boot repeatability remain open. The DTB and rootfs exercises are untested on hardware.

Publication awaits explicit owner approval.
