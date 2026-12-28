# DOC-L14-001 manual QA

## Basis and scope

- Supplied reference `b0b3a614774e17f15a0422342b9b85957d8e388a`. Local HEAD and live `origin/main` were both `15cd78810fbd9726ca1ec0b5faf5a3b04aa5d8e5`, its direct successor. This base includes published DOC-L10 through DOC-L13 and DOC-POLISH-001.
- Reviewed the three-page [RISC-V Summit Europe extended abstract](https://cfp.riscv-europe.org/eu-summit-2026/talk/M8ABDU/). The organizer PDF matched the local copy, SHA-256 `db65f46f75c56cff8625ed7c3ba9de62f5d4ebc72b36b85393ad484ba56c3485`. Pages 1–2 support the trust anchor, revocation, verification chain, A/B fallback and QEMU implementation summary.
- Section 9.5.4 distinguishes the observed FIT component digests from future enforced configuration signatures. Section 13.5 adds the reference design and records implementation questions for the Genesys II baseline. Section 14.1 appends IEEE [52]. The existing 51 bibliography entries and their order were verified against the preceding build.
- Proposed publication scope is this record, `manual/main.tex`, `manual/references.bib`, `manual/chapters/09-step-by-step-fpga-linux-boot-instructions.tex` and `manual/chapters/13-limitations-design-decisions-and-future-work.tex`.

## Compilation and inspection

- From `manual/`, ran `latexmk -xelatex -outdir=build/doc-l14-001 main.tex` in WSL Ubuntu 24.04. XeLaTeX and Biber 2.19 completed successfully.
- Final PDF `manual/build/doc-l14-001/main.pdf`. 80 A4 pages (595.28 × 841.89 pt), 459,643 bytes. SHA-256 `4e281dffd0b1cabc9221056942273bcb57cc8f3ba8c30744ba35e0025da61787`.
- Fourteen chapters and five appendices retained. No Biber warnings, unresolved references or citations, missing glyphs or overfull boxes. TeX reported 71 underfull box notices, the same count as the preceding Lesson 13 build.
- Inspected final PDF pages 4–6, 45–52 and 64–72, using one-based PDF page numbers. Checked the contents, listings, continued table header, chapter breaks and bibliography. Tightening the FIT wording removed a sparse spill page from the initial build. The final appendix pagination matches the preceding build.
- Existing boot evidence, unrelated local work and both stashes were preserved. Candidate remains local pending review. The generated PDF and build files are excluded from the proposed scope.
