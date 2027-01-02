# ADR-0002: Architecture Gate Scope, False-Positive Prevention, and Static Check Boundaries

- **Date:** `2026-12-25` *(amended `2027-01-02` for baseline schema v2)*
- **Status:** Accepted
- **Scope:** `contracts` | `tests/architecture` | `ci`

## 1. Context
An external Red-Team audit after H1.6 revealed two issues simultaneously:
1. **Genuine gate blind spots:** A self-hosting loophole where `conftest.py` hooks could skip the entire pytest suite; public API changes adding `*args`/`**kwargs`, altering return types, adding dataclass fields, or reassigning symbols; uncontracted `modules/_legacy/`; code hidden in package-root `__init__.py`; repo-root local modules (`toolbox/`); `# ruff: noqa`; missing per-function markers; and `import os as _o` aliasing.
2. **False positives on valid code:** `sha_256.py` (numeric suffix), `valve.open()` (domain method named `open`), and helpers with the same name but distinct logic across separate modules (`validate_module_inputs`).

At the same time, trying to block every possible evasion via static AST checks incurs severe maintenance overhead, such as maintaining a third-party dist-to-import mapping table or duplicating full Python type grammars in JSON.

## 2. Decision
1. **Pytest-Independent Execution + Zero-Skip CI Enforcement:** Run architecture gates via `python -m tests.architecture` before pytest in CI, and wrap non-HIL pytest suites with `python -m tests.architecture.ci_pytest` to fail immediately on `skipped > 0` or `tests == 0`. Block `pytest_plugins` and skip/xfail-injecting hooks in `conftest.py` while preserving legitimate option/fixture hooks.
2. **Balanced Contract AST Verification:** Compare `contract-spec` JSON against `exports`, `functions` (`params`, `defaults`, `returns`, banning `*args`/`**kwargs` and symbol reassignment), and `dataclasses` (public I/O field lists). Delegate full `Protocol` member signature verification to `mypy --strict` instead of duplicating it in JSON.
3. **Block Local Escape Hatches (No Third-Party Mapping Table):** Instead of maintaining a third-party dist-to-import map, **block `src/` from importing repo-root local packages/modules (`toolbox/`, etc.)**, forbid code in package-root and 4-layer container `__init__.py` files, and ban `importlib`/`__import__`/`os.system`/`os.popen` in `modules/` and `shared/`.
4. **Refine 3 False Positives:** Flag numbered split filenames only for `part_0`-style stems or consecutive numbered siblings (`foo_0.py` + `foo_1.py`) in the same directory (allowing `sha_256.py`); flag file I/O only on built-in `open()`, `io.open()`, and `Path(...).open()` (allowing `valve.open()`); flag cross-module duplicate helper names only when normalized AST bodies also match.
5. **Explicit Static Gate vs. Reviewer Mode A Boundary:** Tolerance loosening (`atol`/`rtol`), hollow assertions, `hold-last` inside narrow `except` blocks, and renamed copy-paste code remain explicitly under **Reviewer Mode A** and human PR review rather than brittle static checks.
6. **Wording-Independent Baseline Schema v2 (Issue #35):** Legacy baselines store structured `<posix_path> | <RULE_ID> | <target>` keys (one finding per rule code/error name so partial cleanup tightens debt rather than creating a new key) and pass file line counts as structured fields (`line_path`, `line_count`, `line_limit`). Every baselinable gate MUST supply a structured `collect()` function so gate message edits never invalidate frozen legacy debt. Schema v1 baselines are rejected with a single human-approved upgrade path (delete v1, run `--generate`, verify violation counts did not increase).

## 3. Alternatives Rejected
- **Ban all `pytest_*` hooks in `conftest.py`:** Blocks legitimate CLI option hooks such as `--run-hil` via `pytest_addoption`.
- **Duplicate Protocol member signatures and full type grammars in JSON:** Creates dual maintenance where minor type-alias changes break contract checks.
- **Strict third-party import allowlist from `pyproject.toml`:** Excessive maintenance burden for packages whose distribution and import names differ (`opencv-python`->`cv2`, `pyyaml`->`yaml`, `pillow`->`PIL`).
- **Keep full gate prose inside baseline fingerprints (v1):** Any message or remediation wording edit broke existing legacy baselines without any project code change.

## 4. Consequences & Re-evaluation Triggers
- **Benefits:** Closes pytest self-hosting bypasses, contract tampering, and local escape hatches at low complexity while removing false positives on valid domain code (`sha_256.py`, `valve.open()`, third-party libraries), and keeps gate messages freely improvable across template updates.
- **Known Limit:** Further drift in an already-baselined mismatched signature (e.g., adding a second extra parameter to a baselined `PARAM_MISMATCH`) shares the same key and is not flagged until the baseline entry is resolved.
- **Re-evaluation Trigger:** In strictly regulated production repositories requiring static bans on unapproved third-party imports, add dedicated dependency auditing tools (e.g., `pip-audit`, `deptry`) in CI.
