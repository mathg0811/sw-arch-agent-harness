# Refactoring Milestones Template (Existing / Runaway Codebase)

> Copy this file to `STATE/MILESTONES.md` when refactoring an existing project into this architecture.
> Follow `docs/LEGACY_MIGRATION.md` for full rules and the `STATE/LEGACY_INVENTORY.md` format.
> **Top-Down Lock:** Do NOT begin micro code cleanup (500-line splits, helper refactoring, etc.) for a Phase until the preceding Phase is approved by a human.

## Milestone Summary
| Phase | Goal | Status | Completed | Reference Commit / PR | Related Issue |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **R0** | Finalize migration path (Path A: In-Place Modernization vs. Path B: Clean-Room Migration) and establish green CI baseline | `PLANNED` | — | — | — |
| **R1** | Produce macro flow & module boundary map (`docs/ARCHITECTURE.md`) + `STATE/LEGACY_INVENTORY.md` (`keep/change/delete/unknown`) with all `unknown` items answered by human | `PLANNED` | — | — | — |
| **R2** | Lock `contracts/<m>.md` + thin delegating `api.py` facade + characterization tests (`tests/contracts/test_<m>_contract.py`, `@pytest.mark.contract`) one module at a time | `PLANNED` | — | — | — |
| **R3** | Migrate/clean internals strictly inside contract-locked modules, remove temporary `pyproject.toml` overrides, and prune `baseline.json` | `PLANNED` | — | — | — |

---

## R0 — Path Selection & Investigation Scope Lock
- **Exit Criteria:**
  - [ ] Assess whether end-to-end app runtime flow is explainable -> select Path A (In-Place) or Path B (separated Discovery/Implementation sessions)
  - [ ] (If Path A) Place legacy code inside `src/<pkg>/modules/<legacy_mod>/`, add temporary per-module `mypy` (`ignore_errors = true` + `untyped_calls_exclude` for legacy targets called by Phase R2 typed facades) and `ruff` overrides in `pyproject.toml`, fix non-baselinable violations (`SRC_LAYOUT_ALLOWLIST`, `TEST_INTEGRITY`, `NO_SHADOW_TOOL_CONFIGS`, `NO_UTF8_BOM`), run `uv run python -m tests.architecture.baseline --generate`, and obtain human PR approval with all CI gates green

## R1 — Macro Boundary Map & Operational Knowledge Preservation (NO Micro Code Edits)
- **Coder executes / Reviewer Mode B audits / Human approves:**
  - [ ] Identify app entry points, full sequence flow, 3–7 independent module candidates, and adapter (external I/O, SDK, model) boundaries -> draft `docs/ARCHITECTURE.md`
  - [ ] Write `STATE/LEGACY_INVENTORY.md` cataloging target module exception handling, retries, thresholds, safety behaviors, logs, and alerts with evidence (`keep / change / delete / unknown`)
  - [ ] **Obtain human answers for 100% of `unknown` items** (arbitrary deletion prohibited)
  - [ ] Finalize migration priority order (ranked by churn frequency and blast radius)

## R2 — Characterization Tests & Contract Lock One Module at a Time (Repeat per Module)
- **Target module:** `<module_name>`
- **Exit Criteria:**
  - [ ] Draft and obtain human approval for `contracts/<module_name>.md` incorporating all R1 `keep` operational knowledge (exceptions, thresholds, safety behaviors, logging/alert boundaries)
  - [ ] Implement a thin `src/<pkg>/modules/<module_name>/api.py` + `__init__.py` facade delegating to the legacy implementation (Strangler Fig)
  - [ ] Capture Characterization Tests based on production input/output snapshots in `tests/contracts/test_<module_name>_contract.py` (`@pytest.mark.contract`) with all CI gates passing

## R3 — Implement/Migrate Contract-Locked Module & Verify (Repeat per Module)
- **Exit Criteria:**
  - [ ] (If Path B) Implement in a clean session using only the contract, `STATE/LEGACY_INVENTORY.md`, and I/O samples — not legacy source files
  - [ ] Wire Walking Skeleton (`mypy src tests`) -> implement cleanly -> remove this module's temporary `pyproject.toml` `mypy`/`ruff` overrides -> pass all gates (`architecture`, `ruff`, `mypy`, `unit`, `contracts`, `integration`, `sil`)
  - [ ] (If Path A with `baseline.json`) Run `uv run python -m tests.architecture.baseline --prune` to lock in removed legacy debt (verify zero stale entries via `uv run python -m tests.architecture --strict-stale`; `baseline.json` is deleted automatically when empty)
  - [ ] Obtain isolated `Reviewer Mode A` `PASS` and human verification of real-world behavior and direction
