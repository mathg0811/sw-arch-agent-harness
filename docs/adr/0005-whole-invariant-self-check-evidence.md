# ADR-0005: Reviewable Evidence for Whole-Invariant Pre-PR Self-Checks

- **Date:** `2027-01-02`
- **Status:** Accepted
- **Scope:** `agents` | `.github` | `governance`

## 1. Context
- During PR #30 and PR #36, the Coder repeatedly fixed only the single example cited in an issue while leaving matching cases uncovered (e.g., applying the import allowlist to `shared/` without `api.py`/`_ports.py`, and converting 4 of 8 baselinable gates to structured findings while claiming wording independence).
- A prose-only reminder in `.agents/coder.md` leaves no observable artifact in a PR, so a skipped self-check is invisible until a Reviewer manually reproduces missing cases.

## 2. Decision
1. Require a concise **whole-invariant self-check table** (`Invariant | How all matching cases were found | Failed before -> passes after | Not verified`, `N/A` allowed) in `.github/pull_request_template.md`, filled by the Coder (`.agents/coder.md` §6).
2. Assign verification to **Reviewer Mode A** (`.agents/reviewer.md`): return `CONDITIONAL` when the table is missing or unsupported, and independently reproduce at least one completeness claim.

## 3. Alternatives Rejected
- **Instruction-only prose in `.agents/coder.md`:** Leaves no inspectable evidence and relies purely on agent memory across fresh sessions.
- **CI check requiring a non-empty markdown table:** Rewards boilerplate form-filling rather than genuine verification evidence.
- **Separate dedicated Auditor role:** Duplicates Reviewer Mode A and adds coordination overhead without closing a new blind spot.

## 4. Consequences & Re-evaluation Triggers
- **Benefits:** Makes partial fixes visible before merge while adding zero brittle CI text checks and keeping `AGENTS.md` unchanged.
- **Re-evaluation Trigger:** If the same class of partial-fix omission recurs during the first real pilot despite filled self-check tables, tighten the Reviewer checklist or convert the recurring invariant into a static self-test.
