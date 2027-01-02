# AGENTS.md

Invariant rules that every AI agent MUST follow regardless of session length or model changes.

## 0. Required Reading Index by Task
- Implementation & debugging: `.agents/coder.md` + target `contracts/<mod>.md` + `STATE/HANDOFF.md`
- Review, scoped/full audit & recovery: `.agents/reviewer.md` (Mode A / Mode B)
- Parallel multi-agent execution: `.agents/orchestrator.md` (unused for single-agent sequential work)
- Architecture & test standards: `docs/ARCHITECTURE.md`, `tests/<layer>/README.md`, `STATE/MILESTONES.md`
- Legacy refactoring & operational knowledge preservation: `docs/LEGACY_MIGRATION.md`, `STATE/_REFACTORING_MILESTONES_TEMPLATE.md`

## 1. Three-Tier Layer Principle (Single Package `src/<pkg>/` + Flat 1-Level Contracts)
Only a single project package directory (`src/<pkg>/`, currently `src/app_harness/`) is allowed under `src/`, and only the four layers below are allowed inside it:
- `apps/<app>/`: [App] Requirement fulfillment, **the sole boundary for environment variable and configuration loading**, adapter assembly (`main.py`), and module orchestration (`flow.py`). Domain computation is prohibited.
- `modules/<mod>/`: [Module] Independent unit whose highest source of truth is `contracts/<mod>.md`.
  - `api.py`: Public entry point (mechanically verified 1:1 against the contract's `contract-spec` block). `__init__.py` MUST re-export only contracted symbols via `__all__`.
  - `_funcs/`: Module-private internal functions (MUST NOT be imported by apps or other modules).
  - `_ports.py`: Structural `Protocol` definitions required from external adapters (when needed).
- `adapters/<adp>/`: Isolates external SDKs, DBs, hardware, model runtimes, and file/network I/O. Provides its own named output DTOs.
- `shared/`: [Shared] Pure `errors.py`, `types.py`, `logging.py`, and `funcs/`. Domain policy and external I/O are prohibited.
- Submodule contracts are prohibited.

## 2. Dependency & Duplication Prevention Rules
- **Layer direction, env & I/O (gate-enforced):** `apps` -> `modules` / `adapters` -> `shared`; read env vars only in `apps/`; restrict external I/O to `adapters/` (and config file loading in `apps/*/config.py`). Check `shared/funcs/` before adding helpers.
- **External dependency boundary (by role, not consumer count):**
  - **Pure in-memory compute (`numpy`, `scipy`, pure `cv2` math, `torch` training/eval ops):** Place inside `modules/*/_funcs/` regardless of consumer count. Keep shared model definitions (e.g., training + evaluation) in **one module** with separate public functions; put general-purpose third-party compute helpers in `shared/funcs/` only via `[tool.arch_harness] shared_compute_libraries`.
  - **External I/O, side effects, hardware, replaceable stateful runtimes/inference sessions, or separate Git apps:** Isolate behind `adapters/` and inject via `_ports.py` (e.g., checkpoint/dataset loaders, `cv2.VideoCapture`/`imread`, `onnxruntime`/TensorRT sessions).
  - **Boundary types (`contracts/`, `shared/`, `api.py`, `_ports.py`, `__init__.py`, config):** Stdlib and neutral primitives only by default (`[tool.arch_harness] boundary_primitives` opt-in procedure in `contracts/_shared.md` §1).

## 3. Absolute Prohibitions (Stop Immediately and Report if Required)
1. Unapproved changes to `contracts/*` or any public signature, endpoint, unit, coordinate system, or error code.
2. Uncontracted ad-hoc fallbacks (**not explicitly specified in the contract** — swallowing exceptions and returning `None`/`0`/`""`/`[]`/`{}`), `contextlib.suppress`, or unauthorized `hold-last` workarounds.
3. Deleting existing test assertions, broadening expected exceptions to `pytest.raises(Exception)`, loosening numerical tolerances (`atol`/`rtol`), unauthorized `skip`/`skipif`/`importorskip`, or suppressing complexity/exception rules via `# noqa` / `# ruff: noqa`.
4. Editing files outside the declared allowed paths, bypassing PR/CI or architecture gates, and **agent direct merge of any PR touching protected paths** (canonical list defined in `tests/architecture/check_merge_policy.py` — covering contracts, `shared/{types,errors}.py`, contract/architecture tests, `conftest.py`, ADRs, agent charters, CI workflows, and `pyproject.toml`).

## 4. Over-Engineering Brakes & Circuit Breaker
- **Minimal-change principle:** Do not add unrequested abstractions, single-use wrappers, or unnecessary option flags.
- **Physical caps (gate-enforced):** Under `src/`, file <= 500 lines, `C901<=10`, `PLR0912<=12`, `PLR0913<=6`, `PLR0915<=50`; no numbered split filenames or duplicate helpers. Resolve via clean `_funcs/` separation first; if impossible, stop and propose `.github/ISSUE_TEMPLATE/architecture_drift.md`.
- **Circuit breaker:** If the same failure remains unresolved after **3 consecutive** fix attempts, stop immediately, report, and propose a Git Issue.

## 5. Pre-Work 4-Line Declaration, New Module Procedure & Drift Handling
- Before modifying code, output the following 4 lines:
  - `Goal:` / `Allowed paths:` / `Contract change:` / `Verification commands:`
- **Two-step new module procedure:** (1) Draft the contract from `contracts/_TEMPLATE.md` and obtain human approval -> (2) Implement `src/<pkg>/modules/<m>/` and `tests/contracts/test_<m>_contract.py`.
- If drift is discovered in an existing out-of-scope file, do not edit it; log it under `DEFER` in `STATE/HANDOFF.md` (if it is a severe contract breach, stop immediately and report).
- **Single source of truth (no rule/doc scatter):** Active rules MUST stay self-contained in `AGENTS.md`, `.agents/`, and `contracts/` — agents MUST NOT need to read ADRs to know active rules. `docs/adr/` records decision rationale only; never duplicate, fork, or scatter active rules into extra notes or ad-hoc documents.
- All repository artifacts (documentation, code comments, commit messages, PR descriptions, and GitHub Issues) MUST be written in concise, accurate technical English. When requesting human approval, also summarize the decision in the user's language in chat.
- Every change MUST pass all gates in `.github/workflows/ci.yml` (`python -m tests.architecture`, `ruff`, `mypy src tests`, `architecture`, `unit`, `contracts`, `integration`, `sil`) and be submitted via PR. **Tiered Merge Policy:** PRs touching protected paths (contracts, gates, charter, CI) MUST be reviewed and merged by a human; standard implementation PRs with zero protected-path changes may be merged by an agent only when `check_merge_policy` returns `AUTO_MERGE_ELIGIBLE` on a clean committed tree, all CI layers PASS, and **`Reviewer Mode A` returns `PASS` in a separate read-only context (the Coder never self-approves)**.
