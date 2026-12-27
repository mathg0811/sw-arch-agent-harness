# ADR-0001: Single Package Namespace, Adapter Isolation, and Physical Brake Policy

- **Date:** `2026-12-25`
- **Status:** Accepted
- **Scope:** `apps` | `modules` | `adapters` | `contracts`

## 1. Context
- Placing `apps/`, `modules/`, `adapters/`, and `shared/` directly under `src/` causes top-level namespace collisions when two apps built from this template are installed into the same Python environment.
- Prohibiting `adapters -> modules` while returning anonymous tuples (`tuple[float, list[float]]`) from adapters degrades interface readability and type safety.
- A 300-line single-file cap alone does not stop numbered file-splitting workarounds (`part_0.py`, `part_1.py`) or duplicate shared helpers, whereas a hard 1,000-line cap per module overly restricts legitimately complex domain modules.
- In a solo-maintained repository, mandatory `CODEOWNERS` review triggers GitHub's self-approval restriction and encourages admin bypasses.

## 2. Decision
1. **Single Package Namespace:** Allow only a single project package directory under `src/` (`src/<pkg>/`, template default `src/app_harness/`), containing the four layers `apps/`, `modules/`, `adapters/`, and `shared/`.
2. **Full Adapter Independence + Structural `Protocol`:** Maintain the bidirectional `modules <-> adapters` import ban. Adapters return their own named output DTOs (`@dataclass`), and modules declare structural `Protocol`s in `_ports.py` to avoid anonymous tuples.
3. **Bloat & Duplication Brake Combination:** Omit a hard 1,000-line module total cap; instead enforce **500-line single-file cap under `src/`** (amended from 300 lines in `v0.3.0` to give strict-typed adapters and structured logging practical breathing room while still halting 1,000-line runaway files) **+ function complexity/statement caps (`C901`, `PLR0912`, `PLR0913`, `PLR0915`) + numbered split filename bans (`part_0`, etc.) + duplicate helper detection**.
4. **Solo-Repo Governance:** For the single-maintainer baseline, rely on a **`main` branch protection ruleset (block direct pushes + require PR + require all CI layers)** rather than `.github/CODEOWNERS`.

## 3. Alternatives Rejected
- **Keep `src/{apps, modules, adapters, shared}`:** Causes import name collisions when consuming multiple versioned apps in one environment.
- **Allow `adapters -> modules/<m>/ports.py`:** Couples a shared adapter to a specific module when multiple modules reuse that adapter.
- **Hard 1,000-line total module cap:** Forces artificial splitting of modules with legitimate logging, error handling, and domain logic.

## 4. Consequences & Re-evaluation Triggers
- **Benefits:** Prevents multi-app packaging collisions, preserves adapter reusability, eliminates anonymous tuples, mechanically blocks split/duplication workarounds, and keeps solo PR/CI governance free of admin bypasses.
- **Re-evaluation Trigger:** When transitioning to multi-person team development with separate author and approver accounts, reintroduce `CODEOWNERS` and `Required approvals >= 1`.
