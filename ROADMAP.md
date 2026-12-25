# Harness Roadmap (`sw-arch-agent-harness`)

이 문서는 **하네스 템플릿 저장소 자체(`sw-arch-agent-harness`)** 의 개발·검증 마일스톤을 추적한다.
새 프로젝트용 `STATE/MILESTONES.md`(`M1`, `M2`, ...)와 구분하기 위해 하네스 마일스톤은 **`H1`, `H2`, ...** 를 사용한다.
> 이 저장소를 복제해 **새 실제 프로젝트**를 시작할 때는 이 `ROADMAP.md`를 삭제하고, `STATE/MILESTONES.md`에 실제 프로젝트 마일스톤을 작성한다.

## 마일스톤 요약
| ID | 목표 | 대상 버전 | 상태 | 완료일 | 기준 커밋 / 태그 | 관련 Issue / PR |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **H1** | 3단 아키텍처 + 평면 계약 + 5계층 테스트 + Reviewer Mode A/B + CI 기준선 구축 | `v0.1.0` | **DONE** | 2026-12-25 | `add227b` (`v0.1.0`) | — |
| **H1.6** | Red-Team 1차 감사 반영: `src/app_harness/` 네임스페이스, 어댑터 DTO + 구조적 `Protocol`, Allowlist/Import 정규화/계약 AST 대조/테스트 무결성 + ADR-0001 + `protect-main` PR 검증 | `v0.1.1` | **DONE** | 2026-12-25 | `b68e812` | PR #1 |
| **H1.7** | Red-Team 재감사 반영: pytest 독립 아키텍처 실행기, CI skip 0건 강제, `contract-spec` 확장, 오탐 3건 수정, 단순화·가지치기 및 Top-Down 리팩터링 잠금 + ADR-0002 | `v0.1.2` | **DONE** | 2026-12-25 | `6bbe610` | PR #3 |
| **H1.8** | H1 마무리 정리: 문서 중복·불일치·옛 경로 정비 + Pre-Mortem 5대 맹점(`.gitattributes`, PR 템플릿, `_shared.md` 의미/스키마 진화 규약, `--durations=5` 속도 예산) 반영 | `v0.1.3` | **DONE** | 2026-12-25 | `6ecaeb5` | PR #4 |
| **H1.9** | Walking Skeleton·계약 변경 Atomic PR 전파 규약 및 Cold-Start 에이전트 행동 검증 가이드(`docs/AGENT_DRY_RUN.md`) 추가 | `v0.1.4` | **IN_PROGRESS** | — | — | PR #5 |
| **H2** | 실행·운영 아키텍처 보강 (단일 Config 스키마 검증, Observability/구조화 로깅, 리소스 수명 패턴) | `v0.2.0` | **PLANNED** | — | — | — |
| **H3** | AI 추론 모델 파이프라인 계약·어댑터 격리 및 검증 전략 (텐서/버전 스키마, 비결정성, 허용 오차, 모델 해시 고정, 지연·메모리 예산) | `v0.3.0` | **PLANNED** | — | — | — |
| **H4** | 기존 대형 저장소 점진 이관 패턴 (Baseline Ratchet 허용 목록, `Reviewer Mode B` 복구 실전 가이드) | `v0.4.0` | **PLANNED** | — | — | — |

---

## H1 — 초기 3단 아키텍처 & 에이전트 하네스 기준선 (`v0.1.0`) — DONE
- **검증 증적 (`add227b`, 2026-12-25):** `ruff`, `mypy src`, `architecture`(11), `unit`(21), `contracts`(17), `integration`(2), `sil`(1) PASS

## H1.6 — Red-Team 1차 감사 반영 및 게이트 강화 (`v0.1.1`) — DONE
- **검증 증적 (`b68e812`, PR #1, 2026-12-25):** `ruff`, `mypy src tests`(30 files), `architecture`(21), `unit`(27), `contracts`(23), `integration`(2), `sil`(1) PASS + `protect-main` CI 통과 후 머지 완료

## H1.7 — 게이트 사각지대 보강 및 오탐 제거 (`v0.1.2`) — DONE
- **검증 증적 (`6bbe610`, PR #3, 2026-12-25):** `python -m tests.architecture`(11 gates), `ruff`(0 warnings), `mypy src tests`(34 files), `ci_pytest` 총 77 passed (0 skipped) + CI 통과 후 머지 완료

## H1.8 — H1 문서 정합화 및 Pre-Mortem 5종 반영 (`v0.1.3`) — DONE
- **검증 증적 (`6ecaeb5`, PR #4, 2026-12-25):** `python -m tests.architecture`(11 gates), `ruff`(0 warnings), `mypy src tests`(34 files), `ci_pytest` 총 77 passed (0 skipped) + CI 통과 후 머지 완료

## H1.9 — Walking Skeleton·계약 전파 규약 및 행동 검증 가이드 (`v0.1.4`) — IN_PROGRESS
- **완료 기준 (Exit Criteria):**
  - [x] Walking Skeleton 선연결·계약 변경 Atomic PR 전파 규약(`.agents/coder.md`, `contracts/_shared.md`) 반영
  - [x] Cold-Start 에이전트 행동 검증 가이드(`docs/AGENT_DRY_RUN.md`) 작성 및 `AGENTS.md`·`STATE/MILESTONES.md`·`.agents/orchestrator.md`·`README.md` 연결
  - [ ] PR #5 CI 통과 및 사람 머지 완료 → 사용자 전 문서 직접 검토 및 `docs/AGENT_DRY_RUN.md` 행동 검증 후 H2 착수
