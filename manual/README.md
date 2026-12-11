# QUASAR CVA6 technical manual

This directory contains the approved technical manual and its chapter structure. Engineering evidence remains in [docs/](../docs/). The [original Linux Booting tab](https://docs.google.com/document/d/1y7LvaQA4BS5AKQLrLw89NFCVX6iHubbwGxih574OSLc/edit?tab=t.7ly03tz81kdi) is retained as the migration baseline.

## Build on the personal computer

The supported setup is Ubuntu 24.04 on WSL2 with Ubuntu's TeX Live packages, XeLaTeX, latexmk, Biber, Liberation Sans, DejaVu Sans Mono and Poppler. Use an approved Ubuntu installation. The package set is:

```sh
sudo apt-get update
sudo apt-get install --no-install-recommends latexmk texlive-xetex texlive-latex-extra \
  texlive-bibtex-extra texlive-fonts-recommended biber fonts-liberation fonts-dejavu-core poppler-utils
```

From the repository root in Windows PowerShell:

```powershell
Set-Location manual
wsl.exe -d Ubuntu-24.04 -- latexmk -xelatex main.tex
```

From a Linux shell, change to the repository's `manual/` directory and run `latexmk -xelatex main.tex`. The build reads `.latexmkrc`, runs Biber as required and writes `build/main.pdf` and SyncTeX data. Run `latexmk -C main.tex` from the same directory to remove generated files for the main document. Build the preliminary outline and four-week plan separately with `latexmk -xelatex planning-notes.tex`.

## Edit and preview in VS Code

Open `manual.code-workspace` as a **local Windows workspace** with LaTeX Workshop enabled. Open `main.tex` and run **LaTeX Workshop: Build LaTeX project**, then **LaTeX Workshop: View LaTeX PDF file**. The workspace recipe invokes the Ubuntu WSL distribution and uses the tab viewer. The recipe name and WSL distribution are explicit in the workspace file. For another installed distribution, adjust the `-d` argument in your local copy. Existing repository and user settings are independent of this manual workspace.

## Maintain the content

- Edit the numbered source in `chapters/` or the lettered source in `appendices/`. Use standard chapter, section and subsection commands so the numbers and table of contents update together. Keep existing labels stable when changing title text.
- Store figure originals in `figures/` and use numbered captions and labels. Edit external command blocks in `listings/`. These UTF-8 files contain literal source material for display.
- Citations use stable keys such as `\cite{ref44}`. The ordered `\nocite` declaration in `main.tex` preserves original IEEE numbers 1–51. Append new entries and keys at the end of that declaration. The bibliography prints in Section 14.1.
- Trace evidence back to its source and classify the observation. Update Appendix D when relevant evidence becomes available. Link detailed records in `docs/` and retain inputs and raw logs in their approved locations.
- Perform a clean build for review. Check `build/main.log` and Biber output for missing glyphs, undefined citations, undefined references and overfull boxes. Use `pdfinfo build/main.pdf` to verify A4 output. Render with `pdftoppm -r 100 -png build/main.pdf build/page` and inspect headings, tables, diagrams, listings, long identifiers and page breaks. In a PDF viewer, exercise the table of contents, bibliography links and representative internal links.

See [the proposed workflow changes](workflow-proposal.md) for the approved handover plan.

See [migration verification](migration-review.md) for the dated source comparison and build results.
