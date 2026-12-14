# Learning progress and technical manual mapping

## Lesson record

| Learning milestone | Status |
| --- | --- |
| Weeks 1–3 | Complete, per the project handover. Individual lesson titles and outcomes are unavailable in this repository. |
| Week 4 Lessons 1 and 2 | Complete, per the project handover. |
| Week 4 Lesson 3 — OpenSBI implementation | In progress. The separate engineering effort reached a Linux root shell and passed the physical Linux functionality demo. [Boot validation](boot-validation.md) · [DEMO-001C validation](demo-001c-validation.md) |
| Subsequent lessons | Schedule and completion criteria pending the lesson conversation or syllabus. |

The current lesson can use the verified firmware ELF, GPT layout and FIT to explain the difference between ELF-relative and physical addresses, the ROM-to-OpenSBI calling convention, and the transition from M-mode firmware to S-mode U-Boot and Linux. For the latest build and engineering evidence, use the [SDK build report](sdk-build-report.md) and [first-boot audit](hardware-audit.md#2026-12-10--first-boot-compatibility-audit). The [earlier Lesson 3 handoff](lesson-3-handoff.md) preserves the initial transfer context.

## Provisional chapter mapping

**Internship manual chapter mapping is provisional until the project owner provides the latest internship technical research and implementation manual.** Its chapter titles, order and numbering are pending. Use that manual's table of contents to assign internship chapters when it is available.

The table below is a separate reference reading map. OpenHW paths are from the locally inspected CVA6 documentation index at commit `58429edca5a3aefe9496ee814cdf8d6234dff618`. The associations are suggested readings. Actual lesson completion is tracked above. [OpenHW documentation index](https://github.com/openhwfoundation/cva6/blob/58429edca5a3aefe9496ee814cdf8d6234dff618/docs/index.rst)

| Topic | Reference chapter or section | Project reading |
| --- | --- | --- |
| CVA6 architecture and integration | CVA6 User Guide, `docs/01_cva6_user/index.rst`, and CVA6 Design Document, `docs/03_cva6_design/index.rst` | [Reference target and source comparison](upstream-cva6-audit.md) |
| Feature requirements and product profiles | CVA6 Requirements Specification, `docs/02_cva6_requirements/cva6_requirements_specification.rst` | [ISA requirements of the actual build](hardware-audit.md#2026-12-10--first-boot-compatibility-audit) |
| Privilege, address translation and Sv39 | CV64A6 MMU, `docs/06_cv64a6_mmu/index.rst` | [Processor and memory findings](upstream-cva6-audit.md) |
| FPGA SoC integration and reset | CVA6 APU, `docs/05_cva6_apu/index.rst` | [Reference map, Boot ROM and UART](upstream-cva6-audit.md) |
| Week 4 Lesson 3, firmware and device-tree handoff | OpenSBI generic platform and firmware documentation, plus the SDK Genesys II boot flow | [Build and artifact verification](sdk-build-report.md) · [Proposed board checks](boot-validation.md) |

Use the lesson conversation for explanations, quizzes and presentation preparation. When a lesson is completed, add its date, topics or chapter references and remaining questions here. Record engineering outcomes in [progress](progress.md) and lab observations in [boot validation](boot-validation.md).
