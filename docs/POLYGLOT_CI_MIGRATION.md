# Polyglot, CI-Pipeline & Lightweight-Model Migration Guide

Use this companion guide to `docs/LEGACY_MIGRATION.md` when adopting `sw-arch-agent-harness` into:
- **Non-Python or polyglot repositories** (e.g., Jenkins Shared Libraries combining Groovy + Python),
- **Non-GitHub hosts** (e.g., Bitbucket, GitLab, Gitea — no `gh` CLI or `.github/workflows/`), or
- **Tight token budgets / lightweight (Flash-class) coding models**.

---

## 1. Copy Only Language-Agnostic Governance Files
Do **NOT** copy the Python-specific AST gate engine (`tests/architecture/`, `src/app_harness/`, `pyproject.toml`, `uv.lock`, `.github/workflows/ci.yml`) into a non-Python or Jenkins Shared Library repository; mismatched layout rules will confuse agents and fail immediately.

Copy only these language-agnostic Markdown files:
- `AGENTS.md` (adapt the 3-tier path mapping in §1 to your repository's real directories)
- `.agents/coder.md`, `.agents/reviewer.md` (use standard `git` + your host's PR UI instead of `gh`)
- `contracts/README.md`, `contracts/_TEMPLATE.md`
- `docs/LEGACY_MIGRATION.md`, `docs/POLYGLOT_CI_MIGRATION.md`
- `STATE/_REFACTORING_MILESTONES_TEMPLATE.md` (as `STATE/MILESTONES.md`), `STATE/HANDOFF.md`

### Linux Setup (`git worktree` + Minimal Copy)
```bash
# 1) Create an isolated worktree + branch from your main/develop branch (keeps primary checkout clean)
cd /path/to/<target_repo>
git fetch origin
git worktree add ../<target_repo>-refactor-<pipeline_name> -b refactor/<pipeline_name> origin/<base_branch>

# 2) Copy only the language-agnostic harness docs
cd ../<target_repo>-refactor-<pipeline_name>
HARNESS_DIR=/path/to/sw-arch-agent-harness

mkdir -p .agents contracts STATE docs/refactoring
cp "$HARNESS_DIR/AGENTS.md" ./AGENTS.md   # if AGENTS.md already exists, copy to docs/refactoring/HARNESS_AGENTS.md
cp "$HARNESS_DIR/.agents/coder.md" "$HARNESS_DIR/.agents/reviewer.md" ./.agents/
cp "$HARNESS_DIR/contracts/README.md" "$HARNESS_DIR/contracts/_TEMPLATE.md" ./contracts/
cp "$HARNESS_DIR/docs/LEGACY_MIGRATION.md" "$HARNESS_DIR/docs/POLYGLOT_CI_MIGRATION.md" ./docs/refactoring/
cp "$HARNESS_DIR/STATE/_REFACTORING_MILESTONES_TEMPLATE.md" ./STATE/MILESTONES.md
cp "$HARNESS_DIR/STATE/HANDOFF.md" ./STATE/HANDOFF.md
```

### Replace Missing CI/AST Gates with a Lightweight Local Gate (`check_gates.sh`)
Prose rules alone degrade over long sessions. Because the Python AST gates and `.github/workflows/ci.yml` are not copied into non-Python or legacy Bitbucket/GitLab repositories, **create a single runnable local gate script (e.g., `scripts/check_gates.sh` or a `Makefile` target)** in Slice 1/2 if no equivalent CI gate exists yet:
- Run existing test suites (e.g., Python `pytest` + Groovy `./gradlew test` / `mvn test`).
- Run any installed linters/type-checkers (`ruff`, `flake8`, `mypy`, `npm-groovy-lint`, etc.).
- Add 2–3 cheap structural checks matching your runtime (e.g., fail if subdirectories are created under Jenkins `vars/`, warn/fail if any newly touched script exceeds 500 lines, fail on hardcoded secrets/tokens).
- Require every subsequent slice to run `./scripts/check_gates.sh` and paste raw pass output (and wire the same script into a Jenkins/CI PR check stage when available).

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
Lightweight models lose coherence if asked to scan an entire repository or refactor multiple concerns at once. Enforce **one pipeline, one micro-slice, one artifact per session**:

1. **Migrate one pipeline at a time:** Start from a single entry file (`ci/<pipeline_name>`) and trace **only** the Groovy steps, scripts, configs, and tests reachable from that pipeline. Never scan unrelated pipelines or flat directories wholesale.
2. **One session = one verifiable deliverable:**
   - **Session 1 (Read-Only R1 Discovery):** Trace `<pipeline_name>` call graph, config keys, and operational knowledge (`keep/change/unknown`) -> write `STATE/<PIPELINE>_INVENTORY.md` -> stop.
   - **Session 2 (Human Alignment + Config Split):** After human review of `unknown` items and target layout, split monolithic config into per-project configs + verify existing tests -> open PR -> stop.
   - **Session 3+ (Module-by-Module Strangler Fig):** Move one Groovy adapter or Python module + its tests at a time into structured subdirectories -> verify tests -> open PR -> stop.
3. **Skip heavy prose:** Keep prompts under ~20 lines and cite exact starting file paths.

---

## 4. Copy-Paste Kickoff Prompt (Single-Pipeline Read-Only R1 for Lightweight Models)
Follow Steps 1 -> 2 -> 3 -> 4 sequentially without relying on prior chat history. Replace `<placeholders>` locally before pasting into an agent session inside the `git worktree`.

### Step 1 — Read-Only Phase R1 Discovery (Zero File Edits)
```text
This repository is a polyglot CI pipeline / Shared Library (e.g., Groovy + Python) hosted on <git_host>.
Trace ONLY the single pipeline `<pipeline_name>` starting from `<pipeline_entry_path>`.

[Rules]
- This session is **Read-Only Phase R1 Discovery**. Do NOT edit any existing source, config, or test files.
- Read `<top_architecture_doc_path>` (and `<pipeline_contract_doc_path>`, if present) on the current branch as the intended target design; treat actual code as ground truth for current behavior.
- (Optional — if live production runs on a different branch `<prod_branch>` with predecessor pipeline `<prod_pipeline>`): Inspect `origin/<prod_branch>` strictly read-only via `git show` / `git diff` (NEVER checkout or modify it) to extract production operational knowledge and flag items missing on the current branch.
- Follow `docs/refactoring/LEGACY_MIGRATION.md`: preserve every hidden exception handler, retry, timeout, threshold, and external notification/tracker behavior.
- Do NOT run GitHub CLI (`gh`) commands.

[Deliverable — Write 1 File and Stop]
1. Starting from `<pipeline_entry_path>`, list ONLY the directly/indirectly called Groovy steps (`vars/`, `src/`), scripts (`scripts/`), config files (`<monolithic_config_file>`), and related tests (`<groovy_test_dir>`, `<python_test_dir>`).
2. Create `STATE/<PIPELINE_NAME>_INVENTORY.md` with 4 concise sections, then stop:
   (1) End-to-end execution flow (Pipeline -> Stage/Step -> Script -> External API/Notification) + Gap Check (wired vs. fragmented/unimplemented vs. duplicated behavior).
   (2) Config keys read by `<pipeline_name>` from `<monolithic_config_file>` and a split proposal (e.g., per-project YAML/JSON configs + immutable shared schema/defaults).
   (3) Operational Knowledge Inventory table (`file:line | behavior | prod parity | keep/change/unknown`); list every unexplained threshold, retry, or fallback under `unknown` as explicit questions for the human.
   (4) Target directory refactoring proposal respecting runtime constraints (`vars/` top-level thin facades only, `src/` adapters/internals, `scripts/modules/` + `scripts/shared/`, and module-structured test subdirectories).
```

- **Human Checkpoint After Step 1 (3–5 min):**
  - Check that `file:line` evidence (and `<prod_branch>` parity, if applicable) is concrete rather than vague prose. If too brief, ask the agent to fill in missing `file:line` references before Step 2.
  - Note any compressed sub-stages you want preserved explicitly in the contract.
  - Decide `keep / change / delete` for each `unknown` and missing-from-prod item.
  - Confirm or adjust the config split format and target directory proposal.

---

### Step 2 — Lock Test Baseline, Contract & Slice Plan (NO Production Code Edits Yet)
```text
I have reviewed `STATE/<PIPELINE_NAME>_INVENTORY.md`. Execute **Slice 1 ONLY (Test Baseline + Contract & Milestone Lock)**; do NOT modify production source code yet.

[Human Decisions]
1. Flow corrections: <e.g., preserve sub-stages X and Y explicitly in the contract>
2. Config split decision: <e.g., approve per-project YAML configs + immutable shared schema/defaults>
3. Operational knowledge (`keep / change / delete`): <e.g., #1 keep, #2 change(...), #3 delete; port prod item M1>
4. Target directory decision: <e.g., approve proposal as written / adjust ...>

[Slice 1 Exit Criteria — Stop After Reporting]
1. Run existing test suites (`<python_test_cmd>` and `<groovy_test_cmd>`) on the unmodified branch and record exact pass/fail counts as the baseline. If no runnable local gate script exists yet, also propose a minimal `scripts/check_gates.sh` (running tests + available linters + 2–3 structural checks such as no subdirectories under `vars/` and a 500-line cap) to create at the start of Slice 2.
2. Write/update these 3 documents reflecting the decisions above:
   - `contracts/<pipeline_name>.md`: exact stage flow & I/O, per-project config schema, locked `keep` operational knowledge, and module/adapter boundaries.
   - `STATE/MILESTONES.md`: break implementation into small, independent slices (e.g., Slice 2: config split + unit tests -> Slice 3: Python modules/shared/tests layout -> Slice 4: Groovy `vars/`/`src/`/tests layout, wiring gaps, and ported `keep` behaviors).
   - `STATE/HANDOFF.md`: recorded test baseline + exact Scope Lock (allowed paths) for Slice 2.
3. Summarize `contracts/<pipeline_name>.md` and the test baseline, then wait for human approval.
```

- **Human Checkpoint After Step 2 (1–2 min):**
  - Confirm the recorded test baseline matches reality (every future slice must keep pass count >= baseline).
  - Verify `contracts/<pipeline_name>.md` includes all critical stages and `keep` operational rules.
  - Verify `STATE/MILESTONES.md` splits work into small, independent slices (1 PR = 1 concern).

---

### Step 3 — Execute One Slice at a Time (Repeat for Slice 2, Slice 3, Slice 4...)
> **Tip for lightweight models:** Open a **fresh session** for each slice so context stays small and sharp.

```text
Read `AGENTS.md`, `.agents/coder.md`, `contracts/<pipeline_name>.md`, `STATE/MILESTONES.md`, and `STATE/HANDOFF.md`.
Execute **Slice <N> ONLY** strictly within the allowed paths declared in `STATE/HANDOFF.md`.

[Rules]
- Output the mandatory 4-line declaration (`Goal / Allowed paths / Contract change / Verification commands`) before editing any file.
- Do NOT mix work from later slices or modify files outside allowed paths.
- Preserve all existing test assertions (zero regressions from the recorded baseline), add unit tests covering Slice <N>, and run the local gate script (`./scripts/check_gates.sh` or all recorded test/lint commands) pasting raw pass output.
- If blocked after 3 consecutive failed attempts on the same error, or if a contract change is needed, STOP immediately and report instead of adding workarounds.
- When all tests pass, update `STATE/HANDOFF.md` for Slice <N+1>, summarize changed files and raw test results, and STOP before merging/pushing (or open a draft PR on `<git_host>` if requested).
```

- **Human Checkpoint After Each Slice:**
  - Verify the agent printed the 4-line declaration and stayed strictly inside allowed paths (`git diff --stat`).
  - Confirm existing test pass count did not drop and new slice tests pass.
  - Commit / open a small PR for Slice `<N>`, then proceed to Slice `<N+1>` in a fresh session.

### Step 3B — Optional Unattended Sequential Multi-Slice Loop (e.g., Overnight / Away)
Use this variant instead of Step 3 when the contract save-point commit is locked and you want the agent to run `Slice 2 -> Slice 3 -> Slice 4` sequentially in a fresh session while you are away (local commit per slice, no `git push`):

```text
Read `AGENTS.md`, `.agents/coder.md`, `contracts/<pipeline_name>.md`, `STATE/MILESTONES.md`, and `STATE/HANDOFF.md`.
Execute **Slice 2 -> Slice 3 -> Slice 4** sequentially in order on the current feature branch (Mode 1: Implement-Only, no polling, NO `git push`, NO merge).

[Strict Per-Slice Gate & Commit Loop]
For EACH slice (Slice 2, then Slice 3, then Slice 4):
1. Output the mandatory 4-line declaration (`Goal / Allowed paths / Contract change / Verification commands`) before editing any file.
2. Stay strictly within that slice's scope and allowed paths (do NOT mix later slices into the current slice).
   - At the start of Slice 2, if no local gate script exists yet, create `scripts/check_gates.sh` (running all test suites, available linters, and lightweight checks: no subdirectories under `vars/`, warn/fail >500 lines on newly touched scripts).
3. Run `./scripts/check_gates.sh` (all test suites). Verify **zero regressions from the recorded baseline** and zero weakened/deleted assertions or unauthorized skips.
4. ONLY after all checks exit 0: update `STATE/HANDOFF.md` and `STATE/MILESTONES.md`, then make **1 clean local git commit** for that slice (`refactor(<pipeline_name>): complete slice <N> - <summary>`).
5. Move to the next slice ONLY after the previous slice is committed cleanly.

[Hard Stop Conditions — Circuit Breaker]
- If the same error/test fails **3 consecutive attempts**, OR if any requirement needs a change to `contracts/<pipeline_name>.md`, **STOP IMMEDIATELY** without committing broken code.
- Log any out-of-scope drift or blockers in `STATE/HANDOFF.md` (when no Issue CLI is available).
- On completion or stop, print a concise summary of completed commits, raw final test counts, and any blockers.
```

---

### Step 4 — Optional Blind Review Before Opening/Merging PR (Fresh Read-Only Session)
```text
Read `AGENTS.md`, `.agents/reviewer.md`, and `contracts/<pipeline_name>.md`.
Perform a **Read-Only Reviewer Mode A** audit on the current branch diff against `origin/<base_branch>` (`git diff origin/<base_branch>...HEAD`).
Do NOT modify any file.

Check specifically for:
1. Scope discipline (no edits outside the slice's declared allowed paths).
2. Contract & operational knowledge compliance (no dropped `keep` behaviors, no uncontracted fallbacks).
3. Test integrity (no deleted assertions, loosened tolerances, or unauthorized skips).
4. Runtime constraints (e.g., `vars/` top-level thin facades preserved; no leaked external I/O in pure domain scripts).

Output the standard Mode A format (`VERDICT: PASS | CONDITIONAL | BLOCK`, violations with `file:line`, and minimal required fixes if not `PASS`).
```
