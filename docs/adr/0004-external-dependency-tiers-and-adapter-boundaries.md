# ADR-0004: Role-Based External Dependency Boundaries, Config Separation, and Rule Consolidation

- **Date:** `2026-12-29` *(amended `2027-01-02` for Issues #31 and #32.1)*
- **Status:** Accepted
- **Scope:** `apps` | `modules` | `adapters` | `contracts` | `agents`

## 1. Context
- A blanket "isolate all external libraries behind `adapters/`" rule creates two failure modes in AI/Vision and data applications:
  1. **Adapter over-engineering:** Wrapping stateless compute primitives (`numpy`, `scipy`, pure `cv2` transforms, `torch` math) adds boilerplate without realistic replacement value.
  2. **Boundary leakage:** Without clear boundary checks, framework types (`torch.Tensor`, `onnxruntime.InferenceSession`, cloud SDK clients) leak into `contracts/`, `shared/`, `api.py`, `_ports.py`, and configs.
- A previous accepted decision used **consumer module count** (1 module vs. 2+ modules) to force heavy libraries behind `adapters/`. In practice, separate training and evaluation modules both perform pure `torch` computation, so a consumer-count rule pushes domain math into adapters or encourages pass-through wrappers.
- Storing project-specific allowlist settings (`PROJECT_BASELINE_SHARED_IMPORTS`) inside `tests/architecture/_checks.py` forced downstream projects to fork gate code whenever they opted in a boundary primitive.
- Finally, referencing ADRs from `AGENTS.md` as required context scattered active rules across documents and bloated agent context windows.

## 2. Decision
1. **Place External Libraries by Role & Side Effects — Not Consumer Count** (active rule in `AGENTS.md` §2 and `docs/ARCHITECTURE.md` §4):
   - **Boundary Types (`contracts/`, `shared/`, `modules/*/{api,_ports,__init__}.py`, Config):** Stdlib and neutral data primitives only by default, enforced mechanically via `sys.stdlib_module_names | [tool.arch_harness].boundary_primitives`. Project-Baseline Primitive opt-in and the domain-neutral zero-copy interchange principle (e.g., `DLPack`, Arrow C Data Interface, `memoryview`, opaque adapter-owned handles) live in `contracts/_shared.md` §1 to avoid forcing unnecessary copies where zero-copy protocols apply.
   - **Pure In-Memory Compute (`modules/*/_funcs/` & opted-in `shared/funcs/`):** `numpy`, `scipy`, pure `cv2` math/geometry ops, and `torch` math/loss/model computation stay inside `_funcs/` regardless of how many modules use them. Shared domain model definitions (e.g., training + evaluation) stay in one module with separate public functions; general-purpose third-party compute helpers may be promoted to `shared/funcs/` only via `[tool.arch_harness] shared_compute_libraries` without widening public boundaries (`api.py`, `_ports.py`, `shared/types.py`).
   - **External I/O, Side Effects, Hardware, Replaceable Stateful Runtimes & Standalone Apps (`adapters/` via `_ports.py`):** File/DB/HTTP/cloud SDKs, `cv2.VideoCapture`/`imread`, checkpoint/dataset loaders (`torch.load`/`save`, `np.load`), swappable inference sessions (`onnxruntime`, TensorRT), and separate Git apps MUST stay behind `adapters/`.
   - **Model-weights tie-breaker:** Model computation owned and trained by a module stays in `_funcs/` (with checkpoint/dataset I/O in `adapters/`); a loaded inference session exposed as a swappable runtime lives in `adapters/`.
2. **Separate Project Settings from Gate Code:** Read `boundary_primitives` from protected `pyproject.toml` (`[tool.arch_harness]`) with Fail-Fast validation (`tests/architecture/_config.py`), leaving gate code identical across adopting projects.
3. **Keep Core Small & Single Source of Truth:** Active rules live self-contained and concise in `AGENTS.md`, `.agents/`, and `contracts/` (gate-enforced rules summarized in 1 line to limit context bloat). `docs/adr/` stores decision history, rejected alternatives, and re-evaluation triggers only.

## 3. Alternatives Rejected
- **Wrap every third-party library in `adapters/`:** Produces thin pass-through wrappers around `numpy`/`cv2.resize` that bloat codebases without reducing coupling.
- **Trigger `adapters/` by consumer count (old Tier 3 vs. Tier 4):** Breaks on training + evaluation sharing `torch` computation; consumer count signals coupling, not an external I/O or runtime boundary.
- **Hardcode a framework blacklist or `PROJECT_BASELINE_SHARED_IMPORTS` inside gate code:** Blacklists go stale, `ndarray`-only rules fail to generalize (e.g., `pyarrow`), and Python-file constants force template forks per project.
- **Treat ADRs as active rule supplements:** Scatters governance across files, increasing contradiction risk and routine agent context cost.

## 4. Consequences & Re-evaluation Triggers
- **Benefits:** Eliminates consumer-count contradictions, keeps template gate code unmodified across projects, keeps `AGENTS.md` concise while preserving full historical rationale here, and keeps boundary checks strict with zero extra dependencies.
- **Re-evaluation Triggers:**
  - **H3 (AI inference pipeline):** Add a dedicated H3 ADR and AI contract guide with a **`mypy`-verified DLPack `Protocol` example** and opaque adapter-owned device buffer handle lifecycle rules (not in general `AGENTS.md`), and evaluate optional project gates for mixed-library I/O (`cv2.imread`, `cv2.VideoCapture`, `np.load`, `torch.load`) and inference-runtime placement.
  - **After first real pilot (Issue #32.2–2.4):** Evaluate `import-linter` against the settled role-based baseline and regression suite, consider Copier for template updates once a second project adopts the harness, and perform any further evidence-based `AGENTS.md` trimming.
