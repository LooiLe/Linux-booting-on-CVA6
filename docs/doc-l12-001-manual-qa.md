# DOC-L12-001 — Linux scheduling, context switching and timing

**23 December 2026 (Singapore), personal computer.** Reviewed Living Project Progress and engineering reference `5b0c2ec1bd595af6d02f364ce73857ac1941a5dd`. The editing base is verified live main `b0b3a614774e17f15a0422342b9b85957d8e388a`, which includes the R2 manual QA, DOC-POLISH-001 and DEMO-002F. The existing APP and BOOT edits, deployment folders, local polish directory and two stashes were preserved.

## Source and evidence

- §9.7.3 explains concurrent worker progress on one CPU. §12.6 distinguishes task state, switch counters, wall and thread CPU clocks, and scheduled intervals. Its acceptance guidance covers timestamps, loss counters, PID continuity and partial boundaries. Appendix D adds the accepted transition example beside the existing rollback summary. Appendix E distinguishes recorded playback from sampled UART progress and retains the DEMO-002F IPC procedure.
- Locally inspected `linux/apps/demo001/ipc.c:18–19` for the measurement clocks, `service.c:42–64,79–129` for procfs counters and per-worker timing, and `tools/demo-dashboard/scheduler_trace.py:117–188` for the interval and provenance checks. Loaded the approved portable bundle with the existing importer. It validated 493 CPU 0 switches, 492 intervals, 9,199,234 microseconds of complete coverage, and zero recorded loss. Transitions 18 and 19 are separated by 3,038 microseconds and share Worker B TID 735 as the incoming and then outgoing task. Transition 19 schedules Worker A TID 734. [Capture plan](demo-002-tracing-plan.md) · [Physical run](demo-002d-validation.md) · [Replay](demo-002e-validation.md)
- DOC-L10-001 and DOC-L11-001 were already synchronized in `cd6b2d29adf61b4cc19e6b00faaae2f2efa33359`. Their QA records and underlying implementation remain available. This change follows the later publication's consolidated manual structure. [Lesson 10 QA](doc-l10-001-manual-qa.md) · [Lesson 11 QA](doc-l11-001-manual-qa.md)

This was a documentation task and offline verification of published evidence. No physical run or checkpoint update was performed.

## Compilation and visual QA

Compiled the editing base in an isolated export with `latexmk -xelatex main.tex` and the candidate from `manual/` with `latexmk -xelatex -outdir=build/doc-l12-001 main.tex`, using local Ubuntu 24.04 WSL, XeLaTeX and Biber 2.19. The final candidate `manual/build/doc-l12-001/main.pdf` is 80 A4 pages, 450,169 bytes and SHA-256 `62d43b1b38f7f562444269a925969124096059439e293b58ad9218149a6f08bc`. It retains 14 chapters, five appendices and IEEE entries 1–51 in order. The final logs report zero unresolved references or citations, missing glyphs, overfull boxes or Biber warnings. Both builds reported 71 underfull notices.

Compared 75 dpi page rasters with the clean 79-page baseline, excluding the footer when matching shifted pages. Visually reviewed PDF pages 3–7, 47–52, 61–64 and 78–80, counted from the cover. A pagination adjustment kept the task-state explanation together at the top of page 63. The final rerender changed only pages 62 and 63 relative to the first reviewed candidate. The continued milestones table repeats its headers, and the affected pages show no clipping or overlap.

The four chapter and appendix edits and this record are local and uncommitted. The published PDF is unchanged.
