# DOC-L11-001 — POSIX threads and synchronization

**22 December 2026 (Singapore), personal computer.** The manual editing base was `b5dfdf27e7feffb12305773d3e7543ad2581bf3e`, a descendant of the supplied `0ea35f22bcd7fde32305a657aefc8011807f5377`. The DEMO-001 application directory matched the supplied revision. The previous pull's Lesson 10 stash and the earlier dashboard stash were preserved alongside the APP and BOOT documentation edits and the extracted deployment directories.

## Documentation scope

- **DOC-L10-001.** Retained the pending §12.5 guidance on two nonblocking pipes, endpoint ownership, 132-byte frames, transport budgets and errors, and shutdown verification. The earlier review PDF remains recorded in the Lesson 10 QA. This batch uses the newer manual base. [Lesson 10 QA](doc-l10-001-manual-qa.md)
- **DOC-L11-001.** §9.7.3 links the existing run procedure to §12.5, which covers process and thread roles, the eight-slot job table, condition-variable predicates, atomic cancellation and progress, the shared monotonic window and cooperative shutdown. §12.7 describes how to investigate a stalled worker, job-state error, unresponsive service or failed reap.
- **Locally inspected source.** `linux/apps/demo001/service.h:3` defines the slot count. `service.c:65–172` covers the sampling rendezvous, per-batch checks and out-of-lock computation. Lines 174–300 cover allocation, notification and dispatch. Lines 302–357 cover service startup, dispatch under the mutex, pipe writes after unlock and worker joining after unlock. `main.c:265–281,319–369` covers fork, endpoint closure and child reaping. `ipc.c:19–82` covers bounded nonblocking frame transfers.
- **Physical evidence.** DEMO-001C and DEMO-001P.2 show concurrent worker progress on one CPU and successful child reaping. Thread joining follows from the inspected shutdown path and the clean result. The physical record contains no separate join trace. §12.6, Appendix D and the portable scheduler descriptions match the editing base. [DEMO-001C](demo-001c-validation.md) · [DEMO-001P.2](demo-001p2-validation.md)

## Combined manual build and visual QA

Ran `latexmk -xelatex -outdir=build/doc-l11-001 main.tex` from `manual/` in Ubuntu 24.04 WSL. XeLaTeX and Biber 2.19 completed successfully. The final PDF at `manual/build/doc-l11-001/main.pdf` is 78 A4 pages and 442,066 bytes. SHA-256 is `df2887a239a0227c518e2a048483b0979d5019d0a002303b7765df61db315463`. The final logs show 12 underfull notices and zero missing glyphs, overfull boxes, unresolved references or citations, or Biber warnings. Verified 14 chapters, five appendices and IEEE references 1–51 in order.

Compared extracted pages against the accepted 77-page DEMO-002E-R3 PDF. Visually checked final PDF pages 4–6, 45 and 58–78, counted from the cover. A page break keeps §12.7, the troubleshooting matrix and both DEMO-001 checks together on PDF page 61. The subsequent pages shifted by one and their text matches the prior PDF apart from page numbers. The rendered pages showed no clipping or overlap.

The manual changes and both lesson QA records are local and uncommitted. The engineering and learning checkpoints were left to their respective conversations.

## Synchronization review

Verified both earlier PDF hashes and their build diagnostics against the lesson QA records. Reviewed the LaTeX changes against `b5dfdf2`, then fast-forwarded to `5b0c2ec1bd595af6d02f364ce73857ac1941a5dd` and reapplied the lessons. The newer §12.7 live-dashboard checksum guidance and Appendix D retest evidence are present in the combined candidate. Both pre-existing stashes were preserved.

Rebuilt with `latexmk -xelatex -outdir=build/doc-l11-001-sync main.tex` from `manual/`. The synchronized candidate PDF at `manual/build/doc-l11-001-sync/main.pdf` is 78 A4 pages and 443,532 bytes. SHA-256 is `d92144b145b0b461105977d3e5ecb0647850e2d90b1e8f79f12e622ac9c2f512`. The final logs show 12 underfull notices and zero overfull boxes, missing glyphs, unresolved references or citations, or Biber warnings. Verified 14 chapters, five appendices and IEEE references 1–51. Compared extracted text with the reviewed combined PDF and visually inspected the two pages with changed text, pages 61 and 77 counted from the cover. Both were legible and free of clipping or overlap.
