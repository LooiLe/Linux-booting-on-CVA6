# QUASAR CVA6 Linux bring-up

The project goal is to boot Linux on a customised CVA6 RISC-V processor implemented on a Digilent Genesys II FPGA at TUMCREATE.

## Project state

- Weeks 1–3 of the Linux boot learning programme are complete.
- Week 4 Lessons 1 and 2 are complete.
- Next is Week 4 Lesson 3, OpenSBI implementation.
- The existing bare-metal ML-DSA benchmarking workflow uses Vivado, OpenOCD and GDB.
- Linux has yet to boot successfully on the customised system.

## Working practices

- Verify the customised CVA6 hardware configuration against the actual design sources and hardware observations. Use the standard OpenHW reference design as a reference whose applicability must be checked.
- Maintain [project progress](docs/progress.md) as work advances. Record completed milestones, the next action and the evidence for each bring-up result.
- Distinguish documented findings, assumptions and experimentally verified results. Cite the design file, revision or documentation for documented findings. Identify what would resolve each assumption. For verified results, record the setup, procedure and observed output.
- Preserve the bare-metal benchmarking workflow during Linux bring-up. Keep generated FPGA and software build artifacts, local logs and credentials out of Git by default.
