# Proposed manual workflow after migration approval

Prepared and approved on 11 December 2026. The workflow edits were applied in the personal checkout. Living Project Progress synchronization is tracked separately. Preserve the [original Google Docs manual](https://docs.google.com/document/d/1y7LvaQA4BS5AKQLrLw89NFCVX6iHubbwGxih574OSLc/edit?tab=t.7ly03tz81kdi) as the migration baseline.

| File | Proposed location | Change |
| --- | --- | --- |
| `AGENTS.md` | Working practices | Replace the live-manual chapter-mapping instruction with the proposed manual maintenance and handoff wording below. Keep the engineering evidence and dated history rules. |
| `README.md` | Live documentation and Repository layout | Replace the Google Docs manual bullet with a link to `manual/README.md`. Add `manual/` to the repository layout and retain the original Docs link in the migration history. |
| `docs/project-context.md` | Authoritative live sources, Documentation categories and Synchronization protocol | Map GitHub `docs/` to engineering evidence and GitHub `manual/` to the technical manual. Add Living Project Progress's documentation checkpoint and the role descriptions below. |
| `docs/chat-handoff.md` | Start-here links and routine handoff | Link to `manual/README.md` for chapter structure and compilation. Add fields for source commit, changed manual sections, compilation, visual checks and synchronization. Keep the dated snapshot and current engineering and learning statuses. |

## Proposed wording for repository instructions

GitHub `docs/` is the authority for engineering evidence. GitHub `manual/` is the authority for the internship technical manual and its chapter structure. Living Project Progress holds the shared learning, engineering and documentation checkpoints. Link each checkpoint to the relevant GitHub commit and record any newer local evidence with attribution.

ChatGPT Lessons prepares technical content and documentation tasks, citing the relevant engineering evidence and manual section. ChatGPT Reports reviews engineering evidence and documentation and maintains the corresponding checkpoints in Living Project Progress. Codex implements LaTeX updates, compiles the PDF and verifies the result against the applicable sources.

Include relevant manual changes in significant engineering tasks. Update Appendix D when experimental evidence becomes available. Summarize observations with provenance and link the detailed evidence record. Track independent acceptance conditions such as first boot, repeatability and accelerator validation independently.

Each Codex handoff records the starting or reviewed commit, relevant engineering evidence and local paths, changed manual sections, PDF path, compilation and visual checks, and synchronization status. Report pending approval for any unpublished synchronization.
