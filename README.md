# Linux Booting on CVA6

This QUASAR project at TUMCREATE is bringing up Linux on a Digilent Genesys II FPGA. The current target is upstream OpenHW CVA6. The customised QUASAR ML-DSA design is a separate future integration.

## Current status

The pinned reference SDK built successfully and its boot images passed offline verification. Compatibility with the active FPGA image and the first Linux boot remain pending. Start with the [shared project context](docs/project-context.md).

## Repository layout

| Directory | Contents |
| --- | --- |
| `hardware/` | FPGA artifacts and hardware project inputs |
| `firmware/` | Platform firmware, including OpenSBI configuration and integration |
| `bootloader/` | Bootloader configuration and patches |
| `linux/` | Kernel configuration, device tree sources and patches |
| `rootfs/` | Root filesystem recipes, configuration and overlays |
| `scripts/` | Build, debug and bring-up scripts |
| `docs/` | Project progress, hardware findings and reproducible procedures |
| `logs/` | Local captures from builds, debugging and boot attempts |

See [engineering progress](docs/progress.md), [learning progress](docs/learning-progress.md) and [project guidance](AGENTS.md).

Keep generated outputs, raw logs and credentials out of commits by default. Review staged files explicitly when transferring selected artifacts. See `.gitignore` for the current path rules.
