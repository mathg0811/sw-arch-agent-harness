# HANDOFF

- **Last Updated:** 2026-12-27
- **Current Status:** H4 Baseline Ratchet (`tests/architecture/_baseline.py`, `baseline.py`, anti-abuse guards, and Cold-Start refactoring doc alignment) completed — general-purpose template (`v0.3.0`) ready for fresh Cold-Start review.

## 1. Next Objective (Scope Lock)
- **Goal:** Run a fresh Cold-Start review on the completed general-purpose template (`v0.3.0`), then launch a real-world Cold-Start pilot on an independent Cloud MLOps app and extend into H3 (AI inference pipeline).
- **Allowed Paths:** To be agreed with the human before starting the next milestone.
- **Forbidden Paths:** Unapproved changes to protected paths (`contracts/**`, `tests/contracts/**`, `tests/architecture/**`, `**/conftest.py`, `docs/adr/**`, `AGENTS.md`, `.agents/**`, `.github/**`, `pyproject.toml`) and agent direct merges thereof (verified mechanically via `python -m tests.architecture.check_merge_policy`).

## 2. Deferred Drift / Notes (`DEFER`)
| Location | Symptom / Item | Git Issue |
| :--- | :--- | :--- |
| `.pytest_cache/` | Pre-existing local folder has locked Windows NTFS ACL (requires manual deletion via Explorer or Administrator PowerShell) | — |
