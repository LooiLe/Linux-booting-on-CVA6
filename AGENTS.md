# QUASAR CVA6 Linux bring-up

Read [shared project context](docs/project-context.md) and [engineering progress](docs/progress.md) before starting project tasks. Use the relevant linked record for detailed evidence.

## Project state

- The approved experiment is **BOOT-001 — SHA3 v3 hardware compatibility boot using the upstream CVA6 SDK** on Genesys II. Pristine upstream CVA6 hardware and the customised QUASAR ML-DSA design are separate milestones. See the [engineering decision](docs/engineering-decisions.md#2026-12-10--sha3-v3-approved-for-the-first-sdk-compatibility-run).
- The Lessons conversation tracks learning completion in Living Project Progress. An engineering milestone does not advance a lesson. [Living Project Progress](https://docs.google.com/document/d/1CjZ7DD1mNPoJZTq-MaRuKRwnAv2qnLeZMOq4MrcPh7Y/edit)
- The bare-metal ML-DSA benchmarking workflow uses Vivado, OpenOCD and GDB. Preserve it.

## Working practices

- Codex maintains repository Markdown as the authoritative engineering evidence. After completing work, update the relevant engineering, decision or validation record and preserve dated history.
- Label official reference information, locally inspected source, verified build artifacts, user-confirmed information, physical observations and assumptions. Cite source paths, lines and revisions, or record the experiment setup, procedure and output. Establish build provenance or hardware evidence before applying reference RTL findings to the active FPGA.
- The Lessons conversation maintains the learning checkpoint and the Reports conversation maintains the engineering checkpoint in Living Project Progress. Both read current committed engineering records directly from GitHub. Routine manual uploads are no longer required. [Living Project Progress](https://docs.google.com/document/d/1CjZ7DD1mNPoJZTq-MaRuKRwnAv2qnLeZMOq4MrcPh7Y/edit) · [Engineering repository](https://github.com/LooiLe/Linux-booting-on-CVA6)
- Use [the LaTeX technical manual](manual/README.md) for chapter structure and the approved internship manual. Include relevant manual updates in significant engineering tasks and update Appendix D when new experimental evidence is available. Cite the detailed evidence in `docs/`.
- Lessons prepares technical content and documentation tasks. Reports reviews engineering evidence and documentation and maintains those checkpoints in Living Project Progress. Codex edits the LaTeX project, compiles the PDF and performs quality assurance.
- In handoffs, identify the relevant commit and uncommitted findings by path. Include changed manual sections, the PDF path, compilation results, visual checks and synchronization status.
- Keep generated FPGA and software build artifacts, local logs and credentials out of Git by default.
