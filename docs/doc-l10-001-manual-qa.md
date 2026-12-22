# DOC-L10-001 — Linux IPC manual reconciliation

**21 December 2026 (Singapore), personal computer.** Documentation review on local `main` at `0ea35f22bcd7fde32305a657aefc8011807f5377`, a descendant of the supplied source revision `1fbbf34829fffdae823a8601f8aa81019d4e2bae`. The DEMO-001 application directory matched the supplied revision. The later DEMO-002 manual material, the existing APP and BOOT documentation edits, and the two untracked deployment directories were preserved.

## Source and evidence

- Locally inspected `linux/apps/demo001/main.c:26–36,265–281,319–368` for the synchronous client exchange, pipe ownership, `SIGPIPE` handling and child reaping. The forked child calls the service directly. Both processes close their unused inherited ends.
- Locally inspected `linux/apps/demo001/ipc.h:9–21` and `linux/apps/demo001/ipc.c:19–82` for the fixed frame, nonblocking transfers, per-transfer deadline and EOF or error returns. Inspected `linux/apps/demo001/service.c:300–357` for the idle wait, request dispatch and cooperative worker shutdown.
- Added the missing operator guidance in Section 12.5. Sections 9.7.3, 9.10 and 12.6 already cover invocation, acceptance and capture. Chapter 13 and Appendix D retain the observed scheduler and timeout limits. The DEMO-001C/P.2 measurements and conclusions are unchanged. The design record describes proposals as well as implementation history. The new manual text follows the inspected C source. [Design](demo-001-design.md) · [Operating instructions](../linux/apps/demo001/README.md) · [DEMO-001C](demo-001c-validation.md) · [DEMO-001P.2](demo-001p2-validation.md)

## Build and visual QA

Built from `manual/` in Ubuntu 24.04 WSL with `latexmk -xelatex -outdir=build/doc-l10-001 main.tex`. XeLaTeX and Biber produced `manual/build/doc-l10-001/main.pdf`, a 77-page A4 PDF with SHA-256 `7e157c0fb53f7f746efb737117b8fd95dbd7c410c074c95cd9fd17cf8478d832`. The final TeX log has 12 underfull box notices and zero overfull boxes, missing glyphs or unresolved references or citations. Biber processed 51 entries without warnings or errors. The output retains 14 chapters, five appendices and the order of IEEE references 1–51.

Rendered the final PDF with Poppler and visually inspected pages 4–5 and 57–77, counted from the cover. Checked the updated contents entries, Chapter 12 text and table breaks, and downstream pagination. Section 12.5 spans PDF pages 58–59 and the troubleshooting matrix fits on page 60.

The documentation changes are local and uncommitted. Living Project Progress was left to the Lessons conversation. No target experiment, SDK rebuild or restricted log transfer was performed.
