# HANDOFF

- **Last Updated:** 2027-01-02
- **Current Status:** `v0.3.0` + governance & gate hardening (PR #30, PR #33, and this PR for Issues #34/#35) ready for `v0.3.1` tag before first real pilot and H3.

## 1. Next Objective (Scope Lock)
- **Goal:** Tag `v0.3.1` after #34/#35 merge, run the first real-project pilot, evaluate `import-linter` against the settled role-based baseline, and design H3 (AI inference pipeline contracts, `mypy`-verified DLPack `Protocol` example, and a dedicated H3 ADR (number to be assigned)).
- **Allowed Paths:** To be agreed with the human before starting the next milestone.
- **Forbidden Paths:** Unapproved changes to protected paths (canonical list in `tests/architecture/check_merge_policy.py`) and agent direct merges thereof.

## 2. Deferred Drift / Notes (`DEFER`)
| Location | Symptom / Item | Git Issue |
| :--- | :--- | :--- |
| Template maintenance | Copier updates (2.2), `import-linter` evaluation (2.3), and further evidence-based `AGENTS.md` trimming (2.4) deferred until after first real pilot | #32 |
| `tests/architecture/` | Consolidated preflight for encoding/syntax/contract JSON (non-blocking PR #30 recommendation #2) | — |
