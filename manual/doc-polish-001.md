# DOC-POLISH-001 — Manual editorial and design review

11 December 2026 · PERSONAL COMPUTER · Local review draft

## Baseline and scope

The starting branch was `main` at `103cc1d7739a6b8042bbef22f2d29f160126ce1f`, which matched GitHub throughout the original polishing pass. Before authorized publication, GitHub advanced to `512ae849063a3993ed5c090de061a7c11ba53ec5` with the committed BOOT-001 evidence. This evidence refresh uses that revision while the personal checkout remains at `103cc1d`. The index was empty. `docs/boot-001a-git-transfer.md`, `docs/chat-handoff.md`, and `docs/progress.md` already had local edits. `BOOT-001-deployment-partial-e5fb1d5/` and `BOOT-001-deployment/` were already untracked. Those paths were preserved. All polishing changes are local under `manual/`.

The audit covered all 14 chapters and five appendices. It prioritized converting list-based references into tables, moving commands next to their execution context, reducing whole-paragraph bolding, splitting the dense evidence narrative, and removing pagination and navigation defects. The sources for configuration and observations were the committed SDK and hardware audits, the approved boot procedure, and Living Project Progress. [SDK build evidence](../docs/sdk-build-report.md) · [Hardware evidence](../docs/hardware-audit.md) · [Boot validation](../docs/boot-validation.md) · [Live checkpoint](https://docs.google.com/document/d/1CjZ7DD1mNPoJZTq-MaRuKRwnAv2qnLeZMOq4MrcPh7Y/edit)

## Substantive changes

| Scope | Changes |
| --- | --- |
| Front matter and shared formatting | Reworked the title page with verified QUASAR, TUMCREATE, Genesys II and BOOT-001 metadata, plus a local review date and revision. Author and supervisor names were unavailable. Added a clickable illustration index and tightened contents spacing. Centralized page styles, captions, figure styles, code labels, expected output and breakable cautions. The A4 format, Liberation Sans and requested type sizes were retained. |
| Chapters 1–3 | Separated the approved target, historical QUASAR map, prerequisite hardware, and observed boot evidence. Added architecture and privilege diagrams, turned the historical map into a table and corrected citations that pointed to unrelated references. Retained the historical raster architecture figure with its own caption. |
| Chapters 4–8 | Connected the boot narrative to Appendix A, visualized FIT and SD structure, clarified the ZSBL distinction and host roles, and converted the tool list to a selection matrix. |
| Chapter 9 | Added the host/site prerequisites table, build and application diagrams, explicit command environments, an expected artifact display, ordered media/board procedures, cautions and a milestone table. Existing command files are byte-for-byte unchanged. |
| Chapters 10–14 | Added the device-tree/driver diagram, labelled the archive and debugger listings, built UART triage and troubleshooting references, and consolidated observed versus open status and reference notes. |
| Appendices A–E | Added two phase-specific boot diagrams, a command index, physical address and software-pin tables, an artifact-size table, and a staged evidence narrative and demonstration checklist. |

### Editable diagrams

| Location | Source |
| --- | --- |
| Chapter 2 · Recovered SHA3 v3 architecture | [`architecture.tex`](figures/architecture.tex) |
| Chapter 3 · Privilege levels and calls | [`privilege.tex`](figures/privilege.tex) |
| Chapter 5 · FIT component structure | [`fit.tex`](figures/fit.tex) |
| Chapter 8 · GPT / SD layout | [`sd-layout.tex`](figures/sd-layout.tex) |
| Chapter 9 · SDK and derivative deployment | [`build-deploy.tex`](figures/build-deploy.tex) |
| Chapter 9 · Proposed Linux application workflow | [`application.tex`](figures/application.tex) |
| Chapter 10 · Device tree and driver matching | [`device-tree.tex`](figures/device-tree.tex) |
| Chapter 12 · UART fault isolation | [`triage.tex`](figures/triage.tex) |
| Appendix A · Reference chain and observed stages | [`boot-chain.tex`](figures/boot-chain.tex) |
| Appendix A · Physical address reuse | [`boot-memory.tex`](figures/boot-memory.tex) |

Diagram layouts take inspiration from block and privilege diagrams in AMD’s and Arm’s technical manuals. All technical facts come from the CVA6 project evidence or existing references. [AMD UG585](https://docs.amd.com/r/en-US/ug585-zynq-7000-SoC-TRM/Basic-Boot-Sequence) · [Arm AArch64 Exception Model](https://documentation-service.arm.com/static/63a065c41d698c4dc521cb1c#page=9)

## Technical discrepancies and open evidence

- The baseline manual still said no target boot had been attempted in Section 9.6.3. The preserved first-boot UART transcript now records ROM SPI/SD loading, OpenSBI, U-Boot FIT verification, Linux initialization, `/init` and an interactive root shell. The incoming ROM registers remain static disassembly findings. Repeatability and initial configuration history remain open.
- Source provenance is incomplete even though Vivado implementation records matched the SHA3 v3 artifact and the operator confirmed selecting the original deployment-package bitstream. Retain independent FPGA configuration identity and the live handoff as separate validation items.
- The partition ranges, unique GUIDs and FIT component hashes match, but the booted card's GPT backup LBA and primary-header CRC differ from the verified source image. Writer completion does not establish a verified byte readback. The discrepancy and unknown writer settings are recorded in Appendix D.
- Basic shell commands executed. The target reported `cc: not found`. Execution of a separately built Linux-target test application, broader userspace validation, accelerator functionality and release acceptance remain open.
- GitHub now contains the committed first-boot evidence. The local engineering edits were preserved. The manual distinguishes direct UART observations, operator-confirmed configuration and static findings.

## Build and quality assurance

From `manual/`, the clean command was `wsl.exe -d Ubuntu-24.04 -- latexmk -gg -xelatex main.tex planning-notes.tex`. The existing XeLaTeX, latexmk and Biber setup was reused. No dependencies were installed.

Artifacts, relative to `manual/`:

- Baseline PDF: `build/doc-polish-001/baseline/main.pdf`.
- Review PDF: `build/main.pdf`. The previous reviewed draft is retained locally as `build/doc-polish-001/pre-evidence.pdf`.
- Planning PDF: `build/planning-notes.pdf`.
- Before/after PDF: `build/doc-polish-001/before-after.pdf`, covering the cover, SDK build procedure, troubleshooting reference and Appendix A.

Tracked sources modified: `README.md`, `main.tex`, `preamble.tex`, `planning-notes.tex`, all fourteen files under `chapters/`, and all five files under `appendices/`. New sources are this report and the ten TikZ files listed above. The bibliography database, original PNG and command listing files were preserved.

The original polishing pass produced 69 A4 manual pages (67 at baseline) and two planning pages. All 71 rendered delivery pages were inspected. In the last pagination pass, 68 page rasters matched the prior inspected version exactly. The three changed pages were checked at page resolution. Underfull spacing notices remain in some paragraphs and planning table cells. The final logs contain no errors, undefined references or citations, missing glyphs, duplicate PDF destinations, or overfull boxes.

All 176 original numbered labels, the 51 bibliography keys and URL targets, and all 42 printed lines of the 12 verbatim listings were verified against the baseline. The polished manual has 177 bookmarks with valid pages and 416 internal link annotations with valid destinations. All baseline external PDF URI targets are present. External site availability was outside the link check. No baseline hexadecimal address, hash or comma-grouped evidence size was lost in the source comparison.

Status before this evidence refresh: the index was empty and HEAD was unchanged. The modified and new manual sources are available locally for review. No commit, push, hardware operation, or live checkpoint edit was performed.

## 11 December 2026 — BOOT-001 evidence refresh for approval

After GitHub advanced to `512ae849063a3993ed5c090de061a7c11ba53ec5`, Chapters 2, 9, 13 and 14 and Appendices A and D were reconciled against the [committed first-boot record](https://github.com/LooiLe/Linux-booting-on-CVA6/blob/512ae849063a3993ed5c090de061a7c11ba53ec5/docs/boot-validation.md#2026-12-11--boot-001b2-first-linux-to-shell). The reference boot diagram now marks UART-observed stages. Appendix D adds transcript line ranges, operator-confirmed setup, GPT header differences and remaining validation. Historical screenshots are retained with their attribution.

Rebuilt both PDFs with a clean XeLaTeX/latexmk run and reran the manual after the final pagination adjustment. The review PDF is 70 A4 pages and the planning PDF remains two pages. All 25 pages with changed rasters in the first evidence build were reviewed, followed by the affected pages in the final reflow. The converged logs report no compilation errors, undefined references or citations, missing glyphs, duplicate destinations or overfull boxes. Underfull spacing notices remain. The checks preserved all 176 original numbered labels, 51 reference mappings and 42 listing lines. All 417 internal link annotations and 177 bookmarks have valid destinations.

The refreshed PDF is `build/main.pdf`. Generated PDFs and raw UART evidence remain outside Git. The index is empty. This evidence refresh awaits approval before any commit or push.
