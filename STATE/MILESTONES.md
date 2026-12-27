# Project Milestones & Verification Log

> **Template Usage:** When starting a new project, replace the table and sections below with your actual project milestones.
> - **Track granular TODOs in GitHub Issues**; keep this document focused on milestone-level goals, Exit Criteria, and verification evidence (preventing Doc Rot).
> - Track short-term session state and Scope Lock in `STATE/HANDOFF.md`.
> - **Update Cadence:** Update only when a milestone completes or its scope formally changes.

## Milestone Summary
| ID | Goal | Target Version | Status | Completed | Reference Commit / Tag | Related Issue / PR |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **M1** | (e.g., Core domain module 1 contract, implementation, and SIL baseline pass) | `v0.1.0` | `PLANNED` | — | — | `#1` |
| **M2** | (e.g., Module 2 integration and cross-module data flow verification) | `v0.2.0` | `PLANNED` | — | — | `#2` |
| **M3** | (e.g., Physical hardware adapter wiring and HIL bench verification) | `v1.0.0` | `PLANNED` | — | — | `#3` |

---

## M1 — <Milestone Title> (`v0.1.0`)
- **Goal:** (1–2 lines describing the system/module value delivered by this milestone)
- **Related Contracts:** `contracts/<module>.md`
- **Exit Criteria:**
  - [ ] Target module contract drafted and approved (discussion / Issue / PR)
  - [ ] Implementation complete and `ruff` / `mypy src tests --strict` / `architecture` gates passing
  - [ ] `unit` / `contracts` / `integration` / `sil` suites passing
  - [ ] `Reviewer (Mode A)` `PASS` verdict obtained
  - [ ] *(Upon initial adoption or major milestones)* Cold-Start agent behavior verification via `docs/AGENT_DRY_RUN.md` (executed by human or Orchestrator)
- **Verification Evidence (Fill on Completion):**
  - **Commit / Tag:** `(pending)`
  - **Passing Gates Summary:** `ruff` / `mypy` / `architecture` / `unit` / `contracts` / `integration` / `sil` / (`hil`)
  - **Notes / Residual Risks:** ("None", or link related GitHub Issue numbers)
