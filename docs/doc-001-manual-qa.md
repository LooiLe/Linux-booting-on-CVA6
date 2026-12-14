# DOC-001 — Technical manual reconciliation and QA

**14 December 2026 (Singapore), personal computer.** Local `main` fast-forwarded from `cdc7a0996b8e5e29b0d00b4d2ba2b6c72f18f84e` to the approved live `origin/main` at `b99379c2b54e11e351d048647e5f7985d27d0c7a`. No incoming path overlapped the two existing Markdown edits or the extracted deployment directories. The reviewed PDF incorporates local uncommitted DOC-001 changes on top of that revision.

## Source review

| Part | Review outcome |
| --- | --- |
| Front matter | Updated the revision to DOC-001, the date to 14 December, and the experiment row to include DEMO-001. Retained the four-week scope and established typography. |
| 1. Introduction | Checked the approved SHA3 v3 target and separation of the pristine upstream and QUASAR ML-DSA milestones. |
| 2. CVA6 and FPGA | Reconciled the operator-confirmed CPU RESET and later UART results with the static audits. Fixed duplicate link markup. Independent FPGA configuration identity remains open. |
| 3. Privilege and boot fundamentals | Checked the M/S/U, SBI and timer explanations against the reference path and their stated scope. |
| 4. Complete boot sequence | Checked the ROM-to-userspace flow and distinction between documented stages and the observed sequence. |
| 5. Boot components | Linked the ROM, OpenSBI, U-Boot and Linux verification checklists to existing artifact and UART findings. |
| 6. Toolchain | Checked SDK GCC 14.4.0, Linux ABI and APP-001 cross-compile context. |
| 7. Tool selection | Reconciled repeat evidence and retained the tool rationale. |
| 8. OpenHW reference | Checked GPT and raw firmware/FAT descriptions and the distinct OpenHW reference configurations. |
| 9. Operating instructions | Confirmed §9.7.3 records APP-001B and DEMO-001C and §9.10 M8 records the physical pass. M6 keeps the operator-confirmed repeat and deferred formal tests. |
| 10. Kernel and device tree | Checked the distinction between reference hardware description, implemented hardware and runtime driver evidence. |
| 11. Root filesystem | Reviewed initramfs, PID 1 and persistent-root distinctions against the SDK and observed shell. |
| 12. Testing and troubleshooting | Linked the actual M0–M8 milestones, clarified the host/target evidence split in §12.6, and removed nested cross-links in the troubleshooting table. |
| 13. Limitations and future work | Kept SD-card provenance and independent FPGA identity open and scoped the one-CPU demo measurements. Secure boot awaits supervisor clarification of both trust model and signature algorithm. |
| 14. References and Q&A | Verified the printed §§14.1–14.6 and all 51 IEEE references in their existing order. |
| Appendix A | Verified boot diagram captions and the distinction between observed stages and static memory handoff findings. |
| Appendix B | Checked the command index against actual Chapter 9 destinations. |
| Appendix C | Reviewed the static address map and software pins with identity limits preserved. |
| Appendix D | Retained BOOT-001B.2, APP-001A/B and offline DEMO-001A/B evidence. D.7 carries the physical DEMO-001C result, including exact poll observations, process/worker IDs, CPU time, counter pairs, responsiveness and shutdown. |
| Appendix E | Specified a rehearsal with a fresh UART capture, a verified executable, scripted and interactive steps, and a verified transcript excerpt as fallback. |

DEMO-001C measured five completed batches for each worker within 400 ms on one online CPU. The context-switch counters support interleaved progress. Individual scheduling order and slice lengths remain unmeasured. The five poll times are separate one-run elapsed observations. Worst-case latency remains unmeasured. The interactive command path was exercised via scripted stdin. [Physical evidence](demo-001c-validation.md)

## Build and inspection

- Ran `latexmk -xelatex -outdir=build/doc-001-presentation main.tex` from `manual/` in the existing WSL environment. Biber 2.19 processed the consolidated bibliography. An initial draft failed when LaTeX interpreted the dollar sign in the shell exit-status command as math syntax. Escaping it fixed the build. The later visual pass caught an isolated Chapter 13 spill page, which was removed by tightening the text within the existing style.
- Final PDF `manual/build/doc-001-presentation/main.pdf` is 420,760 bytes, 72 A4 pages. SHA-256 `f3c81ee8fe2acba28916abdb93b91783456f87cbcdf2d281848c26d5f7e7e758`. The final log has 12 underfull box notices and no undefined references or citations, missing glyphs, font warnings or overfull boxes. No Biber warnings or errors.
- Rendered all pages at 100 dpi. Inspected all pages of the first complete layout, compared the final rasters, then visually inspected all 21 changed final pages. The remaining 51 final images were byte-identical to visually reviewed images. No clipped listings, overlapping content or overflowing tables were found. Figures, captions, headings and page transitions retain the established layout.
- Verified 14 chapter destinations, five appendices, all 182 table-of-contents destinations and the 51 IEEE entries in order. The PDF resolves §§9.7.3, 9.10, 12.6, 14.1 and Appendix D.7. Extracted 29,772 word boxes and verified they fit the A4 page bounds. Checked embedded project-evidence links for the expected paths. External bibliography sites were not individually revisited. Build, render and structure logs remain in the ignored build directory.

## Next presentation task

After DOC-001 approval, rehearse Appendix E on the work computer in a separately authorized serial session. Confirm the existing SHA3 v3 root shell and checksum of the staged executable. Start a fresh UART capture, run `./demo001 --demo` and immediately record the exit code. Show the client/service IDs, the two worker results, the five observed poll waits and the separate job deadline. Then rehearse submit, status, cancel and collect interactively. Prepare a verified transcript excerpt as a fallback. Keep raw evidence local. The four-week scope, lesson completion and assessment status are unchanged. No SDK build, hardware operation, staging, commit or push occurred during DOC-001.
