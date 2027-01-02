# ADR-0004: 4-Tier External Dependency Boundaries and Single-Source-of-Truth Rule Consolidation

- **Date:** `2026-12-29`
- **Status:** Accepted
- **Scope:** `apps` | `modules` | `adapters` | `contracts` | `agents`

## 1. Context
- A blanket "isolate all external libraries behind `adapters/`" rule creates two failure modes in real AI/Vision and data applications:
  1. **Adapter over-engineering:** Wrapping market-standard stateless compute primitives (`numpy`, `scipy`, pure `cv2` image transforms) adds boilerplate without realistic replacement value.
  2. **Boundary leakage:** Without explicit tiers, framework types (`torch.Tensor`, `onnxruntime.InferenceSession`, cloud SDK clients) leak into `contracts/`, `shared/`, and configs, or get imported directly across multiple modules.
- In addition, referencing ADRs from `AGENTS.md` as required context risks fragmenting active rules across multiple documents and forcing agents to chase rationale files to know what is permitted.

## 2. Decision
1. **Adopt a 4-Tier External Dependency Policy** (codified directly in `AGENTS.md` §2 and `docs/ARCHITECTURE.md` §4):
   - **Tier 1 (Contracts / `shared/` / Config):** Zero framework leakage — stdlib and neutral numeric/data primitives only by default, enforced mechanically in `shared/` via `sys.stdlib_module_names | PROJECT_BASELINE_SHARED_IMPORTS`. Rather than carving out a one-off `numpy.ndarray` special case or maintaining a brittle framework blacklist, domain projects may explicitly opt in a market-standard data primitive library (e.g., `numpy`, `pyarrow`) as a **Project-Baseline Primitive** when backed by an ADR, `PROJECT_BASELINE_SHARED_IMPORTS` registration, and `contracts/_shared.md` boundary invariants (such as `shape`, `dtype`, channel/axis order, and mutability/ownership), while keeping internal compute acceleration (GPU tensors, C++/CUDA, runtimes) unrestricted inside `modules/*/_funcs/` and `adapters/`.
   - **Tier 2 (Market-Standard Pure Compute):** Direct use of `numpy`, `scipy`, and pure `cv2` math/geometry ops inside `modules/*/_funcs/` without adapter wrappers; I/O APIs of the same library (e.g., `cv2.VideoCapture`, `imread`) remain strictly in Tier 4 (`adapters/`).
   - **Tier 3 (Single-Module Heavy Frameworks):** A heavy library used by only one module (e.g., `torch` in a training module) needs no redundant adapter layer if it stays hidden from contracts, is isolated via optional extras/packages, and is promoted to Tier 4 the moment a second module requires it.
   - **Tier 4 (Shared / Stateful / External I/O / Standalone Apps):** Mandatory isolation behind `adapters/` and `_ports.py` Protocols.
2. **Keep Core Small & Spin Out Large Subsystems:** Prefer proven standard libraries over low-level reimplementation; when a subsystem grows into an independent product/deployment boundary, split it into a separate Git repository/app and consume it via an adapter.
3. **Single Source of Truth for Active Rules:** Active rules live self-contained in `AGENTS.md`, `.agents/`, and `contracts/`. `docs/adr/` stores historical rationale, rejected alternatives, and re-evaluation triggers only.

## 3. Alternatives Rejected
- **Wrap every third-party library in `adapters/`:** Produces thin pass-through wrappers around `numpy`/`cv2.resize` that bloat codebases without reducing coupling.
- **Maintain a hardcoded framework blacklist in `shared/` or special-case only `numpy.ndarray`:** Blacklists go stale as new ML/cloud SDKs appear, while an `ndarray`-only exception fails to generalize to other domains (e.g., `pyarrow` in data pipelines). An explicit allowlist (`stdlib | PROJECT_BASELINE_SHARED_IMPORTS`) closes the gap mechanically with clean project-level opt-in.
- **Allow arbitrary direct third-party imports across all modules:** Leaks framework types into contracts and spreads runtime/I/O coupling across modules, making upgrades or backend swaps expensive.
- **Treat ADRs as active rule supplements:** Scatters governance across files, increasing contradiction risk and agent context overhead.

## 4. Consequences & Re-evaluation Triggers
- **Benefits:** Prevents both pointless wrapper bloat and contract leakage, clarifies mixed compute/I/O libraries (`cv2`), and keeps `AGENTS.md` self-contained so agents never need to read ADRs to follow rules.
- **Re-evaluation Trigger:** When H3 (AI inference pipeline) adds domain-specific static checks, evaluate promoting library-specific I/O methods (e.g., `cv2.imread`, `cv2.VideoCapture`, `np.load`, `torch.load`), single-owner import checks, and zero-copy GPU/device-resident tensor handoff contracts into optional project gates.
