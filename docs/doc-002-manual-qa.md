# DOC-002 — Final pre-presentation manual reconciliation

**14 December 2026 (Singapore), personal computer.** Local `main` fast-forwarded from `b6596996932e89a5dcea2ca3f08fe4e5e9bdb49f` to live `origin/main` at `4f4c1bbd615a65ebb2362bbecd465a4212fb5d4f` without overlapping the unrelated APP and BOOT edits or the two extracted deployment directories. This PDF includes local DOC-002 changes on top of that revision. [Committed physical evidence](demo-001p2-validation.md)

## Reconciliation and operation

- §§9.7.3 and 9.10 distinguish the passed regression, default and stepped runs from the remaining PuTTY display check. §12.6 separates the individual IPC snapshots from the aggregate worker evidence.
- Appendix D.7 preserves the original DEMO-001C 400 ms controlled experiment. D.8 records host instrumented validation. D.9 records the physical DEMO-001P.2 66.225 s default runtime, the 20 s shared worker window, exact final rows, CPU times, context-switch counters and all five poll readings for each of the three runs. Sequential snapshots, clock reads and monitoring traffic add overhead. The measurements cannot reconstruct scheduling transitions or establish worst-case timeout latency.
- Appendix E specifies the verified default and stepped commands. The short stepped profile uses `--present --step --duration 15 --sample 6` and auto-advances after three seconds at each prompt. `--present --step` uses the longer default pacing. The original DEMO-001C fallback uses the original `transfer/` manifest and `--demo` from its own scratch directory. Both packages were reconstructed offline from their tracked chunks. The 94-chunk presentation ELF and 65-chunk fallback matched their manifests and the recorded hashes. Application paths are unchanged.

## Build and QA

Ran `latexmk -xelatex -outdir=build/doc-002-review main.tex` from `manual/` in the approved WSL environment. XeLaTeX and Biber 2.19 produced `manual/build/doc-002-review/main.pdf` with **73 A4 pages**, 426,848 bytes and SHA-256 `3fbb640c284efdbfea07e5e228fdffc88a448d3f6c3e5f5d4d0331a416afb241`.

An initial overfull Appendix E sentence was shortened and the manual rebuilt. The final log has 12 underfull box notices, no unresolved references or citations, missing glyphs, font warnings or overfull boxes. Biber emitted no warnings or errors. The full-document regression check verified all 14 chapters, five appendices, 184 table-of-contents destinations, A4 text bounds and all 51 IEEE references in order. The DEMO-001P.2 evidence link points to the committed source.

Compared all final page rasters with the fully reviewed DOC-001 build at the same resolution. Fifty-nine matched previously reviewed pages byte for byte. Visually checked the 14 changed physical pages (1, 4–6, 45–48, 56–58 and 71–73). The section headings, figures, continued milestone table, new evidence tables and rehearsal commands were legible with no clipping, overflow or overlap. The additional page keeps the physical measurements together in Appendix D. External bibliography sites were not revisited.

## Proposed documentation inventory

| Path | Purpose |
| --- | --- |
| `README.md` | Current presentation milestone |
| `docs/chat-handoff.md` | Presentation and documentation checkpoint |
| `docs/demo-001p-host-validation.md` | Follow-up link to the later physical validation |
| `docs/demo-001p2-validation.md` | Link from the physical record to the manual QA |
| `docs/doc-002-manual-qa.md` | Source reconciliation and full-document QA |
| `docs/progress.md` | Engineering documentation status |
| `docs/project-context.md` | Shared baseline, fallback and remaining display check |
| `manual/main.tex` | DOC-002 title-page revision |
| `manual/chapters/09-step-by-step-fpga-linux-boot-instructions.tex` | Verified operation and milestone M9 |
| `manual/chapters/12-testing-debugging-and-troubleshooting.tex` | Capture requirements and interpretation |
| `manual/appendices/d-boot-logs-and-testing-results.tex` | Separate exact physical measurements |
| `manual/appendices/e-technical-presentation-materials.tex` | Rehearsal and fallback procedure |

The generated PDF, local logs, deployment folders and pre-existing APP and BOOT edits are outside the proposal. No commit or push was made. Lesson and assessment status are unchanged. Full SD provenance, formal repeat or cold-boot testing and independent FPGA identity remain open. Secure boot remains future work pending supervisor clarification. The next activity is a separately authorized PuTTY rehearsal on the actual presentation display with at least 80 columns and sufficient scrollback. Keep the verified fallback and raw UART captures on the work computer.
