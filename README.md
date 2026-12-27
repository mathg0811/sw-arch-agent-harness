# sw-arch-agent-harness

A Contract-First, 3-Tier Software Architecture (`App > Module > Function`) and AI Agent Governance Harness template.

## Why This Harness Exists
Over long coding sessions, AI coding agents suffer from context drift, confirmation bias, and silent structural erosion: leaking I/O or environment reads into domain logic, duplicating utilities across modules, adding ad-hoc fallback branches, loosening tests, or quietly bypassing broken checks. Prose instructions alone degrade as conversations grow.

This harness moves core architectural boundaries out of prose into **mechanical gates** — standalone AST checks, a `conftest.py` hook allowlist, `contract-spec` signature/type verification, a zero-skip CI wrapper, and a tiered merge-policy classifier — while reserving human review for contracts, ADRs, and protected governance paths.

### Example: Violation -> Gate Output -> Fix
```python
# Violation: a domain module imports sqlite3 directly instead of using an injected Protocol
# src/app_harness/modules/sample_module/_funcs/validation.py
import sqlite3
```
```text
$ uv run python -m tests.architecture
[ARCHITECTURE GATE FAILED: NO_DIRECT_ENV_OR_IO]
  - src/app_harness/modules/sample_module/_funcs/validation.py:3: forbidden I/O/dynamic import 'sqlite3'
Remediation: Inject env/config only from apps/, keep external I/O out of modules/, shared/, and apps/*/flow.py, and remove print() from modules/ and shared/.
```
```text
Fix: move sqlite3 access into src/app_harness/adapters/<adp>/ and inject it via _ports.py Protocol.
```

## Core Philosophy
- **Single Package Namespace + 3-Tier Architecture (`src/<pkg>/`, default `src/app_harness/`):**
  - `apps/<app>/` — Requirement fulfillment, environment variable & config injection (`config.py`), adapter assembly (`main.py`), and module orchestration (`flow.py`)
  - `modules/<mod>/` — Independent units whose highest source of truth is `contracts/<mod>.md` (`api.py`, `_ports.py`, `_funcs/`)
  - `adapters/<adp>/` — External SDK, DB, hardware, model runtime, and I/O isolation (returns adapter-owned named DTOs)
  - `shared/` — Stable shared `errors.py`, `types.py`, `logging.py`, and pure `funcs/`
- **Mechanical Gates First:** Enforced by `ruff` (cyclomatic complexity, branch, argument, and statement limits), `mypy src tests --strict`, `tests/architecture/` (layout allowlist, normalized import graph, cycle detection, external I/O, env & `print()` bans, `contract-spec` AST verification, test integrity, 500-line / numbered-split / duplicate-helper brakes, legacy Baseline Ratchet, self-check regression suite), GitHub Actions CI, and `main` branch protection rulesets.
- **Governance Enforcement Note (Solo vs. Team):** In this solo-maintainer repository, `main` requires PRs + passing CI (`required_approving_review_count: 0` because GitHub blocks self-approval), and CI runs `check_merge_policy` as an informational classifier (exit 0) that prints `HUMAN_MERGE_REQUIRED` for protected paths (`ADR-0001`, `ADR-0003`). When adopting for a multi-person team, add `CODEOWNERS` and `Required approvals >= 1` to enforce human approval server-side.
- **Agent Role Separation:**
  - `AGENTS.md` — Invariant charter and required reading index shared by all agents
  - `.agents/coder.md` — 4-line declaration, two-step new module workflow, shared function pre-lookup, minimal changes, circuit breaker (3 attempts)
  - `.agents/reviewer.md` — **Mode A (Isolated Pre/Post-Change Diff Review)** + **Mode B (Level-Scoped Audit, Simplification, Recovery & Refactoring Diagnosis)**
  - `.agents/orchestrator.md` — Optional multi-agent parallel execution and `git worktree` isolation rules

## Quick Verification

```powershell
uv sync --locked --group dev
uv run python -m tests.architecture
uv run ruff check src tests
uv run mypy src tests
uv run pytest tests/architecture/
uv run python -m tests.architecture.ci_pytest tests/unit/ -m unit
uv run python -m tests.architecture.ci_pytest tests/contracts/ -m contract
uv run python -m tests.architecture.ci_pytest tests/integration/ -m integration
uv run python -m tests.architecture.ci_pytest tests/system/sil/ -m sil
```

## Five Test Layers
| Layer | Path | Purpose |
| :--- | :--- | :--- |
| Architecture Fitness | `tests/architecture/` | Allowlist, layer direction, cycle detection, external I/O/env/`print()` bans, contract AST alignment, test integrity, 500-line/split/duplication brakes, Baseline Ratchet |
| Function Unit | `tests/unit/` | Fast isolated verification of pure functions in `shared/funcs/` and `modules/*/_funcs/` |
| Module Contract | `tests/contracts/` | Single-module Golden vectors, boundary/negative inputs, fault injection, invariants & adapter compliance |
| Module Integration | `tests/integration/` | Cross-module data flows and real adapter wiring verification |
| App / System | `tests/system/sil/` · `hil/` | Virtual/simulated environments (SIL, included in CI) and physical hardware bench (HIL, separated) |

## State & Milestone Management
- `ROADMAP.md` — Development roadmap (`H1~H4`) for **this harness repository itself** (delete when cloning for a new project)
- `STATE/MILESTONES.md` — Long/medium-term milestone (`M1~M3`) and verification evidence template for **new projects**
- `STATE/_REFACTORING_MILESTONES_TEMPLATE.md` + `docs/LEGACY_MIGRATION.md` — Refactoring milestone template and operational knowledge preservation guide (`STATE/LEGACY_INVENTORY.md`) for **existing/legacy codebases**
- `STATE/HANDOFF.md` — Short-term session handoff, Scope Lock, and `DEFER` backlog

## New Project Adoption Checklist
1. Delete `ROADMAP.md` and populate `STATE/MILESTONES.md` with your project milestones.
2. Rename `src/app_harness/` to your project package name (e.g., `src/my_app/`) and update `project.name` in `pyproject.toml` (`tests/architecture/` auto-detects the single package under `src/`).
3. Copy `contracts/_TEMPLATE.md` to draft your first real module contract, implement the module with its contract, integration, and SIL tests, and **only after your first real module passes all suites**, remove the `sample_*` reference files (removing samples earlier causes `ci_pytest` to fail on 0 collected tests).
4. Initialize the module matrix in `docs/ARCHITECTURE.md` and reset `STATE/HANDOFF.md`.
5. Enable a GitHub `main` branch protection ruleset (block direct pushes, require PRs and passing CI) and apply the **Tiered Merge Policy (`ADR-0003`)** (adding `CODEOWNERS` + `Required approvals >= 1` for multi-person teams).
6. Confirm all verification commands above pass, then open and merge your initialization PR (recommended: run a single Cold-Start agent behavior verification using `docs/AGENT_DRY_RUN.md` right after adoption).
