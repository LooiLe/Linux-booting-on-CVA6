# Migration verification

## 11 December 2026 — Windows personal computer

The starting checkout was `main` at `0d57572022800f2c83488c44d25d7b0520c351fb`. The existing local changes to `docs/boot-001a-git-transfer.md`, `docs/chat-handoff.md` and `docs/progress.md` and the two untracked deployment directories were preserved. The migration remains local and awaits approval.

## Source coverage

- The source was the complete [Linux Booting tab](https://docs.google.com/document/d/1y7LvaQA4BS5AKQLrLw89NFCVX6iHubbwGxih574OSLc/edit?tab=t.7ly03tz81kdi) retrieved via Google Docs. The migration preserves 14 chapters, five appendices, 176 numbered heading destinations and the 51 IEEE citations in their original order. Section 14.1 contains the complete bibliography.
- The original inline architecture figure was preserved as a PNG and given a numbered caption. All three native tables were in the preliminary planning material. They are in the separate `planning-notes.tex` document. The main manual retains its source list-based matrices, memory-map text, command examples and boot-sequence text. Twelve command blocks are maintained as verbatim listing files.
- PDF-extracted text matched 1,125 source paragraphs and table cells after normalization for case, punctuation and layout. The eight remaining passages were reviewed as intentional status edits. The regenerated table of contents and page numbering follow the LaTeX layout. Source hard breaks were reflowed where appropriate.

## Evidence reconciliation

The committed baseline at the starting revision documents offline checks. The [11 December live checkpoint](https://docs.google.com/document/d/1CjZ7DD1mNPoJZTq-MaRuKRwnAv2qnLeZMOq4MrcPh7Y/edit) records newer operator-supplied UART screenshots showing a functional Linux root shell and runtime SSH host-key generation. The operator confirmed the original deployment-package bitstream selection. Appendix D retains this attribution and the open validation items.

- Sections 9.3–9.5 now distinguish the observed root shell from the still-open OpenSBI entry, U-Boot and full early UART checks.
- Section 9.7.2 records the observed first boot and SSH host-key generation. Section 9.10 reconciles the kernel and userspace milestones against the observed run and keeps the separate criteria for hardware provenance, early handoffs, repeatability and ML-DSA integration.
- Appendix C distinguishes operator-confirmed programming from independent verification of the FPGA configuration. Appendix E updates demonstration readiness and points to the available evidence. The detailed Appendix D source wording was retained.

## Local build and review

The toolchain uses Ubuntu 24.04 WSL2, XeTeX 0.999995 (TeX Live 2023), latexmk 4.83, Biber 2.19 and Poppler. Windows VS Code has LaTeX Workshop 10.20.1 and a dedicated workspace configuration. The WSL command used by the recipe was tested from the manual directory. The VS Code preview UI was not exercised.

The main document builds to `build/main.pdf` and the separate planning document to `build/planning-notes.pdf`. Generated artifacts are ignored. The proposed source-of-truth and handoff changes are in [workflow-proposal.md](workflow-proposal.md).

The final clean build produced a 67-page A4 manual and a two-page planning PDF. The converged main log contains no compilation errors, undefined references, missing glyphs or overfull boxes. All 69 rendered pages were visually reviewed. The final rasters matched the reviewed pages pixel for pixel after the page-anchor fix. PDF inspection resolved all 360 internal link annotations and verified that all 51 source bibliography URLs were embedded as link targets. External site availability was not tested. The planning PDF has an empty-bibliography warning during the first clean Biber pass.

## 11 December 2026 — Owner approval

The project owner approved the migration. The workflow changes were applied locally in `AGENTS.md`, `README.md`, `docs/project-context.md` and `docs/chat-handoff.md`. Living Project Progress synchronization is tracked separately.
