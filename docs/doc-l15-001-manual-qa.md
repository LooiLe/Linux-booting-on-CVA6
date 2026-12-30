# DOC-L15-001 manual QA

- Reviewed against `5fc8ae2f375460011d0b941d3269a475a353b3b6`. Section 13.5 adds provisional requirements for the FPGA configuration boundary, update and debug policy, bounded image parsing, authenticated metadata, fail-closed verification and recovery, and software-first acceptance. Sections 9.4–9.5 and 13.6 already cover the baseline and release context. Reference [52] and the physical evidence were preserved.
- From `manual/`, ran `latexmk -xelatex -outdir=build/doc-l15-001 main.tex` in WSL Ubuntu 24.04. XeLaTeX and Biber completed successfully. No unresolved references or citations, missing glyphs, overfull boxes or Biber warnings. The 71 underfull box notices match the preceding build.
- PDF `manual/build/doc-l15-001/main.pdf` has 80 A4 pages, 460,054 bytes, and SHA-256 `fa9be454fa9a3a77578c8c74cccd466d7e6665c92999f8156840cc42b38d5608`. All 14 chapters, five appendices and IEEE references [1]–[52] were retained.
- Visually inspected PDF pages 65–70. A text comparison against DOC-L14-001 identified page 66 as the only changed page. Section breaks and bibliography ordering were preserved.
- Local candidate pending approval. Publication scope is this record and `manual/chapters/13-limitations-design-decisions-and-future-work.tex`. Generated output remains local.
