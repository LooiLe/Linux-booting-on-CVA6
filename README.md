# Linux Booting on CVA6

This QUASAR project at TUMCREATE is bringing up Linux on a Digilent Genesys II FPGA. The approved first experiment is **BOOT-001 — SHA3 v3 hardware compatibility boot using the upstream CVA6 SDK**. A pristine upstream CVA6 hardware boot and the customised QUASAR ML-DSA integration are separate milestones.

## Current status

On 2026-12-11, SHA3 v3 booted the upstream CVA6 SDK deployment to a Buildroot root shell on Linux 7.1.10 and ran the APP-001B native Linux executable. The operator confirmed one CPU RESET repeat. Formal repeat and cold-boot tests are deferred, and full SD readback remains open. [Boot validation](docs/boot-validation.md#2026-12-11--boot-001b2-first-linux-to-shell) · [Application validation](docs/app-001b-validation.md)

DEMO-001P.2 passed the default and stepped presentation modes on 2026-12-14. The next step is the live PuTTY display check. DEMO-001C remains the validated fallback. Secure Linux boot follows the presentation. Cryptographic benchmarking and accelerator integration are deferred. [Presentation validation](docs/demo-001p2-validation.md) · [Shared project context](docs/project-context.md)

DEMO-002D validated the tracing-kernel boot, application regressions, physical scheduler capture and processor-reset rollback to the original Linux 7.1.10 FIT. DEMO-002E verified offline dashboard replay of the accepted CPU 0 trace. The corrected R2 live UART retest passed default and stepped playback, manual Advance and the recorded scheduler handoff. Actual projector readability remains deferred. [R2 validation](docs/demo-002e-r2-validation.md) [Physical validation](docs/demo-002d-validation.md) · [Dashboard integration](docs/demo-002e-validation.md)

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
