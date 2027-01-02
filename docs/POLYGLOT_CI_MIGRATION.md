# Polyglot, CI-Pipeline & Lightweight-Model Migration Guide

Use this companion guide to `docs/LEGACY_MIGRATION.md` when adopting `sw-arch-agent-harness` into:
- **Non-Python or polyglot repositories** (e.g., Jenkins Shared Libraries combining Groovy + Python, C++/Python, Go/TypeScript),
- **Non-GitHub hosts** (e.g., Bitbucket, GitLab, Gitea — no `gh` CLI or `.github/workflows/`), or
- **Tight token budgets / lightweight (Flash-class) coding models**.

Core principle: **Keep the full governance core intact at canonical paths, reuse every Python gate that can still run, and actively substitute only the gates that cannot apply — never silently drop verification.**

---

## 1. Proactive Governance Copy, Gate Adaptation & Step 0 Alignment

### 1.1 Copy Governance Core at Canonical Paths (Zero Dead Links)
Keep files at their original paths so internal references across `AGENTS.md` and `.agents/` stay valid without rewriting every link:
- **Always copy:** `AGENTS.md`, `.agents/{coder.md,reviewer.md}`, `contracts/{README.md,_shared.md,_TEMPLATE.md}`, `docs/{ARCHITECTURE.md,LEGACY_MIGRATION.md,POLYGLOT_CI_MIGRATION.md}`, `docs/adr/0000-template.md`, `STATE/_REFACTORING_MILESTONES_TEMPLATE.md` (as `STATE/MILESTONES.md`), `STATE/HANDOFF.md`.
- **GitHub hosts:** Also copy `.github/ISSUE_TEMPLATE/architecture_drift.md` and `.github/pull_request_template.md`. On Bitbucket/GitLab/Gitea, omit `.github/` and remove its references in Step 0 below.

### 1.2 Proactive Gate Reuse vs. Active Substitution (`scripts/check_gates.sh`)
Do **not** blindly discard all mechanical gates just because the target repository is polyglot or non-Python:
1. **Polyglot repository with Python 3.12+ available (e.g., Jenkins Groovy + Python, C++/Python):**
   - **Reuse** language-agnostic Python gates directly (`tests/architecture/check_merge_policy.py` for protected-path/heading guards, and UTF-8/BOM/line-cap checks — or the full `tests/architecture/` runner if a Python `src/<pkg>/` package exists).
   - **Substitute** only layout-incompatible checks (such as `SRC_LAYOUT_ALLOWLIST` on Jenkins `vars/`) with native checks inside a single entrypoint `scripts/check_gates.sh`.
2. **Strictly non-Python / Python-unavailable environment:**
   - Omit `tests/architecture/`, and **actively map every harness gate category** to a target-native equivalent in `scripts/check_gates.sh` before implementing production slices:

| Harness Gate Category | Proactive Native Equivalent in `scripts/check_gates.sh` |
| :--- | :--- |
| **Layout & Layer Boundaries** | Shell/linter checks matching target runtime (e.g., reject subdirectories under Jenkins `vars/`, block forbidden cross-layer imports via linter/grep) |
| **Lint, Complexity & Types** | Native linters & type-checkers (`npm-groovy-lint`, `eslint`, `golangci-lint`, `clippy`, plus `ruff`/`mypy` on any Python subdirs) |
| **Test Integrity (Zero-Skip)** | Native test runners (`./gradlew test`, `pytest`, `go test`, `cargo test`) configured to fail on errors, zero collected tests, or unauthorized skips |
| **Bloat, UTF-8 & Protected Paths** | Check newly touched files <= 500 lines, reject UTF-8 BOM/non-UTF-8, and flag diffs touching `AGENTS.md`, `.agents/`, `contracts/`, or `scripts/check_gates.sh` for human merge |

### 1.3 Linux Setup (`git worktree`) & Mandatory Step 0 Alignment
```bash
# 1) Create an isolated worktree + branch (keeps primary checkout clean)
cd /path/to/<target_repo>
git fetch origin
git worktree add ../<target_repo>-refactor-<scope> -b refactor/<scope> origin/<base_branch>

# 2) Copy governance core at canonical paths (zero dead links)
cd ../<target_repo>-refactor-<scope>
HARNESS_DIR=/path/to/sw-arch-agent-harness

mkdir -p .agents contracts docs/adr STATE scripts
cp "$HARNESS_DIR/AGENTS.md" ./AGENTS.md   # if AGENTS.md exists, merge harness rules into it
cp "$HARNESS_DIR/.agents/coder.md" "$HARNESS_DIR/.agents/reviewer.md" ./.agents/
cp "$HARNESS_DIR/contracts/README.md" "$HARNESS_DIR/contracts/_shared.md" "$HARNESS_DIR/contracts/_TEMPLATE.md" ./contracts/
cp "$HARNESS_DIR/docs/ARCHITECTURE.md" "$HARNESS_DIR/docs/LEGACY_MIGRATION.md" "$HARNESS_DIR/docs/POLYGLOT_CI_MIGRATION.md" ./docs/
cp "$HARNESS_DIR/docs/adr/0000-template.md" ./docs/adr/
cp "$HARNESS_DIR/STATE/_REFACTORING_MILESTONES_TEMPLATE.md" ./STATE/MILESTONES.md
cp "$HARNESS_DIR/STATE/HANDOFF.md" ./STATE/HANDOFF.md

# Optional (recommended whenever Python 3.12+ is available in a polyglot repo):
mkdir -p tests/architecture
cp "$HARNESS_DIR/tests/architecture/check_merge_policy.py" ./tests/architecture/
```

**Mandatory Step 0 (Before Running Step 1 — Zero Contradictions):**
Edit the copied `AGENTS.md` and `.agents/coder.md` once so every instruction matches your actual host and gate command:
1. `AGENTS.md` §1: Replace `src/<pkg>/{apps,modules,adapters,shared}/` with your target directory mapping (e.g., §2 below).
2. `AGENTS.md` §0 / §4 / §5 and `.agents/coder.md` §6: Replace uninstalled Python CI commands with `./scripts/check_gates.sh`, replace `gh` CLI commands with standard `git` + host PR UI (on non-GitHub hosts), and remove references to omitted `.github/` templates or `tests/<layer>/README.md` if not copied (logging drift in `STATE/HANDOFF.md` instead). If you copied `tests/architecture/check_merge_policy.py`, add `"scripts/check_gates.sh"` to `PROTECTED_EXACT` so edits to the gate script require human merge.
3. Verify zero broken paths or uninstalled gate commands remain before handing off to an agent.

---

## 2. Mapping 3-Tier Architecture to CI-Pipeline Repositories (e.g., Jenkins Shared Library)
Respect the runtime's physical directory constraints while enforcing clean separation of concerns:

| Harness Tier | CI / Jenkins Shared Library Mapping | Responsibility & Constraints |
| :--- | :--- | :--- |
| **Tier 1: App & Config** | `ci/<pipeline_name>` + `configs/<project>.*` | Pipeline entry point, stage orchestration, and per-project configuration split out of monolithic config files |
| **Thin Public Step Facade** | `vars/<step>.groovy` *(top-level only!)* | **Jenkins constraint:** Jenkins only exposes top-level `vars/*.groovy` files as global pipeline steps (subdirectories under `vars/` are NOT loaded). Keep `vars/` thin entry facades only |
| **Adapters (External I/O)** | `src/<org>/adapters/<service>/*.groovy` (or dedicated Python adapters) | External integrations (issue trackers, git hosting APIs, chat/email notifications, artifact stores); isolated behind typed/structured interfaces |
| **Tier 2/3: Domain Modules & Shared** | `scripts/modules/<mod>/`, `scripts/shared/` | Pure domain computation, config schema validation, and reusable helpers; no direct external API/notification calls |
| **Tests (Mirrored by Module)** | `src/test/<mod>/`, `scripts/tests/<mod>/` | Organize tests into module subdirectories rather than flat directories of dozens of unrelated test files |

---

## 3. Operating Under Tight Token Budgets & Lightweight (Flash-Class) Models
Lightweight models lose coherence if asked to scan an entire repository or refactor multiple concerns at once. Enforce **one pipeline/scope, one micro-slice, one artifact per session**:

1. **Migrate one pipeline at a time:** Start from a single entry file (`ci/<pipeline_name>`) and trace **only** the steps, scripts, configs, and tests reachable from that pipeline. Never scan unrelated pipelines wholesale.
2. **One session = one verifiable deliverable:** Session 1 (Read-Only R1 Discovery -> `STATE/<PIPELINE>_INVENTORY.md`) -> Session 2 (Human Alignment + Contract & Gate Baseline) -> Session 3+ (One slice per session -> `./scripts/check_gates.sh` -> PR).
3. **Skip heavy prose:** Keep prompts concise and cite exact starting file paths.

---

## 4. Copy-Paste Runbook (Steps 1 -> 2 -> 3 -> 4)
Follow Steps 1 -> 2 -> 3 -> 4 sequentially after completing Step 0 above. Replace `<placeholders>` before sending.

### Step 1 — Read-Only Phase R1 Discovery (Zero File Edits)
```text
This repository is a polyglot/non-Python project hosted on <git_host>.
Trace ONLY `<pipeline_name>` starting from `<pipeline_entry_path>`.

[Rules]
- Read-Only Phase R1 Discovery: do NOT edit any existing source, config, or test files.
- Read `<top_architecture_doc_path>` (and `<pipeline_contract_doc_path>`, if present) as target design; treat actual code as ground truth for current behavior.
- (Optional — if live prod runs on `<prod_branch>`): Inspect `origin/<prod_branch>` strictly via `git show` / `git diff` (NEVER checkout/modify) to flag prod parity gaps.
- Follow `docs/LEGACY_MIGRATION.md`: catalog every hidden exception handler, retry, timeout, threshold, and external notification/tracker behavior. Do NOT run `gh` on non-GitHub hosts.

[Deliverable — Write 1 File and Stop]
Create `STATE/<PIPELINE_NAME>_INVENTORY.md` with 4 concise sections (with exact `file:line` evidence), then stop:
1. End-to-end execution flow (Entry -> Stage/Step -> Script -> External API) + Gap Check (wired vs. fragmented vs. duplicated).
2. Config keys read from `<monolithic_config_file>` + per-project split proposal + immutable shared schema/defaults.
3. Operational Knowledge Inventory table (`file:line | behavior | prod parity | keep/change/unknown`); list every unexplained rule under `unknown` as questions for the human.
4. Target directory refactoring proposal respecting runtime constraints (e.g., `vars/` top-level thin facades, adapters, modules/shared, module-structured tests).
```
- **Human Checkpoint (3–5 min):** Verify concrete `file:line` citations, note any compressed stages to preserve, decide `keep/change/delete` for every `unknown` item, and confirm the target layout.

### Step 2 — Lock Test Baseline, Gate Script Proposal, Contract & Slice Plan (No Prod Edits)
```text
I have reviewed `STATE/<PIPELINE_NAME>_INVENTORY.md`. Execute **Slice 1 ONLY**; do NOT modify production source code yet.

[Human Decisions]
1. Flow corrections: <...>
2. Config split decision: <...>
3. Operational knowledge (`keep / change / delete`): <...>
4. Target directory decision: <...>

[Slice 1 Exit Criteria — Stop After Reporting]
1. Run existing test suites (`<test_cmds>`) on the unmodified branch and record exact pass/fail counts as the baseline. Propose `scripts/check_gates.sh` (mapping every applicable gate category from `docs/POLYGLOT_CI_MIGRATION.md` §1.2, reusing Python checks where available and substituting native checks otherwise) to create at the start of Slice 2.
2. Write/update: `contracts/<pipeline_name>.md`, `STATE/MILESTONES.md` (small independent slices: Slice 2 config split + gate script -> Slice 3 domain modules/tests -> Slice 4 entry/adapters/wiring), and `STATE/HANDOFF.md` (baseline + Slice 2 Scope Lock).
3. Summarize the contract and test baseline, then wait for human approval.
```
- **Human Checkpoint (1–2 min):** Confirm the test baseline, locked `keep` behaviors in `contracts/<pipeline_name>.md`, and slice boundaries in `STATE/MILESTONES.md`.

### Step 3 — Execute Slices (Single Slice or Unattended Sequential Loop)
> **Tip for lightweight models:** Open a **fresh session** per slice.

```text
Read `AGENTS.md`, `.agents/coder.md`, `contracts/<pipeline_name>.md`, `STATE/MILESTONES.md`, and `STATE/HANDOFF.md`.
Execute **Slice <N> ONLY** strictly within the allowed paths in `STATE/HANDOFF.md`.

[Rules]
- Output the 4-line declaration (`Goal / Allowed paths / Contract change / Verification commands`) before editing.
- At the start of Slice 2, create `scripts/check_gates.sh` if not yet present; run `./scripts/check_gates.sh` on every slice and paste raw pass output (zero regressions from baseline, zero weakened assertions or unauthorized skips).
- If blocked after 3 consecutive failed attempts on the same error or if a contract change is required, STOP immediately and report (log out-of-scope drift in `STATE/HANDOFF.md`).
- When all checks exit 0, update `STATE/HANDOFF.md` / `STATE/MILESTONES.md`, summarize changed files and raw test results, and STOP before pushing/merging.
```
- **Unattended Multi-Slice Modifier (Optional — e.g., Overnight):** After the contract commit is locked, replace `Slice <N> ONLY` with `Slices 2 -> 3 -> 4 sequentially (Mode 1: no polling, NO git push, NO merge)`. Require the agent to complete the full 4-line declaration -> `./scripts/check_gates.sh` pass -> **1 clean local git commit per slice** before advancing, stopping immediately on the 3-attempt circuit breaker or any contract change.

### Step 4 — Optional Blind Review Before Opening/Merging PR (Fresh Read-Only Session)
```text
Read `AGENTS.md`, `.agents/reviewer.md`, and `contracts/<pipeline_name>.md`.
Perform a **Read-Only Reviewer Mode A** audit on `git diff origin/<base_branch>...HEAD` without modifying any file.
Verify: (1) allowed-path scope discipline, (2) contract & `keep` operational knowledge compliance (no uncontracted fallbacks), (3) test integrity (zero dropped assertions/skips), and (4) runtime constraints (e.g., `vars/` thin facades, no external I/O in pure domain scripts).
Output `VERDICT: PASS | CONDITIONAL | BLOCK`, violations with `file:line`, and minimal required fixes.
```
