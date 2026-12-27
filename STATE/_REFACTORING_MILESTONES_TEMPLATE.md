# Refactoring Milestones Template (Existing / Runaway Codebase)

> Copy this file to `STATE/MILESTONES.md` when refactoring an existing project into this architecture.
> Follow `docs/LEGACY_MIGRATION.md` for full rules and the operational knowledge inventory format.
> **Top-Down Lock:** Do NOT begin micro code cleanup (300-line splits, helper refactoring, etc.) for a Phase until the preceding Phase is approved by a human.

## Milestone Summary
| Phase | Goal | Status | Completed | Reference Commit / PR | Related Issue |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **R0** | Finalize migration path (Path A: In-Place Modernization vs. Path B: Clean-Room Migration) | `PLANNED` | — | — | — |
| **R1** | Produce macro flow & module boundary map (`docs/ARCHITECTURE.md`) + operational knowledge inventory (`keep/change/delete/unknown`) with all `unknown` items answered by human | `PLANNED` | — | — | — |
| **R2** | Lock Characterization Tests + `contracts/<m>.md` one core module at a time (incorporating all `keep` operational knowledge) | `PLANNED` | — | — | — |
| **R3** | Migrate/clean internals strictly inside contract-locked modules (`_funcs/`, `shared/funcs/`, adapter isolation, integration & SIL verification) | `PLANNED` | — | — | — |

---

## R0 — Path Selection & Investigation Scope Lock
- **Exit Criteria:**
  - [ ] Assess whether end-to-end app runtime flow is explainable -> select Path A (In-Place) or Path B (separated Discovery/Implementation sessions)
  - [ ] (If Path A) Fix any non-baselinable violations (`TEST_INTEGRITY`, `NO_SHADOW_TOOL_CONFIGS`, `NO_UTF8_BOM`), run `uv run python -m tests.architecture.baseline --generate`, and obtain human PR approval for `tests/architecture/baseline.json`

## R1 — Macro Boundary Map & Operational Knowledge Preservation (NO Micro Code Edits)
- **Coder executes / Reviewer Mode B audits / Human approves:**
  - [ ] Identify app entry points, full sequence flow, 3–7 independent module candidates, and adapter (external I/O, SDK, model) boundaries -> draft `docs/ARCHITECTURE.md`
  - [ ] Catalog target module exception handling, retries, thresholds, safety behaviors, logs, and alerts with evidence (`keep / change / delete / unknown`)
  - [ ] **Obtain human answers for 100% of `unknown` items** (arbitrary deletion prohibited)
  - [ ] Finalize migration priority order (ranked by churn frequency and blast radius)

## R2 — Characterization Tests & Contract Lock One Module at a Time (Repeat per Module)
- **Target module:** `<module_name>`
- **Exit Criteria:**
  - [ ] Capture Characterization Tests based on current production input/output snapshots
  - [ ] Draft and obtain human approval for `contracts/<module_name>.md` incorporating all R1 `keep` operational knowledge (exceptions, thresholds, safety behaviors, logging/alert boundaries)

## R3 — Implement/Migrate Contract-Locked Module & Verify (Repeat per Module)
- **Exit Criteria:**
  - [ ] (If Path B) Implement in a clean session using only the contract, operational knowledge inventory, and I/O samples — not legacy source files
  - [ ] Wire Walking Skeleton (`mypy src tests`) -> implement -> pass all gates (`architecture`, `ruff`, `mypy`, `unit`, `contracts`, `integration`, `sil`)
  - [ ] (If Path A with `baseline.json`) Run `uv run python -m tests.architecture.baseline --prune` to lock in removed legacy debt (verify zero stale entries via `uv run python -m tests.architecture --strict-stale`; `baseline.json` is deleted automatically when empty)
  - [ ] Obtain `Reviewer Mode A` `PASS` and human verification of real-world behavior and direction
