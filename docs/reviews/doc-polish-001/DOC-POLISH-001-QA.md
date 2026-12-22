# DOC-POLISH-001 — Frozen review handoff

**Ready for independent ChatGPT review.** The operator's latest clean Ubuntu WSL rebuild exited 0. The last WSL console log confirms both targets up to date. This directory contains the source, scoped diff, PDF outputs and logs for that exact build. No LaTeX source changed during the freeze.

Live GitHub main was reverified at cd9966e5b0d2aae444fc8c5651a4fa68631a60ce. Local HEAD is cd6b2d29adf61b4cc19e6b00faaae2f2efa33359. The original tracked manual has no working diff. Initial and final Git statuses match: two modified files, docs/app-001a-userspace.md and docs/boot-001a-git-transfer.md, and untracked .doc-polish-001/, BOOT-001-deployment-partial-e5fb1d5/ and BOOT-001-deployment/. No commit, push, synchronization, progress checkpoint, hardware or boot media changes were made.

## Compilation and identity

Source members were byte-compared to the frozen ZIP, which has 50 allow-listed files and excludes build products, credentials, deployment binaries and unrelated changes. No archived source is newer than either PDF; the WSL recorder and the rendered §5.6, programming sequence and shell listing establish that the latest corrections are present. The scoped diff was independently regenerated from the verified baseline archive and matched byte-for-text after newline normalization. Build logs match the latest output and are archived separately.

The 16:41 main PDF is 445,109 bytes and 79 pages. The 16:42 planning PDF is 38,544 bytes and two pages. Both are A4 (595.28 × 841.89 pt). The SHA-256 manifest identifies every review deliverable. The WSL toolchain was Ubuntu 24.04 with TeX Live 2023/Debian XeTeX 3.141592653-2.6-0.999995, latexmk 4.83, Biber 2.19 and xdvipdfmx 20220710. The operator used latexmk -gg -xelatex main.tex planning-notes.tex.

The final logs contain zero overfull boxes, missing glyphs or unresolved citations/references. First-pass unresolved references and auxiliary-file notices clear after Biber and LaTeX convergence. The 71 main and 67 planning underfull notices are retained as nonblocking spacing diagnostics. Biber processed 51 keys, and the rendered §14.1 contains the complete numbered sequence [1]–[51]. All 452 internal main-PDF links have resolvable named destinations or direct destinations.

## Visual verification

Compared every physical page of the final PDF with the fully inspected 16:32 snapshot using extracted text and RGB pixel comparison at 100 dpi. Both tests found exactly seven changed pages: 3, 21, 32, 33, 49, 50, 51. The other 72 render identically. Chapter and appendix start pages stayed fixed. Each changed page was opened individually at 827 × 1170 pixels.

| PDF page | Area | Result |
| --- | --- | --- |
| 3 | Contents | §5.6 now points to printed page 27. |
| 21 | §4.7 | Appendix C/D cross-references fit and resolve. |
| 32–33 | §§5.5–5.6 | Heading and replacement paragraph stay together on printed page 27. The chapter break leaves whitespace below. No clipping. |
| 49 | §9.9 | Power-on precedes programming in the numbered procedure. |
| 50 | §9.10 | Shell listing includes /proc/meminfo, with clean wrapping. Acceptance table stays within its page. |
| 51 | §9.11 | Fault-isolation paragraph and checklist start cleanly after the table. |

## Chapter and appendix disposition

| Part | Summary |
| --- | --- |
| 1 | Prebuilt and source route selector and BOOT-001 scope. |
| 2 | Recovered SHA3 v3 architecture and separately identified historical reference hardware. |
| 3 | Privilege and SBI fundamentals retained. |
| 4 | Chronological handoff and observed-versus-static evidence, with provenance links. |
| 5 | ROM/OpenSBI/U-Boot/Linux responsibilities, FDT roles and completed §5.6. |
| 6 | Ubuntu host dependencies and Linux SDK toolchain checks. |
| 7 | Selected tools and alternatives retained. |
| 8 | Compatibility gate and reference GPT layout. |
| 9 | Both routes enter one media, programming and shell procedure. Includes readback comparison and fallback steps. |
| 10 | Isolated kernel/DTB exercise and all 13 rebuild cases. |
| 11 | Initramfs and untested rootfs overlay exercise. |
| 12 | Stage-first troubleshooting and evidence capture. |
| 13 | Baseline limitations and release gates. |
| 14 | Consolidated IEEE references in §14.1, Q&A and glossary. |
| A | Boot and DDR handoff diagrams. |
| B | Command index with shell verification. |
| C | Approved artifact manifest and software pins. |
| D | Build, first shell, application and recovery evidence, with links to DEMO-001/002. |
| E | Engineering Handover Checklist. |

## Remaining limitations

Independent review can proceed with the documented baseline and evidence boundaries. The exact approved deployment is available via the private package, subject to reader access. Exact derivative regeneration has not been independently reproduced. The SD prefix comparison is a documented procedure, and the original BOOT-001 image still has no independent byte-for-byte physical-card readback. The later DEMO-002 backup and rollback support the limited claims in Appendix D. The DTB and rootfs exercises are untested on hardware. Immutable FPGA provenance and formal cold-boot repeatability are open. The record establishes Linux shell operation on the recovered, operator-identified SHA3 v3 configuration, with APP-001B as an optional application check. Pristine upstream hardware, authenticated boot and ML-DSA integration remain independent milestones.

---

## Historical QA notes

The dated notes below describe prior source and build snapshots. The freeze status above supersedes their statements about pending compilation and layout review.

# DOC-POLISH-001 — Implementation candidate and QA

## Baseline and scope

The primary checkout's manual is the local baseline at cd6b2d29adf61b4cc19e6b00faaae2f2efa33359. The isolated source snapshot uses live GitHub main cd9966e5b0d2aae444fc8c5651a4fa68631a60ce, which incorporates the two newer published manual files, Chapter 12 and Appendix D. The snapshot was extracted from Git in .doc-polish-001 after the local clone failed with a Git shell signal-pipe permission error. The primary manual, two modified engineering Markdown files, and two untracked deployment directories were preserved. The candidate has no commit or push.

The scoped source diff covers main.tex, Chapters 1, 2, 4, 5, 6, 9–13, and Appendices C–E. It is relative to the verified main snapshot. All 14 chapters, five appendices and the 51 citation keys are retained. The figures and bibliography database were preserved.

## Procedure walkthroughs

- Route A. Verified the package directly from the pinned Git object. It is 64,250,822 bytes with SHA-256 1bd20ec48e2481c1a3bfe7f01745de9bce32707b47da969bf19ae048879a1edd, and all 40 manifest entries matched across the 41 files. A new reader still needs approved repository or transfer access.
- Route B. The SDK, Buildroot recipe, board DTS, U-Boot config, post-image script, FIT template, genimage config and output directories are identified from the engineering source audit. The walkthrough joins Route A at deployment. Fresh-host setup and independent regeneration of the exact deployment derivative were not executed. A separately authorized software-only verification should build from the pins in a fresh environment and compare the generated firmware, FIT members, FAT and GPT against the deployment manifest. Exact SHA3 v3 hardware regeneration remains blocked by incomplete immutable provenance.
- Rollback. The draft points to the documented alternate FIT on FAT partition 2 and the verified return to baseline FIT autoboot. A new card write, reset, board session, debugger operation or readback was outside this work. The original physical-card GPT difference, original full-image readback gap and cold-boot repeatability gap remain open.
- Untested exercises. The isolated DTB model change, rootfs overlay and orderly shutdown examples need their stated offline or separately authorized runtime verification. The build matrix describes affected artifacts and where a change requires requalification, rather than asserting physical results for each row.

## Build and PDF checks

WSL reported access denied. Windows MiKTeX was used for an offline preview with Biber, direct XeLaTeX and xdvipdfmx. The executables emitted output but the wrapper failed with exit -1073740791 and access-denied diagnostics for the host MiKTeX log directory. The preview is usable for review; clean completion of the prescribed WSL latexmk build remains open. The initial Windows build attempts did not provide a clean baseline PDF and successful intermediate compile gates.

Commands from the isolated manual directory:

    biber build/main.bcf
    xelatex -no-pdf -interaction=nonstopmode -halt-on-error -output-directory=build main.tex
    xdvipdfmx -o build/DOC-POLISH-001-preview.pdf build/main.xdv

Poppler verified the preview is 79 A4 pages. All 79 pages rendered and were screened in contact sheets at 45 dpi. Content-level full-size visual review is pending. The final main.log has 71 underfull notices and no overfull, undefined-reference/citation or missing-character matches. Biber logged 51 citation keys. Static source checking found no missing references or duplicate explicit labels. PDF inspection found 185 bookmarks resolving to pages and 446 internal links with no missing named destinations. The PDF title and both route labels, the matrix and Appendix E were confirmed.

## Disposition

Documentation source candidate and review preview are available. The revised section inventory, artifact manifest consolidation and command examples still warrant final editorial review. Fresh-host build/package exercise, clean WSL toolchain verification, full-size visual review and synchronization remain pending. Living Project Progress was read. No checkpoint was changed. Engineering and learning acceptance are unchanged.
# Final QA follow-up

**Status: Implemented.** Clean WSL compilation and full-size validation have not been established. The source archive is for independent review. DOC-POLISH-001-native-review.pdf is the latest 79-page Windows preview and includes the Chapter 9 corrections. It is not the requested clean WSL main.pdf.

## Chapter-by-chapter review

| Section | Disposition |
| --- | --- |
| 1 | Routes A and B plus the learning route are present. |
| 2 | Hardware requirements, address map and recovered configuration retained. Historical accelerator and architecture discussion remains longer than needed. |
| 3 | Privilege and SBI explanations retained. No source change. |
| 4 | Added evidence-labelled handoff reference from FPGA to shell. |
| 5 | Added ROM, U-Boot control and Linux-bound FDT distinctions. |
| 6 | Host/target toolchains and environment preflight retained. An audited installation command for a minimal fresh host is still missing. |
| 7 | Tool selection matrix retained. No source change. |
| 8 | Reference hardware and compatibility gate retained. Keep reference claims separate from the physical SHA3 v3 run. |
| 9 | Both routes converge at media preparation. Corrected the SDK root script/template location and the existing-config behavior. Added a target shell checklist and classified ELF and debugger procedures as advanced. Card readback remains a documented requirement with no fully worked host procedure. |
| 10 | Kernel/DTB exercises and 13-row rebuild matrix present. Check modules against the installed kernel and its configuration. The model-string exercise and exact DTB rebuild invocation are not verified end to end. |
| 11 | Overlay workflow is marked untested. It identifies the config and artifact checks but still lacks an executed source-to-derivative example. |
| 12 | Removed demo-specific fault cases and expanded safe first checks. Some entries still need a concrete corrective or escalation action specific to the symptom. |
| 13 | Updated future-work boundaries and kept release gates. |
| 14 | IEEE bibliography in §14.1 and citation keys preserved. No source change. |
| A–B | Boot placement diagrams and command index retained. Add the new shell checklist to the index during the final navigation pass. |
| C | Approved package, bitstream and image identity established. Intermediate artifact size/hash evidence remains linked rather than fully consolidated. |
| D | Boot and application evidence retained, with summarized experiment links and rollback limitations. |
| E | Engineering Handover Checklist in place. |

## Pinned source cross-check

Retrieved the top-level SDK Makefile, post_image.sh, fitImage.its.template, and the Genesys II Buildroot, U-Boot and genimage configs from OpenHW SDK revision 267794dfa2e217461719511297f6a57a4e7eb939. The Makefile delegates to Buildroot, reuses an existing .config, and selects separate build and install directories. The Buildroot board config selects Linux 7.1.10, the board DTS for U-Boot, gzip CPIO, Linux Image.gz and generic OpenSBI with U-Boot payload. The root-level post-image script sets RV64 load and entry to 0x80200000, runs host mkimage, and invokes genimage with the board config. The FIT selects standard and packages Image.gz, u-boot.dtb and rootfs.cpio.gz. The U-Boot config selects the FAT partition and 0x90000000 buffer, and the genimage config pairs raw firmware with FAT. These checks establish the integrated packaging relationships. Per-row incremental rebuild targets and runtime outcomes were not independently established for all 13 cases.

## Offline walkthrough disposition

| Walkthrough | Result |
| --- | --- |
| Prebuilt Route A | Package and its 40 manifest checks were verified from Git. Deployment flow is traceable. Reader access, independent card readback instructions and exact hardware actions still require qualification in the local environment. |
| Source Route B | SDK command, configuration inputs and output flow verified from pinned source and records. Fresh-host package setup and reproducible preparation of the approved derivative are open. There is no verified independent FPGA regeneration path. |
| Kernel/DTB | Isolated Image.gz artifact and prior alternate-FIT build have evidence. Model-only DTB change and exact standalone recipe remain untested. |
| Rootfs | Pinned overlay and post-image hook verified from source. Full derivative staging procedure and safe requalification of the CPIO/FIT/FAT/GPT outputs remain open. |
| Alternate FIT/rollback | DEMO-002B/C/D back the recorded build, FAT-only deployment and processor-reset return to the original FIT. For a new candidate, use the verified load range and compare the chosen FIT and three payload digests. Reader procedure still needs an explicit command transcript for one-time alternate selection. |

A fresh SDK build was not attempted. Prior Ubuntu 24.04 WSL2 evidence used ext4, network access, 14 logical CPUs, 15 GiB RAM and 4 GiB swap, with substantial free host and WSL storage. Those are recorded host characteristics, not established minima. A fresh build needs separate approval and planned time and storage for Buildroot downloads, toolchain, sources, intermediate objects and images.

## Toolchain diagnosis and owner-side fallback

From the Codex session, wsl.exe --version succeeded and reported WSL 2.5.10.0. The directory-independent commands wsl.exe -l -v and wsl.exe -d Ubuntu-24.04 -- true both exited -1 with WSL service E_ACCESSDENIED. This precedes LaTeX or candidate path resolution. It establishes neither a broken Ubuntu installation nor a Windows-wide access restriction. The native MiKTeX log paths are also denied in this session. A previous genuine LaTeX error, the unescaped underscore in BR2_ROOTFS_OVERLAY, was corrected before the earlier preview. The native preview is separate evidence from the prescribed WSL build.

If WSL launch is available in a regular PowerShell session, run from the repository root:

    wsl.exe -l -v
    wsl.exe -d Ubuntu-24.04 -- true
    $manual = (Resolve-Path -LiteralPath '.doc-polish-001/manual').Path
    wsl.exe -d Ubuntu-24.04 --cd "$manual" -- sh -lc 'pwd; command -v latexmk xelatex biber'
    wsl.exe -d Ubuntu-24.04 --cd "$manual" -- latexmk -gg -xelatex main.tex planning-notes.tex 2>&1 |
      Tee-Object -FilePath '.doc-polish-001/WSL-latexmk.log'
    $LASTEXITCODE

Expect Ubuntu-24.04 in the listing, exit 0 from the launch probe, the candidate directory and three executables in the preflight, then exit 0 and build/main.pdf and build/planning-notes.pdf. If the listing or launch fails there too, record that error before investigating Windows/WSL configuration. If only the path probe fails, capture the mounted directory and PATH output. No reinstall or system security change was attempted.

## Review package and preservation

The ZIP contains only 50 allow-listed manual sources, bibliography, figure/listing assets and configuration/instructions. Archive CRC checks passed and the entries were screened for private-key headers and common token patterns. Build outputs, deployment archives, raw logs, hardware files and unrelated sources are excluded. The diff includes the new listing. Original manual has no working diff against local HEAD. Live GitHub main remained at cd9966e5b0d2aae444fc8c5651a4fa68631a60ce. Existing engineering edits and both untracked deployment directories were preserved. Living Project Progress was read and was not changed.


## Current native review build

The current candidate ran through XeLaTeX to a 79-page XDV and xdvipdfmx produced the review PDF. MiKTeX still returned -1073740791 after output, with denied host log writes. The native build reused the Biber output from the unchanged bibliography. Static source validation found no duplicate explicit labels or unresolved references. The native build log contains 71 underfull notices, zero overfull notices, zero undefined citation/reference notices and zero missing glyph notices. Underfull spacing and layout should be rechecked at full size after the clean WSL build. The current preview has 185 valid bookmark destinations and 447 internal links with no missing named destination. Full-size page inspection remains pending. The previous contact-sheet check does not apply as final QA to this new preview.

Native command lines, from the candidate manual directory:

    xelatex -no-pdf -interaction=nonstopmode -halt-on-error -output-directory=build main.tex
    xdvipdfmx -o build/DOC-POLISH-001-native-review.pdf build/main.xdv

The review build logs are separately archived. They contain local tool and workspace paths. The uploadable source ZIP contains none of these logs.

The direct outside-sandbox build request timed out in automatic permission review before spawning WSL. No elevated clean build exit code exists. The owner-side commands above can distinguish the Codex execution restriction from a Windows/WSL problem on the normal desktop account.

## Operator WSL build and visual QA — 22 December 2026

GitHub main was independently reverified at cd9966e5b0d2aae444fc8c5651a4fa68631a60ce. Local HEAD remains cd6b2d29adf61b4cc19e6b00faaae2f2efa33359. Initial and final status both show modifications to docs/app-001a-userspace.md and docs/boot-001a-git-transfer.md and the three untracked directories .doc-polish-001/, BOOT-001-deployment-partial-e5fb1d5/ and BOOT-001-deployment/. The original tracked manual has no working diff. No hardware, media, project checkpoint, commit, push or synchronization action was taken.

The operator reported exit 0 for the prescribed Ubuntu WSL clean build. WSL-latexmk.log reports up-to-date targets. The main recorder file includes the new 09-shell-acceptance.txt listing. Before QA corrections, every allow-listed source member was byte-identical to the source ZIP and older than the PDFs. Recorded PDF sizes agree with the operator report. The unchanged compiled source ZIP, corresponding diff, PDFs and logs are preserved in wsl-compiled-snapshot/. That snapshot is a coherent review package for the exact successful build.

| Build output | Size | Pages | MediaBox | SHA-256 |
| --- | ---: | ---: | --- | --- |
| main.pdf | 442,529 bytes | 79 | 595.28 × 841.89 pt, A4 | 85466c19953a0bab868a043c973df4f4164d4c8d1aaddfa50fc98c1f1b5aec59 |
| planning-notes.pdf | 38,547 bytes | 2 | 595.28 × 841.89 pt, A4 | 16f3783491a2d8f4fe9bae522af348dae682591bd637918484327f2a309bc512 |

Final WSL TeX logs contain zero unresolved citations or references, overfull boxes and missing glyphs. Biber completed the unchanged bibliography. The 71 main and 67 planning underfull notices are loose spacing, commonly around narrow table or diagram text and long material. The inspected main pages show no clipped content from those notices. Layout disposition for remaining pages and the corrected build is open. The WSL main PDF has 447 internal targets with no missing named destination. The prior MiKTeX permission errors apply to the native runs only.

Rendered all 79 main pages individually at 100 dpi (827 × 1170). Full-size inspection completed on physical PDF pages 1–10, 34–35, 38–43, 48–57, 60–63, 66–68, and 71–79 (44 total). This includes the cover and navigation, §6.8, §§8.1–8.7, the Route A/B and build sections in §§9.1–9.4, §§9.8–9.11, §§10.1–10.9 including the full 13-row matrix, §§11.1–11.2 and 11.8–11.9, §§12.1–12.7, references 1–51 in §14.1 and Appendices A–E. Figures, captions, hashes and commands fit their frames on the inspected pages. Cover revision was stale, §12.1 repeated “milestones,” and Appendix B omitted the newer shell listing. The Chapter 10 matrix continues with repeating headers and splits at a row boundary. Several chapter-ending pages retain white space from the existing chapter page-break policy. Remaining pages have renders available but lack individual full-size inspection. Full-size QA for the amended candidate is pending the rebuild.

### Corrections after the successful WSL build

- Cover now identifies DOC-POLISH-001. Fixed duplicated wording in §12.1, indexed the target-shell listing in Appendix B, and kept the .config filename together in Appendix C.
- §6.8 gives the exact Ubuntu 24.04 dependency list from the pinned SDK README plus the normal apt index refresh. It still requires a documented clean host run to verify dependencies in practice.
- §9.8 gives the read-only backup, independent reread, byte-count and digest procedure from DEMO-002C and an exact prefix comparison of ordinary files. The historical BOOT-001 source-image readback remains open.
- §10.8 ties the model-string exercise to the pinned SDK board DTS, integrated build and actual DTB output name. The proposed alternate FIT changes only the DTB input and preserves the baseline firmware/kernel/ramdisk. §11.9 gives the actual pinned rootfs overlay directory, marker file, top-level SDK build and archive check. Neither modification exercise has been physically tested.
- The exact clean regeneration of the historical deployment derivative remains a separate open verification. The engineering record verifies removal of four host keypairs while preserving 486 other CPIO records, kernel/DTB, firmware and partition layout. It does not supply a checked-in metadata-preserving transformation with a reproduced final digest. Use Route A for exact approved bytes, or qualify a new derivative separately. No fresh SDK build was started.

The amended ZIP and diff are separate from the successful WSL snapshot. Do not pair the earlier PDF with the amended ZIP as a final build. Codex's basic WSL launch probe still returned Wsl/Service/E_ACCESSDENIED before latexmk. Once WSL can run, execute the command below from the repository root, check exit 0, then repeat the artifact-identity and visual checks.

    $manual = (Resolve-Path -LiteralPath '.doc-polish-001/manual').Path
    wsl.exe -d Ubuntu-24.04 --cd "$manual" -- latexmk -gg -xelatex main.tex planning-notes.tex 2>&1 |
      Tee-Object -FilePath '.doc-polish-001/WSL-latexmk-qa.log'
    $LASTEXITCODE

The compiled snapshot meets the build milestone for its exact source revision. The amended candidate is Implemented pending its own clean build and full-size QA.
The outside-sandbox WSL rebuild request timed out in automatic permission review before the process started. No clean build exit code exists for the amended candidate from this session.

## Freeze review of the 16:32 WSL build

The live GitHub main ref still resolves to cd9966e5b0d2aae444fc8c5651a4fa68631a60ce. Local HEAD is cd6b2d29adf61b4cc19e6b00faaae2f2efa33359. Initial and final Git status show the same two edited engineering records and three untracked directories. The original manual has no working diff, and the engineering records and deployment directories were left untouched. Living Project Progress was read; no checkpoint, hardware, media, commit, push or synchronization action was taken.

The operator's WSL-latexmk-qa.log ends with both targets up to date. The amended source ZIP matched every packaged working file byte for byte before review edits, and no source member was newer than the PDFs. The TeX recorder lists the candidate shell acceptance listing. The matching source ZIP, diff, PDFs and clean WSL logs are preserved under wsl-amended-snapshot/. This snapshot supersedes the earlier 16:03 build as the most recent successful build but precedes the final corrections below.

| Output | Bytes | Pages | Paper | SHA-256 |
| --- | ---: | ---: | --- | --- |
| main.pdf | 444,595 | 79 | A4, 595.28 × 841.89 pt | 54d57356e190063b7fe1114182399f84e779cd61760a0821972607dca6530b55 |
| planning-notes.pdf | 38,545 | 2 | A4, 595.28 × 841.89 pt | 2a1fe44c3ec4c694e0ca360887b9e4a7e3ea505f2246a4602592533d0e134c1d |

Ubuntu WSL ran TeX Live 2023/Debian XeTeX 3.141592653-2.6-0.999995, latexmk 4.83, Biber 2.19 and xdvipdfmx 20220710. The first-pass missing toc/lof/lot diagnostics written to stderr appear as NativeCommandError in PowerShell. Later TeX passes and Biber completed; Biber read 51 keys. Final main and planning logs have zero undefined references or citations, missing characters or overfull boxes. Main has 71 underfull notices; planning has 67. These represent loose spacing and hyphenated material, including narrow tables and labels, without observed clipping in the rendered main PDF. PDF validation found 448 internal links with no missing named destination.

### Visual QA

Rendered and individually inspected all 79 main PDF pages at 100 dpi (827 × 1170). The page numbers here are physical PDF pages. The main remaining editorial blocker was the unfinished prompt list at §5.6 on pp. 32–33. Other layout observations were a small historical raster diagram on p. 16 (the current functional diagram on p. 9 is legible), wrapped long URLs and identifiers, and whitespace at chapter ends. The active figures, command listings, running heads and tables exhibited no publication-blocking clipping. The rebuild matrix continues between rows with a repeating header.

| Chapter or appendix | Physical PDF pages | Summary and disposition |
| --- | --- | --- |
| Front matter | 1–6 | Updated cover identity, contents and figure/table navigation checked. |
| 1 | 7–8 | Route selector and active configuration scope checked. |
| 2 | 9–17 | Recovered SHA3 v3 architecture and explicitly historical QUASAR map distinguished. |
| 3 | 18–19 | Privilege diagram and SBI/trap context retained. |
| 4 | 20–23 | Handoff evidence retained; replaced a future-document instruction with links to Appendices C and D. |
| 5 | 24–33 | ROM, SBI, U-Boot, FIT and Linux prerequisites retained; replaced the unfinished §5.6 outline with the documented BOOT-001 dependencies. |
| 6 | 34–35 | Pinned SDK host requirements and installed-tool verification checked. |
| 7 | 36–37 | Tool rationale and selection table retained. |
| 8 | 38–39 | Reference GPT diagram and compatibility gate checked. |
| 9 | 40–51 | Both routes converge at §§9.8–9.10, with separate advanced inspections. Clarified power-on before FPGA programming and added meminfo to match the §9.10 milestone table. |
| 10 | 52–56 | §10.8 isolated DTB procedure and §10.9 all 13 rebuild cases checked. |
| 11 | 57–60 | §11.9 rootfs overlay exercise checked against the pinned SDK and stays marked untested. |
| 12 | 61–63 | Stage triage, driver/ABI cases and evidence template checked. |
| 13 | 64–65 | Open hardware, software and repeatability gates retained. |
| 14 | 66–70 | §14.1 consolidated IEEE references 1–51 retained; URLs and glossary wraps checked. |
| A | 71 | Boot chain and memory reuse figures checked. |
| B | 72 | Target shell lookup resolves to §9.10. |
| C | 73–74 | Deployment manifest, pins, hardware map and digests checked. |
| D | 75–78 | Build, observed boot, application and rollback evidence preserved. |
| E | 79 | Engineering Handover Checklist checked. |

### Technical disposition and next build

Verified the pinned deployment Git blob again (64,250,822 bytes and all 40 manifest checks across 41 files). The verified identity remains the Appendix C approved package. Rechecked §§6.8, 9.2, 9.8–9.10, 10.8–10.9 and 11.9 against the pinned SDK source and existing engineering reports. The 13-case matrix distinguishes FIT-only changes, raw firmware updates, rebuilt FPGA/ROM, and layout changes. An alternate FIT can preserve the approved raw firmware and original default FIT when the recorded FAT-only workflow applies. The documented DTB and overlay exercises remain proposed. A later full card backup does not close the original BOOT-001 independent readback gap. Exact regeneration of the sanitizer derivative and immutable SHA3 v3 FPGA provenance remain unresolved, along with formal cold-boot repeatability. First-shell checks are documented separately from optional APP-001B. Historical application DEMO-001 and tracing DEMO-002 remain linked in D.5 and Appendix E. No fresh SDK build or target test was performed.

The current source ZIP and diff include the five small review corrections above. They cannot be frozen together with the prior PDFs. The last successful build is preserved as a byte-matched snapshot for reference; the corrected candidate is not yet ready for independent final review. Run the same desktop WSL commands recorded above, verify exit zero and both refreshed PDFs, then check the repaginated output before issuing a new frozen package.
