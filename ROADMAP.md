# Harness Roadmap (`sw-arch-agent-harness`)

This document tracks development and verification milestones for **the harness template repository itself (`sw-arch-agent-harness`)**.
To avoid confusion with project milestones (`M1`, `M2`, ...) in `STATE/MILESTONES.md`, harness milestones use **`H1`, `H2`, ...**.
> When cloning this repository to start a **new production project**, delete this `ROADMAP.md` and record your project milestones in `STATE/MILESTONES.md`.

## Milestone Summary
| ID | Goal | Target Version | Status | Completed | Reference Commit / PR |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **H1** | 3-tier architecture + flat contracts + 5 test layers + standalone architecture gates + Reviewer Mode A/B + Pre-Mortem hardening + Dry-Run guide + tiered merge policy + legacy operational knowledge preservation baseline (`ADR-0001`~`0003`) | `v0.1.6` | **DONE** | 2026-12-26 | `v0.1.0` + PR #1, #3, #4, #5, #6, #9, #10 |
| **H2** | Runtime & operational architecture baseline (`AppConfig` Fail-Fast loading/validation, lightweight structured JSON logging default option, `print()` ban in `modules`/`shared`, level-scoped `Reviewer Mode B`) | `v0.2.0` | **DONE** | 2026-12-27 | PR #11 |
| **H4** | Incremental migration pattern for large legacy repositories (Baseline Ratchet allowlist + `baseline.json` protected-path anti-abuse guard, Cold-Start refactoring workflow) — completes the general-purpose template (`v0.3.1` pilot-readiness hardening: PR #30, #33, #36) | `v0.3.1` | **DONE** | 2027-01-02 | PR #16, #20–#26, #30, #33, #36 |
| **H3** | AI inference model pipeline contracts, adapter isolation & verification strategy (tensor/version schemas, nondeterminism, tolerances, model hash pinning, latency/memory budgets) — AI/Vision specialization | `v0.4.0` | **PLANNED** | — | — |

---

## H1 — 3-Tier Architecture & AI Agent Harness Initial Baseline (`v0.1.0` -> `v0.1.6`) — DONE
- **Key Deliverables:**
  - `H1.0` (`add227b`, `v0.1.0`): 3-tier architecture, flat contracts, 5 test layers, Reviewer Mode A/B, and GitHub Actions CI.
  - `H1.6` (`b68e812`, PR #1): `src/app_harness/` single namespace, adapter-owned DTO + structural `Protocol`, allowlist/import normalization/contract AST checks + `ADR-0001`.
  - `H1.7` (`6bbe610`, PR #3): pytest-independent runner (`python -m tests.architecture`), CI zero-skip enforcement (`ci_pytest`), 3 false-positive fixes, contract simplification/pruning & Top-Down 3-phase refactoring lock + `ADR-0002`.
  - `H1.8` (`6ecaeb5`, PR #4): Documentation deduplication & consistency cleanup + 5 Pre-Mortem safeguards (`.gitattributes`, PR template, `_shared.md` semantic/schema conventions, `--durations=5`).
  - `H1.9` (`8ad1f6d`, PR #5): Walking Skeleton & Atomic PR contract propagation rules and `docs/AGENT_DRY_RUN.md`.
  - `H1.10` (`1faf031`, PR #6): Tiered merge policy (`ADR-0003`), `conftest.py` hook allowlist, shared dataclass lookup in `shared/types.py`, Dry-Run link separation from `AGENTS.md`.
  - `H1.11` (PR #9, Issues #7 & #8): Shadow tool config blocker (`NO_SHADOW_TOOL_CONFIGS`), `contract-spec` `param_types` AST verification, expanded protected paths (`**/conftest.py`, `docs/adr/**`) + `check_merge_policy` mechanical checker, `docs/LEGACY_MIGRATION.md` + `STATE/_REFACTORING_MILESTONES_TEMPLATE.md`, Reviewer Mode A allowed-path input check.
  - `H1.12` (PR #10): Silent markdown heading deletion detector (`removed-doc-heading`) in `check_merge_policy`, post-PR CI watch & bounded self-repair loop in `.agents/coder.md` and `.agents/orchestrator.md`.
- **Transition:** Concluded theoretical re-audit loops and transitioned to real-world adoption (`docs/AGENT_DRY_RUN.md`) and **H2 (Runtime & Operational Architecture)**.

## H2 — Runtime & Operational Architecture (`v0.2.0`) — DONE
- **Exit Criteria:**
  - [x] `apps/sample_app/config.py` single immutable `AppConfig` loading, `schema_version` validation, Fail-Fast standard pattern, and unit tests (`tests/unit/test_app_config.py`)
  - [x] `shared/logging.py` lightweight structured JSON logging default option (`apps/` & `adapters/` boundary events, open to external sink adapters) and `print()` ban gate in `modules/` & `shared/`
  - [x] Refined `Reviewer Mode B` to task-level scoped auditing (intentionally omitting rigid resource-teardown boilerplate to avoid language-specific premature over-engineering)

## H4 — Incremental Migration Pattern for Large Legacy Repositories (`v0.3.0`, General-Purpose Template Completion) — DONE
- **Exit Criteria:**
  - [x] Operational knowledge preservation guide (`docs/LEGACY_MIGRATION.md`) and dedicated refactoring milestone template (`STATE/_REFACTORING_MILESTONES_TEMPLATE.md`) completed in H1.11 and wired to Baseline Ratchet CLI in H4
  - [x] Baseline Ratchet allowlist (`tests/architecture/_baseline.py`, `baseline.py`) freezing legacy violations with OS-independent fingerprints, `max_lines` ceilings, `NON_BASELINABLE_GATES` enforcement (`SRC_LAYOUT_ALLOWLIST`, `TEST_INTEGRITY`, `NO_SHADOW_TOOL_CONFIGS`, `NO_UTF8_BOM`), `--generate`/`--prune`/`--strict-stale`, and `tests/architecture/baseline.json` protected-path coverage
  - [x] Automated end-to-end ratchet, Cold-Start workflow & anti-abuse regression tests (`tests/architecture/test_gate_self_checks.py`) and Cold-Start Coder workflow alignment across `.agents/coder.md`, `.agents/reviewer.md`, `docs/LEGACY_MIGRATION.md`, and `STATE/_REFACTORING_MILESTONES_TEMPLATE.md` (Issues #17–#19)
  - [x] `v0.3.1` pilot-readiness hardening (2027-01-02): legacy R2/CP949 & `.worktrees/` fixes, proactive polyglot guide, role-based dependency boundaries, `[tool.arch_harness]` config (`boundary_primitives`, `shared_compute_libraries`), domain-neutral zero-copy interchange principle, wording-independent baseline schema v2 with order-invariant cyclic edges, and verifiable whole-invariant self-check evidence (`ADR-0004`, `ADR-0005`, PR #30, #33, #36)

## H3 — AI Inference Model Pipeline Contracts & Verification (`v0.4.0`, AI/Vision Specialization) — PLANNED
- **Exit Criteria:**
  - [ ] Model runtime adapter isolation and contract template covering model version, weight hash pinning, and tensor/numerical I/O conventions
  - [ ] Verification templates for nondeterminism, numerical tolerances (`atol`/`rtol`), latency/memory budgets, and golden dataset regression
