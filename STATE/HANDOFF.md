# HANDOFF

- **Last Updated:** 2026-12-27
- **Current Status:** H2 Runtime & Operational Architecture (`AppConfig` Fail-Fast loading/validation, structured JSON logging default option, `print()` ban gate) completed; repository documentation localized 1:1 into English.

## 1. Next Objective (Scope Lock)
- **Goal:** Implement H4 (Baseline Ratchet + `baseline.json` protected-path anti-abuse guard) to complete the general-purpose template, then run a real-world Cold-Start pilot on an independent Cloud MLOps app and extend into H3 (AI inference pipeline).
- **Allowed Paths:** To be agreed with the human before starting H4.
- **Forbidden Paths:** Unapproved changes to protected paths (`contracts/**`, `tests/contracts/**`, `tests/architecture/**`, `**/conftest.py`, `docs/adr/**`, `AGENTS.md`, `.agents/**`, `.github/**`, `pyproject.toml`) and agent direct merges thereof (verified mechanically via `python -m tests.architecture.check_merge_policy`).

## 2. Deferred Drift / Notes (`DEFER`)
| Location | Symptom / Item | Git Issue |
| :--- | :--- | :--- |
| `.pytest_cache/` | Pre-existing local folder has locked Windows NTFS ACL (requires manual deletion via Explorer or Administrator PowerShell) | — |
