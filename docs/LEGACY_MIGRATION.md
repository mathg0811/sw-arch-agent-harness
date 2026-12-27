# Legacy Refactoring & Operational Knowledge Preservation Guide

Use this guide when migrating an existing project into this architecture or recovering a runaway/corrupted codebase.
Core principle: **"Discard polluted structure, but never silently lose a single piece of hard-won operational knowledge — exception handling, retries, thresholds, logging, alerts, and safety behaviors."**

## 1. Choose a Migration Path (Phase R0)
1. **Path A — In-Place Modernization:** When the app's end-to-end runtime flow can still be clearly explained.
   - Prerequisite: Freeze pre-existing legacy violations once in Phase R0 using the Baseline Ratchet (`uv run python -m tests.architecture.baseline --generate`), submit `tests/architecture/baseline.json` via PR for human approval, and migrate one module at a time.
   - Guardrails: `TEST_INTEGRITY`, `NO_SHADOW_TOOL_CONFIGS`, and `NO_UTF8_BOM` are non-baselinable and MUST be fixed before generating a baseline. NEVER re-run `--generate` to hide new violations; as legacy debt is removed in Phase R3, tighten monotonically via `uv run python -m tests.architecture.baseline --prune` (which deletes `baseline.json` automatically once empty) and verify zero stale entries with `uv run python -m tests.architecture --strict-stale`.
2. **Path B — Clean-Room Migration:** When runaway drift is so severe that even the current runtime flow cannot be reliably explained.
   - Separate the **Discovery Session** from the **Implementation Session**. The Discovery Session extracts contract drafts, the operational knowledge inventory, and I/O samples; the Implementation Session builds the clean target architecture strictly from those three artifacts rather than reading polluted legacy code.

## 2. First Priority: Operational Knowledge Inventory
Before moving or simplifying any module, catalog hidden **exception handling, retries, thresholds, safety `hold-last` behaviors, logging, and alerts** with evidence (commits, comments, issues) and classify every entry into four buckets:

| Location (`file:line`) | Behavior Summary | Evidence (Commit / Comment / Issue) | Classification (`keep/change/delete/unknown`) | Target Location (Contract / ADR) |
| :--- | :--- | :--- | :--- | :--- |
| e.g. `legacy/ctrl.py:88` | Hold previous sensor value (`hold-last`) for 200ms on packet drop | Commit `a1b2c3` (transient hardware dropout) | `keep` | `contracts/ctrl.md` §5 |

- **`unknown` entries:** NEVER delete unilaterally; batch them and **ask a human**.
- **`keep` entries:** Formally specify them in the new `contracts/<m>.md` under invariants, error semantics, or safety behaviors (a safety `hold-last` explicitly written into a contract is NOT an unauthorized workaround, preventing `Reviewer Mode B` from later mistaking it for ad-hoc patching).
- **`delete` entries:** Remove only after human approval confirms the behavior was pure band-aid clutter.

## 3. Role Division (Coder vs. Reviewer vs. Human)
- **Coder:** Copies `STATE/_REFACTORING_MILESTONES_TEMPLATE.md` to `STATE/MILESTONES.md` and executes Phase R0 -> R1 -> R2 -> R3 sequentially (discovery, operational knowledge extraction, contract drafts, characterization tests, migration).
- **Reviewer (Mode B):** Audits each Phase's deliverables (macro boundaries, inventory completeness, contract/characterization alignment) and blocks premature micro code edits before the prior Phase is approved.
- **Three mandatory human checkpoints:**
  1. **Contract approval:** Does the contract reflect real domain requirements?
  2. **Resolving `unknown` items:** Is this undocumented field operational experience?
  3. **Milestone verification:** Does it behave properly in the real target environment and match project direction?
