# Linux Booting on CVA6

This QUASAR project at TUMCREATE aims to boot Linux on a customised CVA6 RISC-V processor implemented on a Digilent Genesys II FPGA.

## Current status

Linux has yet to boot successfully on the customised system. Weeks 1–3 and Week 4 Lessons 1 and 2 of the Linux boot learning programme are complete. The next lesson is Week 4 Lesson 3, OpenSBI implementation.

The existing bare-metal ML-DSA benchmarking workflow uses Vivado, OpenOCD and GDB. Verify the hardware configuration against the actual design sources and measurements before making firmware or Linux configuration decisions.

## Repository layout

| Directory | Contents |
| --- | --- |
| `hardware/` | Custom CVA6 RTL, FPGA constraints and Vivado project scripts |
| `firmware/` | Platform firmware, including OpenSBI configuration and integration |
| `bootloader/` | Bootloader configuration and patches |
| `linux/` | Kernel configuration, device tree sources and patches |
| `rootfs/` | Root filesystem recipes, configuration and overlays |
| `scripts/` | Build, debug and bring-up scripts |
| `docs/` | Project progress, hardware findings and reproducible procedures |
| `logs/` | Local captures from builds, debugging and boot attempts |

See [project progress](docs/progress.md) for the learning milestones and bring-up record. See [project guidance](AGENTS.md) for how to record findings and keep the project current.

Commit source files, configuration, scripts and documentation. Generated builds, FPGA bitstreams, binary libraries, boot images, raw logs and credentials are ignored by default.
