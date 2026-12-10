# QUASAR CVA6 Linux bring-up

Read [shared project context](docs/project-context.md) and [engineering progress](docs/progress.md) before starting project tasks. Use the relevant linked record for detailed evidence.

## Project state

- The immediate objective is Linux boot on the existing upstream OpenHW CVA6 Genesys II baseline. The separate customised QUASAR ML-DSA design is for future integration.
- The [learning record](docs/learning-progress.md) tracks the lesson position separately from engineering progress.
- The bare-metal ML-DSA benchmarking workflow uses Vivado, OpenOCD and GDB. Preserve it.

## Working practices

- Treat the repository Markdown as the shared record. After completing work, update the relevant evidence, decision, learning or validation record and refresh engineering progress when status changes. Keep the context entry point concise and preserve dated history.
- Label official reference information, locally inspected source, verified build artifacts, user-confirmed information, physical observations and assumptions. Cite source paths, lines and revisions, or record the experiment setup, procedure and output. Establish build provenance or hardware evidence before applying reference RTL findings to the active FPGA.
- Route lesson explanations, quizzes and presentations to the Lessons conversation. Route engineering progress and reviews to the Reports conversation. Use current repository excerpts for both handoffs. Codex maintains the project files and carries out repository work.
- Keep generated FPGA and software build artifacts, local logs and credentials out of Git by default.
