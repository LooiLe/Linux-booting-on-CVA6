# Linux Booting on CVA6

This QUASAR project at TUMCREATE is bringing up Linux on a Digilent Genesys II FPGA. The approved first experiment is **BOOT-001 — SHA3 v3 hardware compatibility boot using the upstream CVA6 SDK**. A pristine upstream CVA6 hardware boot and the customised QUASAR ML-DSA integration are separate milestones.

## Current status

The pinned reference SDK and the deployment image passed offline verification. The recovered SHA3 v3 build is the approved experimental baseline. The next power-on configuration and physical boot remain unverified. Start with the [shared project context](docs/project-context.md).

## Live documentation

- Codex maintains authoritative engineering evidence in this repository. Both ChatGPT conversations read the current committed Markdown on GitHub. Codex handoffs identify any uncommitted findings by path. [Engineering repository](https://github.com/LooiLe/Linux-booting-on-CVA6)
- The Lessons conversation maintains the learning checkpoint and the Reports conversation maintains the engineering checkpoint in the shared Google Doc. Learning completion is tracked independently of engineering completion. [Living Project Progress](https://docs.google.com/document/d/1CjZ7DD1mNPoJZTq-MaRuKRwnAv2qnLeZMOq4MrcPh7Y/edit)
- Use [the LaTeX technical manual](manual/README.md) for chapter structure and the implementation narrative. Living Project Progress also tracks the documentation checkpoint.

Routine manual uploads of repository Markdown to ChatGPT are no longer required.

## Repository layout

| Directory | Contents |
| --- | --- |
| `hardware/` | FPGA artifacts and hardware project inputs |
| `firmware/` | Platform firmware, including OpenSBI configuration and integration |
| `bootloader/` | Bootloader configuration and patches |
| `linux/` | Kernel configuration, device tree sources and patches |
| `rootfs/` | Root filesystem recipes, configuration and overlays |
| `scripts/` | Build, debug and bring-up scripts |
| `docs/` | Authoritative engineering evidence, progress and reproducible procedures |
| `manual/` | Approved technical manual source and local build instructions |
| `logs/` | Local captures from builds, debugging and boot attempts |

See [repository engineering progress](docs/progress.md), [learning history and reference reading](docs/learning-progress.md), and [project guidance](AGENTS.md).

Keep generated outputs, raw logs and credentials out of commits by default. Review staged files explicitly when transferring selected artifacts. See `.gitignore` for the current path rules.
