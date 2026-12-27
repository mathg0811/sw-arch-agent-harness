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
Replace `<placeholders>` locally before pasting into a fresh agent session inside the new `git worktree`:

```text
This repository is a polyglot CI pipeline / Shared Library (e.g., Groovy + Python) hosted on <git_host>.
To conserve tokens, do NOT scan the entire repository. Trace ONLY the single pipeline `<pipeline_name>` starting from `<pipeline_entry_path>`.

[Rules]
- This session is **Read-Only Phase R1 Discovery**. Do NOT edit any existing source, config, or test files.
- Follow `docs/refactoring/LEGACY_MIGRATION.md`: preserve every hidden exception handler, retry, timeout, threshold, and external notification/tracker behavior.
- Do NOT run GitHub CLI (`gh`) commands.

[Deliverable — Write 1 File and Stop]
1. Starting from `<pipeline_entry_path>`, list ONLY the directly/indirectly called Groovy steps (`vars/`, `src/`), scripts (`scripts/`), config files (`<monolithic_config_file>`), and related tests (`<groovy_test_dir>`, `<python_test_dir>`).
2. Create `STATE/<PIPELINE_NAME>_INVENTORY.md` with exactly 4 concise sections, then stop:
   (1) End-to-end execution flow (Pipeline -> Stage/Step -> Script -> External API/Notification calls).
   (2) Config keys read by `<pipeline_name>` from `<monolithic_config_file>` and a proposal to split into per-project config files.
   (3) Operational Knowledge Inventory table (`file:line | behavior | keep/change/unknown`); put every unexplained threshold, retry, or fallback under `unknown` as explicit questions for the human.
   (4) Target directory refactoring proposal respecting Jenkins constraints (`vars/` top-level thin facades only, `src/` Groovy adapters/internals, `scripts/modules/` + `scripts/shared/`, and module-structured test subdirectories).
```
