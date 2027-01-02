## 1. Change Summary (Contracts · I/O · Schemas)
- **Goal / Related Issue:**
- **Contract (`contracts/*`) or persistent schema (`schema_version`) change:** None / Yes (state breaking impact and version if Yes)

## 2. Structural Impact Check (2-Minute Reviewer Checkpoint)
- **Declared allowed paths:** (paste from the 4-line declaration)
- **Contract approval evidence (if applicable):** (Issue / discussion link, or "N/A")
- **Newly added dependencies / branches / parameters:** ("None" if none)
- **Removed or simplified items:** (list redundant parameters, branches, or flow stages removed)
- **Allowed-path compliance:** Confirmed no edits outside declared allowed paths

## 3. Independent Verification Evidence (Anti-Tautology Check)
> Do not rely solely on green checks; provide at least 1 concrete line of independent input -> expected output/error verification rather than tests mirroring implementation logic.
- **Representative input -> expected output / error verified:**
- **Whole-invariant self-check (`N/A` allowed when no cross-cutting invariant changed):**

  | Invariant | How all matching cases were found | Failed before -> passes after | Not verified |
  | :--- | :--- | :--- | :--- |
  |  |  |  |  |

- **Local gate results:**
  - [ ] `uv run python -m tests.architecture`
  - [ ] `uv run ruff check src tests`
  - [ ] `uv run mypy src tests`
  - [ ] `uv run python -m tests.architecture.ci_pytest` (`architecture`, `unit`, `contracts`, `integration`, `sil`)
- **Remaining limitations / follow-ups:** ("None" if none)
