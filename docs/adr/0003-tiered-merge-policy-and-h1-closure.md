# ADR-0003: Tiered Merge Policy, conftest Hook Allowlist, and H1 Baseline Closure

- **Date:** `2026-12-26`
- **Status:** Accepted
- **Scope:** `governance` | `tests/architecture` | `agents`

## 1. Context
- The core purpose of building contracts, architecture gates, and 5 test layers is to let **humans focus on contracts and governance rather than manually reading every line of implementation code**. Requiring manual human merges for every routine implementation PR undermines automation value.
- Conversely, allowing an agent to modify contracts (`contracts/*`), gates (`tests/architecture/*`, `tests/contracts/*`), CI (`.github/*`), or charters (`AGENTS.md`, `.agents/*`, `pyproject.toml`) and merge its own PR invalidates the entire control system.
- A third Red-Team audit identified a `pytest_pyfunc_call` hook bypass in `conftest.py`, exposure of the Dry-Run grading rubric link in `AGENTS.md`, missing shared dataclass lookup in `shared/types.py`, and lingering "pending PR merge" wording in `ROADMAP.md` and `STATE/HANDOFF.md`.

## 2. Decision
1. **Tiered Merge Policy:**
   - **Protected-Path PRs** (modifying even 1 line under `contracts/**`, `tests/contracts/**`, `tests/architecture/**`, `**/conftest.py`, `docs/adr/**`, `AGENTS.md`, `.agents/**`, `.github/**`, or `pyproject.toml`): **MUST be reviewed and merged directly by a human.**
   - **Standard Implementation PRs** (**zero** protected-path changes + all CI gates PASS + `Reviewer Mode A` `PASS`): **Agent merge (or Auto-Merge) is permitted.**
   - Protected-path status is determined mechanically via `python -m tests.architecture.check_merge_policy` rather than agent self-reporting, and shadow tool config files (`ruff.toml`, `mypy.ini`, `pytest.ini`, etc.) are blocked by `NO_SHADOW_TOOL_CONFIGS` (Issue #7).
2. **Switch `conftest.py` Hooks to an Allowlist:** Replace the hook blacklist with an allowlist permitting only `pytest_addoption` and `pytest_configure`, blocking `pytest_pyfunc_call` and all other unauthorized `pytest_*` hooks.
3. **Keep Contract Approval Simple (No `draft` Status):** Agree on Step 1 contract drafts via discussion/Issue, then merge them together with Step 2 implementation and contract tests in one PR.
4. **Separate the Dry-Run Grading Rubric:** Remove `docs/AGENT_DRY_RUN.md` from `AGENTS.md`'s index so developer agents do not read the test rubric ahead of time.
5. **Extend Shared Dataclass Lookup:** Without adding unnecessary dummy sample code, fall back to `src/<pkg>/shared/types.py` when checking contract `dataclasses` not defined directly in `api.py`.
6. **Status Document Discipline:** Never write "pending merge" for the current PR in `ROADMAP.md` or `STATE/HANDOFF.md`; record only confirmed status and the next concrete milestone objective.

## 3. Alternatives Rejected
- **Ban agent merges on all PRs:** Forces humans to manually merge routine implementation code, contradicting contract-centered governance.
- **Allow `"status": "draft"` in contracts:** Introduces a bypass vector where an agent could downgrade a contract to `draft` to skip checks and leave empty contracts on `main`.
- **Infinite theoretical Red-Team audit loops:** Reached diminishing returns; close H1 and transition to real-world adoption and H2/H3/H4.

## 4. Consequences & Re-evaluation Triggers
- **Benefits:** Humans focus review energy on contracts, gates, and policies while routine implementation stays safely automated; `conftest.py` hook bypasses are closed; Dry-Run objectivity is preserved.
- **Re-evaluation Trigger:** When expanding to multi-person teams, promote human approval on protected paths into server-side GitHub Rulesets/CODEOWNERS.
