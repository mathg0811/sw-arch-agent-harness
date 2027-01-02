# Legacy Refactoring & Operational Knowledge Preservation Guide

Use this guide when migrating an existing project into this architecture or recovering a runaway/corrupted codebase.
*(For non-Python / CI-pipeline repositories such as Jenkins Shared Libraries, non-GitHub hosts like Bitbucket/GitLab, or lightweight-model token budgets, see [`docs/POLYGLOT_CI_MIGRATION.md`](POLYGLOT_CI_MIGRATION.md).)*
Core principle: **"Discard polluted structure, but never silently lose a single piece of hard-won operational knowledge — exception handling, retries, thresholds, logging, alerts, and safety behaviors."**

## 1. Choose a Migration Path & Phase R0 Setup
1. **Path A — In-Place Modernization:** When the app's end-to-end runtime flow can still be clearly explained.
   - **Concrete Phase R0 sequence (so CI passes on day 1 without micro edits):**
     1. Place legacy packages inside the single project package under `src/<pkg>/{apps,modules,adapters,shared}/` (or under `src/<pkg>/modules/<legacy_mod>/`; never as a second sibling package under `src/` or at the repository root). If relocating legacy packages breaks imports in external scripts or sibling workspace packages, request human approval to mechanically update only their import paths (zero logic changes) and verify all affected test suites pass.
     2. Add temporary, per-module `[[tool.mypy.overrides]]` (`ignore_errors = true`) and `[tool.ruff.lint.per-file-ignores]` entries in `pyproject.toml` strictly scoped to the legacy module paths (to be deleted per module in Phase R3). When typed callers (`api.py` facades in Phase R2 or typed tests) invoke untyped legacy internals, also add those legacy submodules to `[tool.mypy]` `untyped_calls_exclude = ["<pkg>.modules.<legacy_mod>"]` temporarily until R3 removes the override, and explicitly validate or convert untyped legacy return values in the facade (e.g., `float(...)` or dataclass construction) to satisfy `mypy`'s `no-any-return`.
     3. Fix any non-baselinable violations (`SRC_LAYOUT_ALLOWLIST`, `TEST_INTEGRITY`, `NO_SHADOW_TOOL_CONFIGS`, `NO_UTF8_BOM`), then run `uv run python -m tests.architecture.baseline --generate` once to snapshot pre-existing architecture debt into `tests/architecture/baseline.json`.
     4. Open the R0 PR for human approval (`pyproject.toml` and `tests/architecture/baseline.json` are protected paths).
   - **Ratchet guardrails:** `--generate` refuses to run once `baseline.json` exists. As legacy debt is removed in Phase R3, remove the module's temporary `pyproject.toml` overrides and tighten monotonically via `uv run python -m tests.architecture.baseline --prune` (which deletes `baseline.json` automatically once empty), verifying zero stale entries with `uv run python -m tests.architecture --strict-stale`. If a legacy file must be renamed or split before Phase R3 cleanup, update its `baseline.json` key explicitly in a human-reviewed PR.
2. **Path B — Clean-Room Migration:** When runaway drift is so severe that even the current runtime flow cannot be reliably explained.
   - Separate the **Discovery Session** from the **Implementation Session**. The Discovery Session extracts contract drafts, `STATE/LEGACY_INVENTORY.md`, and I/O samples; the Implementation Session builds the clean target architecture strictly from those three artifacts rather than reading polluted legacy code.

## 2. First Priority: Operational Knowledge Inventory (`STATE/LEGACY_INVENTORY.md`)
Before moving or simplifying any module, write `STATE/LEGACY_INVENTORY.md` cataloging hidden **exception handling, retries, thresholds, safety `hold-last` behaviors, logging, and alerts** with evidence (commits, comments, issues) and classify every entry into four buckets:

| Location (`file:line`) | Behavior Summary | Evidence (Commit / Comment / Issue) | Classification (`keep/change/delete/unknown`) | Target Location (Contract / ADR) |
| :--- | :--- | :--- | :--- | :--- |
| e.g. `src/<pkg>/modules/ctrl/legacy.py:88` | Hold previous sensor value (`hold-last`) for 200ms on packet drop | Commit `a1b2c3` (transient hardware dropout) | `keep` | `contracts/ctrl.md` §5 |

- **`unknown` entries:** NEVER delete unilaterally; batch them and **ask a human**.
- **`keep` entries:** Formally specify them in the new `contracts/<m>.md` under invariants, error semantics, or safety behaviors (a safety `hold-last` explicitly written into a contract is NOT an unauthorized workaround, preventing `Reviewer Mode B` from later mistaking it for ad-hoc patching).
- **`delete` entries:** Remove only after human approval confirms the behavior was pure band-aid clutter.

## 3. Role Division & Phase R2 Contract Lock (Coder vs. Reviewer vs. Human)
- **Coder:** Copies `STATE/_REFACTORING_MILESTONES_TEMPLATE.md` to `STATE/MILESTONES.md` and executes Phase R0 -> R1 -> R2 -> R3 sequentially.
  - **Approved Contract Supersedes Legacy Code (Both Path A & Path B):** Once the new architecture and `contracts/<m>.md` are approved by a human (with all `keep` operational knowledge from `STATE/LEGACY_INVENTORY.md` incorporated), prior legacy contracts, architecture, and implementations become **reference material only — never a source of truth**. Inside approved modules, you do NOT need to preserve polluted legacy code line-by-line; rewrite internals cleanly to satisfy the approved contract and tests.
  - **Continuous Multi-Module Implementation After Contract Lock:** When multiple module contracts are approved together, start with a green Walking Skeleton commit and implement approved modules continuously (**1 gate-passing commit per module** on the feature branch) until an end-to-end runnable draft (`integration` / `sil` green) is ready for PR review — stopping early only if a contract change is unavoidable or the 3-attempt circuit breaker trips.
  - **Phase R2 (Strangler Fig Facade — when migrating incrementally):** When locking contracts ahead of Phase R3 cleanup, create `contracts/<m>.md`, a **thin `src/<pkg>/modules/<m>/api.py` facade delegating to the legacy implementation** (or clean contract-conforming implementation if rebuilding directly), and characterization/contract tests in `tests/contracts/test_<m>_contract.py` marked `@pytest.mark.contract`.
- **Reviewer (Mode B):** Audits each Phase's deliverables (macro boundaries, `STATE/LEGACY_INVENTORY.md` completeness, contract/characterization alignment) and blocks premature micro code edits before the prior Phase is approved.
- **Three mandatory human checkpoints:**
  1. **Contract approval:** Does the contract reflect real domain requirements?
  2. **Resolving `unknown` items:** Is this undocumented field operational experience?
  3. **Milestone verification:** Does it behave properly in the real target environment and match project direction?

## 4. Copy-Paste Kickoff Prompts (Any Legacy Repository)

Use these two standalone prompts when onboarding an existing repository in a fresh agent session (replace `<placeholders>` before sending).

### Prompt 1 — Read-Only Phase R0/R1 Diagnosis (Run First; Zero File Edits)
```text
Audit this repository in READ-ONLY mode using the Phase R0/R1 legacy refactoring criteria from `sw-arch-agent-harness` (`docs/LEGACY_MIGRATION.md` at `<harness_path>`).
Do NOT modify, commit, or push any file in this repository (run any verification only in a disposable copy outside the workspace).

Deliver a concise report with exact `file:line` evidence covering:
1. Codebase inventory: file/line counts, key entry points, existing test status, and external SDK/I/O/env coupling points.
2. Macro runtime flow, 3–7 independent module candidates, and adapter/app/shared layer separation points (`docs/ARCHITECTURE.md` draft).
3. Operational Knowledge Inventory draft (`file:line | behavior | evidence | keep/change/delete/unknown`):
   - Include hidden exception handling, retries, thresholds, safety behaviors (`hold-last`), logging, and alerts.
   - Group every entry without clear rationale under `unknown` as explicit questions for a human.
4. Recommended migration path — Path A (In-Place + Baseline Ratchet) vs. Path B (Clean-Room) — plus R0 blockers (`TEST_INTEGRITY`, monorepo imports, Python version) and 1 recommended pilot module.
```

### Prompt 2 — Phase R0 Harness Adoption + R1 Docs PR (Run After Reviewing Prompt 1)
```text
You are the Coder agent onboarding this repository onto `sw-arch-agent-harness` (reference copy at `<harness_path>`).
Write all repository artifacts in concise, accurate technical English per `AGENTS.md` §5, and summarize decisions/status in the user's language in chat.

[Pre-Approved Human Decisions]
- Base branch: `<base_branch>` (create feature branch `chore/r0-adopt-arch-harness` from `<base_branch>` and target PR to `<base_branch>`; NEVER push to or merge into `<base_branch>`/`main`).
- Execution mode: **Mode 1 (Implement-Only, no polling)** — finish R0 + R1 docs, open PR, watch CI, report, and stop cleanly.
- Migration path: **Path A (In-Place + Baseline Ratchet)**; first pilot module: `<pilot_module>` (do NOT edit business logic or `unknown` thresholds in this R0 PR).
- Approved R0 exceptions (record in `docs/DECISIONS.md`): `<e.g., keep Python >=3.11; allow mechanical import-path-only updates in sibling packages/scripts with zero logic changes>`.

[Exit Criteria]
1. Follow `.agents/coder.md` §0: request least-privilege startup permissions upfront and output the 4-line declaration.
2. Copy harness governance files (`AGENTS.md`, `.agents/`, `contracts/{README.md,_shared.md,_TEMPLATE.md}`, `docs/ARCHITECTURE.md`, `docs/LEGACY_MIGRATION.md`, `docs/adr/0000-template.md`, `STATE/_REFACTORING_MILESTONES_TEMPLATE.md` -> `STATE/MILESTONES.md`, `STATE/HANDOFF.md`, `tests/architecture/`, `tests/*/README.md`, `.github/workflows/ci.yml`, `.github/ISSUE_TEMPLATE/architecture_drift.md`, `.github/pull_request_template.md`) without copying `ROADMAP.md`. Merge required dev dependencies/tool config (`ruff`, `mypy`, `pytest`, `[tool.ruff]`, `[tool.mypy]`, `[tool.pytest.ini_options]`) into `pyproject.toml`. Only omit `sample_*` reference files if migrated tests already populate `tests/{unit,contracts,integration,system/sil}/`; otherwise retain `sample_*` temporarily per `README.md` until the first real module populates all four `ci_pytest` suites.
3. Resolve non-baselinable `TEST_INTEGRITY` issues (layer markers, unauthorized skips) without weakening any existing assertion; keep all existing tests passing.
4. Add temporary per-module `mypy` (`ignore_errors = true`, plus `untyped_calls_exclude` for legacy targets called by typed Phase R2 facades/tests) and `ruff` overrides in `pyproject.toml` (removed per module at R3), then run `python -m tests.architecture.baseline --generate` once.
5. Save the R1 findings into `STATE/LEGACY_INVENTORY.md`, `STATE/MILESTONES.md`, and `docs/DECISIONS.md`.
6. Verify all local gates (`tests.architecture`, `ruff`, `mypy`, pytest suites) pass, open a PR targeting `<base_branch>`, watch remote CI, and report without merging.

[Attach R1 Operational Knowledge Inventory Summary Below]
<paste keep / change / delete / unknown summary from Prompt 1>
```
