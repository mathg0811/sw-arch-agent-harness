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
- Allowed direction: `apps` -> `modules` / `adapters` -> `shared` (direct `modules <-> adapters` imports, circular module dependencies, and `apps -> modules/*/_*` imports are prohibited).
- Environment variables (`os.environ`, `os.getenv`): MUST be read only at `apps/` entry points and injected as an immutable `Config`. Direct reads inside `modules/`, `adapters/`, or `shared/` are prohibited.
- External I/O (`sqlite3`, `urllib`, `requests`, `socket`, `subprocess`, file writes, etc.): Allowed ONLY in `adapters/` (and config file loading in `apps/*/config.py`). Direct calls inside `modules/`, `shared/`, or `apps/*/flow.py` are prohibited.
- **Shared function pre-lookup:** Before writing any new utility or computation helper, check `shared/funcs/` first to prevent duplicate implementations.
- **External dependency boundary (4 tiers — keep core small, prefer proven libraries over low-level reimplementation):**
  1. **Contracts / `shared/` / Config:** Stdlib and neutral numeric/data primitives only (`shared/` mechanically restricted to `sys.stdlib_module_names | PROJECT_BASELINE_SHARED_IMPORTS`) — NEVER leak framework/runtime types (`torch`, `cv2`, cloud SDKs, `onnxruntime`). A domain project MAY designate a market-standard data primitive library (e.g., `numpy`, `pyarrow`) as a **Project-Baseline Primitive** ONLY when: (a) rationale and approval are documented in `docs/ARCHITECTURE.md` and an ADR, (b) it is explicitly registered in protected `tests/architecture/_checks.py` (`PROJECT_BASELINE_SHARED_IMPORTS`), and (c) mandatory boundary invariants are specified in `contracts/_shared.md`. Internal compute acceleration (GPU tensors, C++/CUDA, ONNX/TensorRT) remains unrestricted inside `modules/*/_funcs/` and `adapters/`.
  2. **Pure standard compute (`numpy`, `scipy`, pure `cv2` math/image ops):** Use directly inside `modules/*/_funcs/` without pointless adapter wrappers (I/O APIs of the same library, e.g., `cv2.VideoCapture`/`imread`, stay in `adapters/`).
  3. **Single-module-owned heavy frameworks (e.g., `torch` in 1 module):** The module itself is the replacement unit — allowed directly ONLY if unexposed in contracts, isolated via optional extras/packages, and owned by a single module.
  4. **Shared across 2+ modules, stateful runtimes, external I/O, or separate Git apps:** MUST live behind `adapters/` and be injected via `_ports.py`.

## 3. Absolute Prohibitions (Stop Immediately and Report if Required)
1. Unapproved changes to `contracts/*` or any public signature, endpoint, unit, coordinate system, or error code.
2. Uncontracted ad-hoc fallbacks (**not explicitly specified in the contract** — swallowing exceptions and returning `None`/`0`/`""`/`[]`/`{}`), `contextlib.suppress`, or unauthorized `hold-last` workarounds.
3. Deleting existing test assertions, broadening expected exceptions to `pytest.raises(Exception)`, loosening numerical tolerances (`atol`/`rtol`), unauthorized `skip`/`skipif`/`importorskip`, or suppressing complexity/exception rules via `# noqa` / `# ruff: noqa`.
4. Editing files outside the declared allowed paths, bypassing PR/CI or architecture gates, and **agent direct merge of any PR touching protected paths** (canonical list defined in `tests/architecture/check_merge_policy.py` — covering contracts, contract/architecture tests, `conftest.py`, ADRs, agent charters, CI workflows, and `pyproject.toml`).

## 4. Over-Engineering Brakes & Circuit Breaker
- **Minimal-change principle:** Do not add unrequested abstractions, single-use wrappers, or unnecessary option flags.
- **Physical caps:** Under `src/`, single file <= 500 lines, cyclomatic complexity (`C901`) <= 10, branches (`PLR0912`) <= 12, arguments (`PLR0913`) <= 6, statements (`PLR0915`) <= 50. Meaningless numbered split filenames (`part_0.py`, etc.) and duplicate helper functions are prohibited.
  - When a cap is reached, **first resolve it by meaningful responsibility separation within allowed paths (`_funcs/`, etc.)**. If clean separation cannot resolve it, **stop immediately, report**, and propose a Git Issue using `.github/ISSUE_TEMPLATE/architecture_drift.md`.
- **Circuit breaker:** If the same failure remains unresolved after **3 consecutive** fix attempts, stop immediately, report, and propose a Git Issue.

## 5. Pre-Work 4-Line Declaration, New Module Procedure & Drift Handling
- Before modifying code, output the following 4 lines:
  - `Goal:` / `Allowed paths:` / `Contract change:` / `Verification commands:`
- **Two-step new module procedure:** (1) Draft the contract from `contracts/_TEMPLATE.md` and obtain human approval -> (2) Implement `src/<pkg>/modules/<m>/` and `tests/contracts/test_<m>_contract.py`.
- If drift is discovered in an existing out-of-scope file, do not edit it; log it under `DEFER` in `STATE/HANDOFF.md` (if it is a severe contract breach, stop immediately and report).
- **Single source of truth (no rule/doc scatter):** Active rules MUST stay self-contained in `AGENTS.md`, `.agents/`, and `contracts/` — agents MUST NOT need to read ADRs to know active rules. `docs/adr/` records decision rationale only; never duplicate, fork, or scatter active rules into extra notes or ad-hoc documents.
- All repository artifacts (documentation, code comments, commit messages, PR descriptions, and GitHub Issues) MUST be written in concise, accurate technical English. When requesting human approval, also summarize the decision in the user's language in chat.
- Every change MUST pass all gates in `.github/workflows/ci.yml` (`python -m tests.architecture`, `ruff`, `mypy src tests`, `architecture`, `unit`, `contracts`, `integration`, `sil`) and be submitted via PR. **Tiered Merge Policy:** PRs touching protected paths (contracts, gates, charter, CI) MUST be reviewed and merged by a human; standard implementation PRs with zero protected-path changes may be merged by an agent only when `check_merge_policy` returns `AUTO_MERGE_ELIGIBLE` on a clean committed tree, all CI layers PASS, and **`Reviewer Mode A` returns `PASS` in a separate read-only context (the Coder never self-approves)**.
