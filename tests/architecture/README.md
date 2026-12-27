# Architecture Fitness Functions (`tests/architecture/`)

This directory contains **Architecture Fitness Functions** that use Python `ast` static analysis to continuously verify **repository topology, contract alignment, and test integrity** (rather than runtime behavior).

## Execution Model (Preventing Pytest Self-Hosting Bypasses)
- **Standalone Runner:** `uv run python -m tests.architecture [--strict-stale]` — runs every gate directly without pytest or `conftest.py` and exits with code 1 on any unbaselined violation or malformed `baseline.json` (executed before pytest in CI). If an optional `tests/architecture/baseline.json` has resolved entries, prints a prune notice (and exits 1 when `--strict-stale` is passed).
- **Legacy Baseline Ratchet CLI:** `uv run python -m tests.architecture.baseline --generate` (Phase R0 one-time legacy snapshot) and `--prune` (monotonic tightening; never adds new violations and deletes `baseline.json` when empty). `TEST_INTEGRITY`, `NO_SHADOW_TOOL_CONFIGS`, and `NO_UTF8_BOM` are strictly non-baselinable, and `tests/architecture/baseline.json` is a protected path requiring human merge.
- **CI Zero-Skip Wrapper:** `uv run python -m tests.architecture.ci_pytest <args>` — exits with code 1 if any non-HIL suite fails, collects 0 tests, or has **1 or more skipped tests**.
- **Merge Policy Checker:** `uv run python -m tests.architecture.check_merge_policy --base origin/main` — inspects changed files for protected paths (`contracts/**`, `tests/contracts/**`, `tests/architecture/**`, `**/conftest.py`, `docs/adr/**`, `AGENTS.md`, `.agents/**`, `.github/**`, `pyproject.toml`) and deleted markdown headings (`removed-doc-heading`), outputting `AUTO_MERGE_ELIGIBLE` or `HUMAN_MERGE_REQUIRED`.
- `test_boundaries.py` shares the exact same gate registry (`_registry.py`) as the standalone runner so no gate can be accidentally omitted.

## Coder Agent Guidelines
- On failure, follow the `Remediation:` instruction printed by the gate first.
- NEVER weaken or bypass these tests. If an exception is genuinely needed, open a Git Issue using `.github/ISSUE_TEMPLATE/architecture_drift.md` for approval.

## Enforced Checks (`_registry.py`, `_checks.py`, `_contract_checks.py`)
1. **Single Package & Layout Allowlist:** Allows only a single package (`src/<pkg>/`) and the four layers (`apps`, `modules`, `adapters`, `shared`), requires packages under `modules/` not starting with `_` (blocking `modules/_legacy/`), and forbids code beyond docstrings and `__future__` imports in package-root and 4-layer container `__init__.py` files.
2. **Normalized Import Graph, Cycle & Local Escape-Hatch Checks:** Resolves relative imports and `from <pkg>.modules import b` to block layer violations, circular dependencies (DFS), `apps`/other modules -> `modules/*/_*`, and imports of repo-root local packages/modules (`toolbox/`, etc.).
3. **Pure-Layer Env, External I/O, `print()`, and Dynamic Execution Bans:** Blocks `os.environ`/`os.getenv` (including aliases like `import os as _o`), `print()`, `importlib`/`__import__`/`os.system`/`os.popen`, external I/O libraries, and built-in `open()` / `io.open()` / `Path(...).open()` inside `modules/` and `shared/` (while allowing normal domain methods like `valve.open()`).
4. **Exception Swallowing & `# noqa` Bypass Bans:** Blocks multi-statement broad `except` without re-raise, `contextlib.suppress`, `# noqa`, and file-level `# ruff: noqa`.
5. **Mechanical Contract Verification:** Cross-checks `contracts/<m>.md` `contract-spec` JSON blocks against `modules/<m>/api.py` (parameter names, **parameter types (`param_types`)**, defaults, return types, no `*args`/`**kwargs`, no public symbol reassignment, dataclass fields including shared dataclasses in `shared/types.py`), `__init__.py` `__all__`, and existence of contract tests (at least one `test_*`).
6. **Test Integrity Gate:** Enforces **per-function** layer markers (`@pytest.mark.*` / `pytestmark`), bans broad `pytest.raises(Exception)`, blocks non-HIL `skip`/`skipif`/`importorskip`/`xfail`, bans `pytest_plugins` in `conftest.py`, and enforces a `conftest.py` hook allowlist (`pytest_addoption`, `pytest_configure` only).
7. **Bloat, Numbered Split, Duplication & Shadow-Config Brakes:** Blocks single files > 300 lines, `part_0`-style or consecutive numbered sibling filenames (while allowing `sha_256.py`), duplicate names colliding with `shared/funcs/` or cross-module `_funcs/` helpers sharing identical normalized AST bodies, shadow tool config files (`ruff.toml`/`mypy.ini`/`pytest.ini`/`tox.ini`/`setup.cfg`), and UTF-8 BOMs.
8. **Self-Check Regression Suite (`test_gate_self_checks.py`):** Verifies evasion attacks are blocked, Baseline Ratchet anti-abuse rules hold, and legitimate code patterns do not trigger false positives using temporary repositories.

## Known Boundaries of Static Gates (Owned by Reviewer Mode A)
To avoid high false-positive rates and excessive maintenance overhead, the items below are explicitly owned by **Reviewer Mode A and human PR review** rather than brittle AST checks (see `docs/adr/0002-architecture-gate-scope-and-false-positive-boundaries.md`):
- Loosening of numerical tolerances (`atol`/`rtol`)
- Hollow or tautological assertion tests
- `hold-last` workarounds hidden inside narrow exception types (`except ValueError:`)
- Copy-pasted helper code with renamed functions and minor syntactic edits
